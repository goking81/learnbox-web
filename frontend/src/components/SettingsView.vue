<script setup>
import { ref, watch, onMounted } from 'vue'
import { api } from '../api'

const props = defineProps({
  students: Array,
  subject: { type: String, default: '数学' },
})
const emit = defineEmits(['changed'])

const form = ref({
  provider: 'official_promo', // 'official_promo' | 'openai_compat'
  base_url: '',
  api_key: '',
  vision_model: '',
  text_model: '',
  guard_enabled: true,
})
const meta = ref({
  mode: 'official_promo',
  byok_configured: false,
  api_key_masked: '',
  has_api_key: false,
  last_tested_at: '',
  last_test_ok: false,
  last_test_msg: '',
})
const promoQuota = ref(null)
const promoLoading = ref(false)
const saving = ref(false)
const testing = ref(false)
const fetchingModels = ref(false)
const availableModels = ref([])
const testResult = ref(null)
const saveMsg = ref('')

// 当前编辑的孩子护栏规则（按学科独立切换：语文 / 数学 / 英语 / 物理 / 化学）
const newRule = ref('')
const guardTab = ref(props.subject === '语文' ? '语文' : (props.subject === '英语' ? '英语' : (props.subject === '化学' ? '化学' : (props.subject === '物理' ? '物理' : '数学'))))
watch(() => props.subject, (s) => {
  if (['语文', '数学', '英语', '物理', '化学'].includes(s)) guardTab.value = s
})

// 保姆级配 API 图文指引折叠态
const showGuide = ref(false)
const guideTab = ref('dashscope')

// 本地数据一键备份 / 换机恢复
const includeMasterKey = ref(true)
const restoring = ref(false)
const backupMsg = ref('')
const backupErr = ref('')
const restoreInputRef = ref(null)

function triggerExportBackup() {
  backupErr.value = ''
  const url = api.exportBackupUrl(includeMasterKey.value)
  const a = document.createElement('a')
  a.href = url
  a.download = ''
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  backupMsg.value = '✅ 已开始下载学习数据备份压缩包（.zip），换电脑时导入即可 100% 无损恢复！'
  setTimeout(() => (backupMsg.value = ''), 5000)
}

async function onRestoreFileChange(ev) {
  const file = ev.target.files?.[0]
  ev.target.value = ''
  if (!file) return
  if (!window.confirm(`确认使用备份包「${file.name}」恢复数据吗？\n\n系统会在恢复前自动把您当前的数据备份一份到 user_data/backups/，且不会覆盖激活凭证。`)) {
    return
  }
  restoring.value = true
  backupMsg.value = ''
  backupErr.value = ''
  try {
    const fd = new FormData()
    fd.append('file', file)
    const res = await api.importBackup(fd)
    backupMsg.value = `✅ ${res.message}`
    await loadAi()
    emit('changed')
  } catch (err) {
    backupErr.value = err?.message || '恢复失败，请确认选择了有效的 LearnBox 备份 .zip 文件'
  } finally {
    restoring.value = false
  }
}

async function loadPromoQuota() {
  promoLoading.value = true
  try {
    promoQuota.value = await api.getPromoQuota()
  } catch {
    promoQuota.value = { ok: false, offline: true, can_use: false, reason: '暂无法连接官方体验网关' }
  } finally {
    promoLoading.value = false
  }
}

async function loadAi() {
  try {
    const res = await api.getAiSettings()
    form.value.provider = res.mode === 'byok' ? 'openai_compat' : 'official_promo'
    form.value.base_url = res.base_url || ''
    form.value.api_key = '' // 安全设计：不回显明文密钥
    form.value.vision_model = res.vision_model || ''
    form.value.text_model = res.text_model || ''
    form.value.guard_enabled = res.guard_enabled !== false
    meta.value = res
  } catch {
    // 弱网静默兜底，不阻断页面渲染
  }
}

async function switchAiMode(targetProvider) {
  form.value.provider = targetProvider
  // 切到官方免费通道，或切回已配好的自备 API 时立即生效；若自备 API 尚未填写则展开表单供填写
  if (targetProvider === 'official_promo' || meta.value.byok_configured) {
    await saveAi(true)
  }
}

async function saveAi(isModeSwitch = false) {
  saving.value = true
  saveMsg.value = ''
  try {
    const payload = {
      provider: form.value.provider,
      base_url: form.value.base_url,
      vision_model: form.value.vision_model,
      text_model: form.value.text_model,
      guard_enabled: form.value.guard_enabled,
    }
    // 只有用户输入了新密钥时才覆盖，避免误清空已加密保存的 Key
    if (form.value.api_key.trim()) {
      payload.api_key = form.value.api_key.trim()
    }
    const res = await api.saveAiSettings(payload)
    meta.value = res
    form.value.api_key = ''
    saveMsg.value = isModeSwitch
      ? (form.value.provider === 'official_promo' ? '✅ 已切换为「官方推广免配置通道」' : '✅ 已切换为「自备 API 接口」')
      : '✅ 已加密保存 API 配置'
    emit('changed')
    setTimeout(() => (saveMsg.value = ''), 3000)
  } finally {
    saving.value = false
  }
}

