<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const props = defineProps({
  students: Array,
})
const emit = defineEmits(['changed'])

const form = ref({
  provider: 'openai_compat',
  base_url: '',
  api_key: '',
  vision_model: '',
  text_model: '',
  guard_enabled: true,
})
const meta = ref({
  api_key_masked: '',
  has_api_key: false,
  last_tested_at: '',
  last_test_ok: false,
  last_test_msg: '',
})
const saving = ref(false)
const testing = ref(false)
const fetchingModels = ref(false)
const availableModels = ref([])
const testResult = ref(null)
const saveMsg = ref('')

// 当前编辑的孩子护栏规则
const newRule = ref('')

async function loadAi() {
  const res = await api.getAiSettings()
  form.value.provider = res.provider || 'openai_compat'
  form.value.base_url = res.base_url || ''
  form.value.api_key = '' // 安全设计：不回显明文密钥
  form.value.vision_model = res.vision_model || ''
  form.value.text_model = res.text_model || ''
  form.value.guard_enabled = res.guard_enabled !== false
  meta.value = res
}

async function saveAi() {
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
    saveMsg.value = '✅ 已加密保存 API 配置'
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
  } else if (p === 'deepseek') {
    form.value.base_url = 'https://api.deepseek.com/v1'
    form.value.text_model = 'deepseek-chat'
  }
}

async function addRule(stu) {
  const r = newRule.value.trim()
  if (!r) return
  const rules = [...(stu.forbidden_rules || [])]
  if (!rules.includes(r)) rules.push(r)
  await api.updateStudent(stu.id, { ...stu, forbidden_rules: rules })
  newRule.value = ''
  emit('changed')
}

async function removeRule(stu, rule) {
  const rules = (stu.forbidden_rules || []).filter((x) => x !== rule)
  await api.updateStudent(stu.id, { ...stu, forbidden_rules: rules })
  emit('changed')
}

onMounted(loadAi)
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-5">
    <div>
      <h2 class="text-lg font-bold">家长中心 · 自备 AI 接口（BYOK）与孩子档案</h2>
      <p class="text-xs text-[#607268] mt-0.5">
        支持直接填入你家本地搭的 Qwen 4.0（或任意 OpenAI 兼容接口）；未来对外开放后，每个家庭独立配置自己的 API Key
      </p>
    </div>

    <div class="grid lg:grid-cols-2 gap-5 items-start">
      <!-- BYOK 配置卡 -->
      <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-4">
        <div class="flex items-center justify-between">
          <b class="text-sm">🔑 自备大模型 API 配置</b>
          <span
            class="text-xs px-2.5 py-0.5 rounded-full border font-semibold"
            :class="meta.last_test_ok ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-[#f4f6f4] text-[#607268] border-[#dfe6e1]'"
          >
            {{ meta.last_test_ok ? '● 已连通' : '○ 待测试' }}
          </span>
        </div>

        <!-- 快捷填充模板 -->
        <div class="flex flex-wrap gap-1.5 text-xs">
          <span class="text-[#607268] py-1">快捷模板：</span>
          <button @click="applyPreset('local_qwen')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            本地 Qwen 4.0 / vLLM
          </button>
          <button @click="applyPreset('dashscope')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            阿里云百炼（通义）
          </button>
          <button @click="applyPreset('deepseek')" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
            DeepSeek
          </button>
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
      </div>

      <!-- 右侧：孩子档案 + 超纲护栏 + 域名部署信息 -->
      <div class="space-y-4">
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-3">
          <b class="text-sm">👨‍👧‍👦 家庭孩子档案（已支持双孩与全学段扩展）</b>
          <div v-for="stu in students" :key="stu.id" class="p-3.5 rounded-xl border border-[#e6ece8] bg-[#f9faf9] space-y-2.5">
            <div class="flex items-center gap-2.5">
              <span class="text-2xl">{{ stu.avatar }}</span>
              <div class="flex-1">
                <div class="text-sm font-bold">{{ stu.name }} · {{ stu.grade_term }}</div>
                <div class="text-xs text-[#607268]">{{ stu.region }} · {{ stu.textbook }} · {{ stu.stage }}</div>
              </div>
              <span
                class="text-xs px-2 py-0.5 rounded-full"
                :class="stu.curriculum_key === 'sh-hujiao-8a' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'"
              >
                {{ stu.curriculum_key === 'sh-hujiao-8a' ? '八上数学已开通' : '预留档案' }}
              </span>
            </div>

            <div v-if="stu.curriculum_key === 'sh-hujiao-8a'" class="pt-2 border-t border-[#e6ece8] space-y-2">
              <div class="text-xs font-semibold text-[#607268]">🛡 本学期超纲禁用规则（点击 × 可删）</div>
              <div class="flex flex-wrap gap-1.5">
                <span
                  v-for="r in stu.forbidden_rules"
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
                  placeholder="新增禁用超纲词，回车添加…"
                  class="flex-1 text-xs px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-white"
                />
                <button @click="addRule(stu)" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-xs cursor-pointer">
                  + 添加
                </button>
              </div>
            </div>
          </div>
        </div>

        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 text-xs space-y-1.5 text-[#607268]">
          <b class="text-sm text-[#17261f]">🌐 云服务器与子域名就绪（learnbox.cc）</b>
          <div>· 推荐子域名：<code class="px-1.5 py-0.5 rounded bg-[#f4f6f4] text-[#1f6f54] font-semibold">k12.learnbox.cc</code> 或 <code class="px-1.5 py-0.5 rounded bg-[#f4f6f4] text-[#1f6f54] font-semibold">study.learnbox.cc</code></div>
          <div>· 已在 <code class="px-1 py-0.5 rounded bg-[#f4f6f4]">D:\LearnBox-Web\deploy\</code> 预置 Docker Compose + Caddy 自动 HTTPS 证书配置，上线后手机外网打开即可直接调相机拍试卷。</div>
        </div>
      </div>
    </div>
  </div>
</template>