async function pullModels() {
  fetchingModels.value = true
  testResult.value = null
  try {
    const payload = { base_url: form.value.base_url }
    if (form.value.api_key.trim()) payload.api_key = form.value.api_key.trim()
    const res = await api.fetchAiModels(payload)
    if (res.base_url) form.value.base_url = res.base_url
    availableModels.value = res.models || []
    testResult.value = { ok: res.ok, message: res.message }
  } finally {
    fetchingModels.value = false
  }
}

function pickModel(id) {
  form.value.vision_model = id
  form.value.text_model = id
}

async function testChannel(channel) {
  testing.value = true
  testResult.value = null
  try {
    const payload = {
      base_url: form.value.base_url,
      model: channel === 'vision' ? form.value.vision_model : form.value.text_model,
      channel,
    }
    if (form.value.api_key.trim()) {
      payload.api_key = form.value.api_key.trim()
    }
    const res = await api.testAiSettings(payload)
    testResult.value = res
    await loadAi()
    emit('changed')
  } finally {
    testing.value = false
  }
}

function applyPreset(p) {
  if (p === 'local_qwen') {
    form.value.base_url = 'http://127.0.0.1:8000/v1'
    form.value.vision_model = 'qwen-vl'
    form.value.text_model = 'qwen4'
  } else if (p === 'dashscope') {
    form.value.base_url = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
    form.value.vision_model = 'qwen-vl-max'
    form.value.text_model = 'qwen-max'
  } else if (p === 'siliconflow') {
    form.value.base_url = 'https://api.siliconflow.cn/v1'
    form.value.vision_model = 'Qwen/Qwen2.5-VL-72B-Instruct'
    form.value.text_model = 'Qwen/Qwen2.5-72B-Instruct'
  } else if (p === 'deepseek') {
    form.value.base_url = 'https://api.deepseek.com/v1'
    form.value.text_model = 'deepseek-chat'
  }
}

function activeRules(stu) {
  if (guardTab.value === '语文') return stu.chinese_forbidden_rules || []
  if (guardTab.value === '英语') return stu.english_forbidden_rules || []
  if (guardTab.value === '化学') return stu.chemistry_forbidden_rules || []
  if (guardTab.value === '物理') return stu.physics_forbidden_rules || []
  return stu.forbidden_rules || []
}

function isDensityAllowed(stu) {
  const rules = stu.physics_forbidden_rules || []
  return !rules.includes('密度') && !rules.includes('ρ=m/V')
}

async function toggleDensityAllow(stu) {
  const rules = [...(stu.physics_forbidden_rules || [])]
  let next
  if (isDensityAllowed(stu)) {
    next = ['密度', 'ρ=m/V', ...rules.filter((x) => x !== '密度' && x !== 'ρ=m/V')]
  } else {
    next = rules.filter((x) => x !== '密度' && x !== 'ρ=m/V')
  }
  await api.updateStudent(stu.id, { ...stu, physics_forbidden_rules: next })
  emit('changed')
}

const WATER_TOPIC4_RULES = ['电解水', '硬水和软水', '自来水厂净水', '明矾净水']
function isWaterTopic4Allowed(stu) {
  const rules = stu.chemistry_forbidden_rules || []
  return WATER_TOPIC4_RULES.every((w) => !rules.includes(w))
}

async function toggleWaterTopic4Allow(stu) {
  const rules = [...(stu.chemistry_forbidden_rules || [])]
  let next
  if (isWaterTopic4Allowed(stu)) {
    next = [...WATER_TOPIC4_RULES, ...rules.filter((x) => !WATER_TOPIC4_RULES.includes(x))]
  } else {
    next = rules.filter((x) => !WATER_TOPIC4_RULES.includes(x))
  }
  await api.updateStudent(stu.id, { ...stu, chemistry_forbidden_rules: next })
  emit('changed')
}

const ENG_ADV_RULES = ['现在完成时', '宾语从句', '被动语态']
function isEngAdvAllowed(stu) {
  const rules = stu.english_forbidden_rules || []
  return ENG_ADV_RULES.every((w) => !rules.includes(w))
}

async function toggleEngAdvAllow(stu) {
  const rules = [...(stu.english_forbidden_rules || [])]
  let next
  if (isEngAdvAllowed(stu)) {
    next = [...ENG_ADV_RULES, ...rules.filter((x) => !ENG_ADV_RULES.includes(x))]
  } else {
    next = rules.filter((x) => !ENG_ADV_RULES.includes(x))
  }
  await api.updateStudent(stu.id, { ...stu, english_forbidden_rules: next })
  emit('changed')
}

const CN_ADV_RULES = ['昆虫记', '桃花源记', '小石潭记']
function isCnAdvAllowed(stu) {
  const rules = stu.chinese_forbidden_rules || []
  return CN_ADV_RULES.every((w) => !rules.includes(w))
}

async function toggleCnAdvAllow(stu) {
  const rules = [...(stu.chinese_forbidden_rules || [])]
  let next
  if (isCnAdvAllowed(stu)) {
    next = [...CN_ADV_RULES, ...rules.filter((x) => !CN_ADV_RULES.includes(x))]
  } else {
    next = rules.filter((x) => !CN_ADV_RULES.includes(x))
  }
  await api.updateStudent(stu.id, { ...stu, chinese_forbidden_rules: next })
  emit('changed')
}

async function addRule(stu) {
  const r = newRule.value.trim()
  if (!r) return
  if (guardTab.value === '语文') {
    const rules = [...(stu.chinese_forbidden_rules || [])]
    if (!rules.includes(r)) rules.push(r)
    await api.updateStudent(stu.id, { ...stu, chinese_forbidden_rules: rules })
  } else if (guardTab.value === '英语') {
    const rules = [...(stu.english_forbidden_rules || [])]
    if (!rules.includes(r)) rules.push(r)
    await api.updateStudent(stu.id, { ...stu, english_forbidden_rules: rules })
  } else if (guardTab.value === '化学') {
    const rules = [...(stu.chemistry_forbidden_rules || [])]
    if (!rules.includes(r)) rules.push(r)
    await api.updateStudent(stu.id, { ...stu, chemistry_forbidden_rules: rules })
  } else if (guardTab.value === '物理') {
    const rules = [...(stu.physics_forbidden_rules || [])]
    if (!rules.includes(r)) rules.push(r)
    await api.updateStudent(stu.id, { ...stu, physics_forbidden_rules: rules })
  } else {
    const rules = [...(stu.forbidden_rules || [])]
    if (!rules.includes(r)) rules.push(r)
    await api.updateStudent(stu.id, { ...stu, forbidden_rules: rules })
  }
  newRule.value = ''
  emit('changed')
}

async function removeRule(stu, rule) {
  if (guardTab.value === '语文') {
    const rules = (stu.chinese_forbidden_rules || []).filter((x) => x !== rule)
    await api.updateStudent(stu.id, { ...stu, chinese_forbidden_rules: rules })
  } else if (guardTab.value === '英语') {
    const rules = (stu.english_forbidden_rules || []).filter((x) => x !== rule)
    await api.updateStudent(stu.id, { ...stu, english_forbidden_rules: rules })
  } else if (guardTab.value === '化学') {
    const rules = (stu.chemistry_forbidden_rules || []).filter((x) => x !== rule)
    await api.updateStudent(stu.id, { ...stu, chemistry_forbidden_rules: rules })
  } else if (guardTab.value === '物理') {
    const rules = (stu.physics_forbidden_rules || []).filter((x) => x !== rule)
    await api.updateStudent(stu.id, { ...stu, physics_forbidden_rules: rules })
  } else {
    const rules = (stu.forbidden_rules || []).filter((x) => x !== rule)
    await api.updateStudent(stu.id, { ...stu, forbidden_rules: rules })
  }
  emit('changed')
}

onMounted(() => {
  loadAi()
  loadPromoQuota()
})
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-5">
    <div>
      <h2 class="text-lg font-bold">家长中心 · 拍照识卷通道与孩子档案</h2>
      <p class="text-xs text-[#607268] mt-0.5">
        推广期默认开启「官方免配置免费通道」，零参数直接扫码拍卷；用完赠送页数后可随时填入自己的 API（一学期不到 ¥5）无限使用
      </p>
    </div>

    <div class="grid lg:grid-cols-2 gap-5 items-start">
      <!-- AI 识卷通道配置卡 -->
      <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-4">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <b class="text-sm">🤖 拍照识卷 AI 通道选择</b>
          <span
            class="text-xs px-2.5 py-0.5 rounded-full border font-semibold whitespace-nowrap shrink-0"
            :class="form.provider === 'official_promo' ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : (meta.last_test_ok ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-[#f4f6f4] text-[#607268] border-[#dfe6e1]')"
          >
            {{ form.provider === 'official_promo' ? '✨ 免配置官方通道' : (meta.last_test_ok ? '● 自备 API 已连通' : '○ 自备 API 待测试') }}
          </span>
        </div>

        <!-- 双通道切换卡片 -->
        <div class="grid sm:grid-cols-2 gap-2.5 text-xs">
          <button
            type="button"
            @click="switchAiMode('official_promo')"
            class="text-left p-3 rounded-xl border transition cursor-pointer space-y-1"
            :class="form.provider === 'official_promo' ? 'border-[#1f6f54] bg-[#eef6f2] ring-1 ring-[#1f6f54]/20' : 'border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54]'"
          >
            <div class="font-bold text-[#14533c] flex items-center justify-between">
              <span>✨ 官方推广免费通道</span>
              <span v-if="form.provider === 'official_promo'" class="text-[10px] px-1.5 py-0.5 rounded bg-[#1f6f54] text-white">当前</span>
            </div>
            <div class="text-[11px] text-[#52655c] leading-snug">免填任何密钥，开箱即拍；未激活累计送 10 页、激活累计送 50 页（先到先得）</div>
          </button>

          <button
            type="button"
            @click="switchAiMode('openai_compat')"
            class="text-left p-3 rounded-xl border transition cursor-pointer space-y-1"
            :class="form.provider !== 'official_promo' ? 'border-[#1f6f54] bg-[#eef6f2] ring-1 ring-[#1f6f54]/20' : 'border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54]'"
          >
            <div class="font-bold text-[#17261f] flex items-center justify-between">
              <span>🔑 自备 API 接口</span>
              <span v-if="form.provider !== 'official_promo'" class="text-[10px] px-1.5 py-0.5 rounded bg-[#1f6f54] text-white">当前</span>
            </div>
            <div class="text-[11px] text-[#52655c] leading-snug">无页数上限，支持通义/硅基/本地 Qwen，AES-256 仅存本地</div>
          </button>
        </div>

        <!-- 官方推广免费通道实时额度状态板 -->
        <div v-if="form.provider === 'official_promo'" class="space-y-3 text-xs">
          <div class="p-4 rounded-xl border space-y-2.5" :class="promoQuota?.can_use ? 'bg-[#f4faf7] border-[#bfe0d0]' : 'bg-amber-50/70 border-amber-200'">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <b class="text-[#14533c]">📊 本设备推广免费额度</b>
              <button @click="loadPromoQuota" :disabled="promoLoading" class="text-[11px] px-2.5 py-1 rounded-lg bg-white border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer whitespace-nowrap shrink-0">
                {{ promoLoading ? '刷新中…' : '🔄 刷新额度' }}
              </button>
            </div>

            <div v-if="promoQuota?.ok" class="space-y-2">
              <div v-if="promoQuota.unlimited" class="p-3 rounded-xl bg-white border border-[#bfe0d0] flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div class="text-sm font-extrabold text-[#14533c]">🌟 种子内测专属 · 免配置识卷不限页数</div>
                  <div class="text-[11px] text-[#52655c] mt-0.5">已为您解除累计 50 页与每日 20 页限制，直接拍照即可畅用（本机累计已识别 {{ promoQuota.device_used || 0 }} 页）</div>
                </div>
                <span class="px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-800 text-[11px] font-bold whitespace-nowrap shrink-0">无限畅用</span>
              </div>
              <div v-else class="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <div class="p-2.5 rounded-xl bg-white border border-[#e6ece8]">
                  <div class="text-[11px] text-[#607268]">本机累计余（{{ promoQuota.activated ? '已激活' : '体验版' }}）</div>
                  <div class="text-base font-extrabold text-[#1f6f54] mt-0.5">
                    {{ promoQuota.device_remaining }} <span class="text-[11px] font-normal text-[#607268]">/ {{ promoQuota.device_limit }} 页</span>
                  </div>
                </div>
                <div class="p-2.5 rounded-xl bg-white border border-[#e6ece8]">
                  <div class="text-[11px] text-[#607268]">今日剩余上限</div>
                  <div class="text-base font-extrabold text-blue-700 mt-0.5">
                    {{ promoQuota.daily_remaining ?? 20 }} <span class="text-[11px] font-normal text-[#607268]">/ {{ promoQuota.daily_limit ?? 20 }} 页</span>
                  </div>
                </div>
                <div class="p-2.5 rounded-xl bg-white border border-[#e6ece8]">
                  <div class="text-[11px] text-[#607268]">全站共享总池</div>
                  <div class="text-base font-extrabold text-[#17261f] mt-0.5">
                    {{ promoQuota.global_remaining }} <span class="text-[11px] font-normal text-[#607268]">/ {{ promoQuota.global_limit }} 页</span>
                  </div>
                </div>
              </div>

              <div v-if="!promoQuota.can_use" class="p-2.5 rounded-lg bg-amber-100/80 text-amber-950 leading-relaxed">
                ⚠️ {{ promoQuota.reason }}
              </div>
              <div v-else class="text-[11.5px] text-[#2b3831] leading-relaxed">
                ✅ 已就绪！直接点左侧「拍照 / 传卷录错题」即可零配置识别；单页识别失败自动退还额度，绝不白扣。
                <span v-if="!promoQuota.activated" class="text-[#1f6f54] font-semibold">（激活内测版后本机免费额度自动从 10 页升至 50 页）</span>
              </div>
            </div>
            <div v-else class="text-[#607268] leading-relaxed">
              {{ promoLoading ? '正在查询云端实时额度…' : (promoQuota?.reason || '暂无法连接官方体验网关，请检查网络或切换自备 API。') }}
            </div>
          </div>

          <label class="flex items-center gap-2 pt-1 cursor-pointer">
            <input type="checkbox" v-model="form.guard_enabled" @change="saveAi(true)" class="accent-[#1f6f54] w-4 h-4" />
            <span>启用「教材超纲护栏」：AI 生成错题步骤后自动检测违规超纲词</span>
          </label>

          <div class="flex flex-wrap items-center justify-between gap-2 pt-1 text-[11px] text-[#607268]">
            <span>想配自己的 API 无限使用？点上方右侧「🔑 自备 API 接口」即可切换（附 2 分钟保姆教程）。</span>
          </div>
        </div>

        <!-- 自备 API (BYOK) 配置表单 -->
        <template v-else>
        <!-- 快捷填充模板 -->
        <div class="flex flex-wrap items-center gap-1.5 text-xs">
          <span class="text-[#607268] py-1">快捷模板：</span>
          <button @click="applyPreset('dashscope')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            阿里云百炼（通义）
          </button>
          <button @click="applyPreset('siliconflow')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            硅基流动
          </button>
          <button @click="applyPreset('local_qwen')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            本地 Qwen / vLLM
          </button>
          <button @click="applyPreset('deepseek')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            DeepSeek
          </button>
          <button
            @click="showGuide = !showGuide"
            class="ml-auto px-2.5 py-1 rounded-lg bg-[#eef6f2] text-[#1f6f54] font-bold hover:bg-[#dceee6] cursor-pointer"
          >
            {{ showGuide ? '收起新手教程 ▲' : '📖 2 分钟保姆级配置教程 ▼' }}
          </button>
        </div>

        <!-- 2 分钟新手保姆级图文配置指引（可展开，零门槛引导普通家长） -->
        <div v-if="showGuide" class="p-3.5 rounded-xl bg-[#f4faf7] border border-[#bfe0d0] text-xs space-y-2.5 leading-relaxed">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <b class="text-[#14533c]">📖 零基础家长 3 步配好「拍照识试卷」（一学期费用不到 ¥5）</b>
            <div class="flex gap-1">
              <button @click="guideTab = 'dashscope'" class="px-2 py-0.5 rounded-md text-[11px] cursor-pointer" :class="guideTab === 'dashscope' ? 'bg-[#1f6f54] text-white font-bold' : 'bg-white border border-[#dfe6e1]'">阿里云百炼</button>
              <button @click="guideTab = 'siliconflow'" class="px-2 py-0.5 rounded-md text-[11px] cursor-pointer" :class="guideTab === 'siliconflow' ? 'bg-[#1f6f54] text-white font-bold' : 'bg-white border border-[#dfe6e1]'">硅基流动</button>
              <button @click="guideTab = 'local'" class="px-2 py-0.5 rounded-md text-[11px] cursor-pointer" :class="guideTab === 'local' ? 'bg-[#1f6f54] text-white font-bold' : 'bg-white border border-[#dfe6e1]'">本地模型</button>
            </div>
          </div>
          <div v-if="guideTab === 'dashscope'" class="space-y-1.5 text-[#2b3831]">
            <div><b>第 1 步：</b>浏览器打开 <b>bailian.console.aliyun.com</b>（支付宝扫码登录，新账号自带免费额度）→ 右上角「API-KEY 管理」→「创建新的 API-KEY」并复制。</div>
            <div><b>第 2 步：</b>点上方「<b>阿里云百炼（通义）</b>」模板按钮（会自动填好地址与 <code class="px-1 bg-white rounded">qwen-vl-max</code>），把刚复制的 Key 粘贴到下方 API Key 框。</div>
            <div><b>第 3 步：</b>点「保存配置」→ 点「测试识图模型连通性」，看到绿色成功提示即可开始拍卷！</div>
          </div>
          <div v-else-if="guideTab === 'siliconflow'" class="space-y-1.5 text-[#2b3831]">
            <div><b>第 1 步：</b>打开 <b>cloud.siliconflow.cn</b>（支持微信登录）→ 左侧「API 密钥」→ 新建并复制密钥。</div>
            <div><b>第 2 步：</b>点上方「<b>硅基流动</b>」模板按钮（推荐识图模型 <code class="px-1 bg-white rounded">Qwen/Qwen2.5-VL-72B-Instruct</code>），粘贴密钥。</div>
            <div><b>第 3 步：</b>点「保存配置」→「测试识图模型连通性」变绿即可使用。</div>
          </div>
          <div v-else class="space-y-1.5 text-[#2b3831]">
            <div><b>第 1 步：</b>确认本地或局域网推理服务（Ollama / vLLM / LM Studio）已开启 OpenAI 兼容接口（以 <code class="px-1 bg-white rounded">/v1</code> 结尾）。</div>
            <div><b>第 2 步：</b>填入地址与密钥（无需鉴权可填 <code class="px-1 bg-white rounded">sk-local</code>），点「🔍 拉取模型」自动列出并点选视觉模型。</div>
            <div><b>第 3 步：</b>点「保存配置」→「测试识图模型连通性」即可完全零费用内网识卷。</div>
          </div>
        </div>

        <div class="space-y-3 text-xs">
          <label class="block">
            <span class="font-semibold">API Base URL（OpenAI 兼容地址，到 <code class="px-1 bg-[#f4f6f4] rounded">/v1</code> 即可，自动去除末尾 <code class="px-1 bg-[#f4f6f4] rounded">/models</code>）</span>
            <div class="flex gap-2 mt-1">
              <input
                v-model="form.base_url"
                placeholder="例如 http://127.0.0.1:8000/v1 或 https://api.example.com/v1"
                class="flex-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
              />
              <button
                @click="pullModels"
                :disabled="fetchingModels"
                class="px-3 py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] font-semibold hover:bg-[#e8f3ee] shrink-0 cursor-pointer"
              >
                {{ fetchingModels ? '拉取中…' : '🔍 拉取模型' }}
              </button>
            </div>
          </label>

          <div v-if="availableModels.length" class="p-2.5 rounded-xl bg-[#f4faf7] border border-[#cde3d7] space-y-1.5">
            <div class="text-[11px] font-semibold text-[#1f6f54]">点击模型名直接填入（共 {{ availableModels.length }} 个）：</div>
            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="m in availableModels"
                :key="m"
                @click="pickModel(m)"
                class="text-[11px] px-2 py-1 rounded-lg border bg-white hover:border-[#1f6f54] cursor-pointer"
                :class="form.vision_model === m ? 'border-[#1f6f54] text-[#1f6f54] font-bold' : 'border-[#dfe6e1]'"
              >
                {{ m }}
              </button>
            </div>
          </div>

          <label class="block">
            <span class="font-semibold">
              API Key
              <span v-if="meta.has_api_key" class="font-normal text-emerald-700 ml-1">（已加密保存：{{ meta.api_key_masked }}，留空则不修改）</span>
              <span v-else class="font-normal text-[#607268] ml-1">（若本地服务无需鉴权可留空或填 sk-local）</span>
            </span>
            <input
              v-model="form.api_key"
              type="password"
              placeholder="输入新 API Key（后端 AES-256-GCM 加密存储）"
              class="w-full mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
            />
          </label>

          <div class="grid sm:grid-cols-2 gap-3">
            <label class="block">
              <span class="font-semibold">识图模型名（拍照识错题）</span>
              <input
                v-model="form.vision_model"
                placeholder="如 qwen4 / qwen2.5-vl-72b"
                class="w-full mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
              />
            </label>
            <label class="block">
              <span class="font-semibold">文本推理模型名（错因/步骤）</span>
              <input
                v-model="form.text_model"
                placeholder="如 qwen4 / deepseek-chat"
                class="w-full mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
              />
            </label>
          </div>

          <label class="flex items-center gap-2 pt-1 cursor-pointer">
            <input type="checkbox" v-model="form.guard_enabled" class="accent-[#1f6f54] w-4 h-4" />
            <span>启用「教材超纲护栏」：AI 生成错题步骤后自动检测违规超纲词</span>
          </label>
        </div>

        <div class="flex flex-wrap gap-2 pt-1">
          <button
            @click="saveAi"
            :disabled="saving"
            class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer hover:opacity-95"
          >
            {{ saving ? '保存中…' : '保存配置' }}
          </button>
          <button
            @click="testChannel('vision')"
            :disabled="testing"
            class="px-3.5 py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] text-xs font-semibold cursor-pointer hover:bg-[#e8f3ee]"
          >
            {{ testing ? '测试中…' : '测试识图模型连通性' }}
          </button>
          <button
            @click="testChannel('text')"
            :disabled="testing"
            class="px-3.5 py-2 rounded-xl border border-[#dfe6e1] text-xs cursor-pointer hover:bg-[#e8f3ee]"
          >
            测试文本模型
          </button>
        </div>

        <div v-if="saveMsg" class="text-xs text-emerald-700 font-semibold">{{ saveMsg }}</div>
        <div
          v-if="testResult || meta.last_test_msg"
          class="p-3 rounded-xl text-xs border"
          :class="(testResult ? testResult.ok : meta.last_test_ok) ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-red-50 border-red-200 text-red-700'"
        >
          {{ testResult ? testResult.message : meta.last_test_msg }}
          <span v-if="!testResult && meta.last_tested_at" class="opacity-70 ml-1">({{ meta.last_tested_at }})</span>
        </div>
        </template>
        <div v-if="form.provider === 'official_promo' && saveMsg" class="text-xs text-emerald-700 font-semibold">{{ saveMsg }}</div>
      </div>

      <!-- 右侧：孩子档案 + 超纲护栏 + 域名部署信息 -->
      <div class="space-y-4">
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-3">
          <b class="text-sm">👧 学生档案与教材超纲护栏</b>
          <div v-for="stu in students" :key="stu.id" class="p-3.5 rounded-xl border border-[#e6ece8] bg-[#f9faf9] space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex items-center gap-2.5 min-w-0">
                <span class="text-2xl shrink-0">{{ stu.avatar }}</span>
                <div class="min-w-0">
                  <div class="text-sm font-bold leading-snug">{{ stu.name }} · {{ stu.grade_term }}</div>
                  <div class="text-xs text-[#607268] leading-snug">{{ stu.region }} · {{ stu.textbook }} · {{ stu.stage }}</div>
                </div>
              </div>
              <span
                class="text-xs px-2.5 py-0.5 rounded-full whitespace-nowrap shrink-0"
                :class="stu.curriculum_key === 'sh-hujiao-8a' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'"
              >
                {{ stu.curriculum_key === 'sh-hujiao-8a' ? '八上五科（语/数/英/物/化）已开通' : '预留档案' }}
              </span>
            </div>

            <div v-if="stu.curriculum_key === 'sh-hujiao-8a'" class="pt-2 border-t border-[#e6ece8] space-y-2.5">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="text-xs font-semibold text-[#607268]">🛡 本学期超纲禁用规则（点击 × 可删）</div>
                <div class="inline-flex flex-wrap p-0.5 rounded-lg border border-[#dfe6e1] bg-white text-[11px]">
                  <button
                    type="button"
                    @click="guardTab = '语文'"
                    class="px-2 py-0.5 rounded-md font-semibold cursor-pointer"
                    :class="guardTab === '语文' ? 'bg-[#8b4c28] text-white' : 'text-[#607268]'"
                  >📖 八上语文</button>
                  <button
                    type="button"
                    @click="guardTab = '数学'"
                    class="px-2 py-0.5 rounded-md font-semibold cursor-pointer"
                    :class="guardTab === '数学' ? 'bg-[#1f6f54] text-white' : 'text-[#607268]'"
                  >📐 八上数学</button>
                  <button
                    type="button"
                    @click="guardTab = '英语'"
                    class="px-2 py-0.5 rounded-md font-semibold cursor-pointer"
                    :class="guardTab === '英语' ? 'bg-[#574b90] text-white' : 'text-[#607268]'"
                  >🔤 八上英语</button>
                  <button
                    type="button"
                    @click="guardTab = '物理'"
                    class="px-2 py-0.5 rounded-md font-semibold cursor-pointer"
                    :class="guardTab === '物理' ? 'bg-[#1e5b88] text-white' : 'text-[#607268]'"
                  >⚡ 八上物理</button>
                  <button
                    type="button"
                    @click="guardTab = '化学'"
                    class="px-2 py-0.5 rounded-md font-semibold cursor-pointer"
                    :class="guardTab === '化学' ? 'bg-[#883662] text-white' : 'text-[#607268]'"
                  >🧪 八上化学</button>
                </div>
              </div>

              <!-- 物理专属：允许八上校本超前考「密度」一键勾选放行开关 -->
              <label
                v-if="guardTab === '物理'"
                class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer text-[11.5px] transition"
                :class="isDensityAllowed(stu) ? 'bg-blue-50/70 border-blue-200 text-[#123859]' : 'bg-amber-50/60 border-amber-200 text-amber-950'"
              >
                <input
                  type="checkbox"
                  :checked="isDensityAllowed(stu)"
                  @change="toggleDensityAllow(stu)"
                  class="accent-[#1e5b88] w-4 h-4 mt-0.5 shrink-0"
                />
                <span>
                  <b>允许八上校本超前考「密度（ρ=m/V）」</b>
                  <span class="block text-[10.5px] opacity-80 mt-0.5">
                    2024 沪科版新教材八上官方不含密度（仅少数学校超前考）；默认拦截预警，若孩子学校提前教了密度，勾选此项即可一键放行。
                  </span>
                </span>
              </label>

              <!-- 化学专属：允许八上进度超前区考「专题 4 · 水（水的净化/电解水）」一键勾选放行开关 -->
              <label
                v-if="guardTab === '化学'"
                class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer text-[11.5px] transition"
                :class="isWaterTopic4Allowed(stu) ? 'bg-[#faf0f5] border-[#e4bfd3] text-[#632245]' : 'bg-amber-50/60 border-amber-200 text-amber-950'"
              >
                <input
                  type="checkbox"
                  :checked="isWaterTopic4Allowed(stu)"
                  @change="toggleWaterTopic4Allow(stu)"
                  class="accent-[#883662] w-4 h-4 mt-0.5 shrink-0"
                />
                <span>
                  <b>允许八上进度超前区考「专题 4 · 水（水的净化/明矾/硬水软水/电解水）」</b>
                  <span class="block text-[10.5px] opacity-80 mt-0.5">
                    上海官方 8A 教参、一课一练、新思路均锁定专题 1~3；松江/崇明/虹口等少数区八上期末会提前考专题 4，默认拦截预警，若孩子学校已教到专题 4，勾选此项即可一键放行。
                  </span>
                </span>
              </label>

              <!-- 英语专属：允许学校超前涉及「现在完成时 / 宾语从句 / 被动语态」一键勾选放行开关 -->
              <label
                v-if="guardTab === '英语'"
                class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer text-[11.5px] transition"
                :class="isEngAdvAllowed(stu) ? 'bg-[#f2f0fa] border-[#cfc9e8] text-[#3e346b]' : 'bg-amber-50/60 border-amber-200 text-amber-950'"
              >
                <input
                  type="checkbox"
                  :checked="isEngAdvAllowed(stu)"
                  @change="toggleEngAdvAllow(stu)"
                  class="accent-[#574b90] w-4 h-4 mt-0.5 shrink-0"
                />
                <span>
                  <b>允许校本超前涉及「现在完成时 / 宾语从句 / 被动语态」</b>
                  <span class="block text-[10.5px] opacity-80 mt-0.5">
                    2024 沪教新教材八上官方仅考五大基础时态与 U1–U6 状语从句/不定式/不定代词；默认严格拦截上述 3 项超前语法及全部九年级语法（过去完成时/虚拟语气/定语从句/倒装句），若孩子学校提前讲了，勾选即可一键放行。
                  </span>
                </span>
              </label>

              <!-- 语文专属：允许校本拓展「《昆虫记》 / 桃花源记 / 小石潭记」一键勾选放行开关 -->
              <label
                v-if="guardTab === '语文'"
                class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer text-[11.5px] transition"
                :class="isCnAdvAllowed(stu) ? 'bg-[#faf3ec] border-[#e4ccb4] text-[#5c2f16]' : 'bg-amber-50/60 border-amber-200 text-amber-950'"
              >
                <input
                  type="checkbox"
                  :checked="isCnAdvAllowed(stu)"
                  @change="toggleCnAdvAllow(stu)"
                  class="accent-[#8b4c28] w-4 h-4 mt-0.5 shrink-0"
                />
                <span>
                  <b>允许校本拓展「《昆虫记》 / 《桃花源记》 / 《小石潭记》」</b>
                  <span class="block text-[10.5px] opacity-80 mt-0.5">
                    2025 统编五四新教材八上名著锁定《红岩》与《红星照耀中国》，古诗文锁定 18 首诗 + 9 篇文言；默认拦截旧教材《昆虫记》及八下/九年级超纲篇目，若孩子学校拓展了上述 3 篇，勾选即可一键放行。
                  </span>
                </span>
              </label>

              <div class="flex flex-wrap gap-1.5">
                <span
                  v-for="r in activeRules(stu)"
                  :key="r"
                  class="text-[11px] px-2 py-0.5 rounded-md bg-red-50 text-red-700 border border-red-200 inline-flex items-center gap-1"
                >
                  🚫 {{ r }}
                  <button @click="removeRule(stu, r)" class="hover:font-bold cursor-pointer">×</button>
                </span>
              </div>
              <div class="flex gap-1.5">
                <input
                  v-model="newRule"
                  @keyup.enter="addRule(stu)"
                  :placeholder="`新增${guardTab}禁用超纲词，回车添加…`"
                  class="flex-1 text-xs px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-white"
                />
                <button @click="addRule(stu)" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-xs cursor-pointer">
                  + 添加
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 本地数据一键备份 / 换机无损恢复 -->
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <b class="text-sm text-[#17261f]">💾 本地学习数据一键备份与换机恢复</b>
            <span class="text-[11px] px-2.5 py-0.5 rounded-full bg-[#eef6f2] text-[#1f6f54] font-semibold whitespace-nowrap shrink-0">100% 离线掌控</span>
          </div>
          <p class="text-xs text-[#607268] leading-relaxed m-0">
            孩子的全部错题卡、实拍试卷照片、每日打卡与已学进度全部保存在本地 <code class="px-1 bg-[#f4f6f4] rounded">user_data/</code>。定期点一次备份，换新电脑或重装系统时一键导入即可 100% 无损迁移！
          </p>

          <label class="flex items-center gap-2 text-xs text-[#2b3831] cursor-pointer">
            <input type="checkbox" v-model="includeMasterKey" class="accent-[#1f6f54] w-4 h-4" />
            <span>同时备份已加密的 AI 接口配置（换机恢复后免重填 API Key；不包含设备激活凭证）</span>
          </label>

          <div class="flex flex-wrap gap-2.5 pt-1">
            <button
              @click="triggerExportBackup"
              class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-bold hover:opacity-95 cursor-pointer"
            >
              ⬇ 一键导出全部数据备份 (.zip)
            </button>
            <button
              @click="restoreInputRef?.click()"
              :disabled="restoring"
              class="px-4 py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] bg-white hover:bg-[#e8f3ee] text-xs font-bold cursor-pointer disabled:opacity-50"
            >
              {{ restoring ? '正在安全校验并恢复…' : '⬆ 从备份包一键恢复数据' }}
            </button>
            <input
              ref="restoreInputRef"
              type="file"
              accept=".zip"
              class="hidden"
              @change="onRestoreFileChange"
            />
          </div>

          <div v-if="backupMsg" class="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 font-semibold">
            {{ backupMsg }}
          </div>
          <div v-if="backupErr" class="p-2.5 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700">
            ⚠️ {{ backupErr }}
          </div>
          <div class="text-[11px] text-[#607268]">
            安全承诺：导入恢复前会自动将您当前数据库备份至 <code class="px-1 bg-[#f4f6f4] rounded">user_data/backups/</code>，绝不会误覆盖激活状态。
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
