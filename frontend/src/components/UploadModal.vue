<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import QRCode from 'qrcode'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import CropThumb from './CropThumb.vue'
import CropBoxEditor from './CropBoxEditor.vue'

const props = defineProps({
  open: Boolean,
  studentId: Number,
  subject: { type: String, default: '数学' },
  aiConfigured: Boolean,
  aiMode: { type: String, default: 'official_promo' },
})
const emit = defineEmits(['close', 'done', 'go-settings', 'open-license'])

const MAX_UPLOAD_PAGES = 6
const MAX_SINGLE_IMAGE_MB = 15

const step = ref(1) // 1 上传 -> 2 识别与确认 -> 3 完成
const examTitle = ref('')
const examDate = ref(new Date().toISOString().slice(0, 10))
const uploading = ref(false)
const analyzing = ref(false)
const retryingPage = ref(null)
const confirming = ref(false)
const errMsg = ref('')
const pageErrors = ref([])
const pageWarnings = ref([])

const uploadData = ref(null)
const items = ref([])
const createdIds = ref([])
const activeIdx = ref(-1)
const cropModal = ref({ open: false, idx: -1 })
const promoQuota = ref(null)

async function refreshPromoQuota() {
  if (props.aiMode !== 'official_promo') {
    promoQuota.value = null
    return
  }
  try {
    promoQuota.value = await api.getPromoQuota()
  } catch {
    promoQuota.value = null
  }
}

function itemsOnPage(pageNo) {
  return items.value
    .map((it, idx) => ({ it, idx }))
    .filter((x) => (x.it.page || 1) === pageNo)
}

function openCropEditor(idx) {
  activeIdx.value = idx
  cropModal.value = { open: true, idx }
}

function onCropConfirm({ box, pagePath, pageUrl, page }) {
  const idx = cropModal.value.idx
  if (idx >= 0 && items.value[idx]) {
    const it = items.value[idx]
    it.box = box
    if (pagePath) it.page_path = pagePath
    if (pageUrl) it.page_url = pageUrl
    if (page) it.page = page
    it.user_adjusted = true
    it.crop_warning = ''
  }
  cropModal.value = { open: false, idx: -1 }
}

// 局域网二维码与手机直传状态
const lanIps = ref([])
const selectedIp = ref('')
const qrMode = ref('snap') // 'snap' 手机直拍 | 'ipad' iPad 大屏复习
const qrDataUrl = ref('')
const copyTip = ref('')
const pollSince = ref('')
let pollTimer = null

const isMobileAccess = computed(() => {
  if (typeof window === 'undefined') return false
  return window.innerWidth < 768 || new URLSearchParams(window.location.search).get('snap') === '1'
})

const qrUrl = computed(() => {
  const port = (typeof window !== 'undefined' && window.location.port) ? window.location.port : '8000'
  const host = selectedIp.value || '127.0.0.1'
  const subQ = `&subject=${encodeURIComponent(props.subject || '数学')}`
  if (qrMode.value === 'snap') {
    return `http://${host}:${port}/?snap=1&student=${props.studentId}${subQ}`
  }
  return `http://${host}:${port}/?student=${props.studentId}${subQ}`
})

async function renderQr() {
  if (!selectedIp.value) return
  try {
    qrDataUrl.value = await QRCode.toDataURL(qrUrl.value, {
      width: 196,
      margin: 1,
      color: { dark: '#141f1a', light: '#ffffff' },
    })
  } catch {
    qrDataUrl.value = ''
  }
}

async function initLanAndPoll() {
  stopPoll()
  const port = parseInt(window.location.port || '8000', 10) || 8000
  try {
    const info = await api.getLanInfo(props.studentId, port)
    lanIps.value = info.all_ips || [info.lan_ip]
    // 优先选 192.168 / 10. 开头的常见局域网地址
    const prefer = lanIps.value.find((ip) => ip.startsWith('192.168.') || ip.startsWith('10.'))
    selectedIp.value = prefer || info.lan_ip || lanIps.value[0] || '127.0.0.1'
    await renderQr()
  } catch {
    selectedIp.value = window.location.hostname
    await renderQr()
  }

  // 记录打开弹窗时的最新时间点，只在电脑端轮询手机新传上来的试卷
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  pollSince.value = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())} ${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`

  if (!isMobileAccess.value) {
    pollTimer = setInterval(async () => {
      if (!props.open || step.value !== 1) return
      try {
        const res = await api.getLatestUpload(props.studentId, pollSince.value, props.subject)
        if (res.found) {
          stopPoll()
          uploadData.value = res
          if (res.exam_title) examTitle.value = res.exam_title
          if (res.exam_date) examDate.value = res.exam_date
          step.value = 2
          if (props.aiConfigured) {
            await runAnalyze()
          } else {
            errMsg.value = '已收到手机刚传上来的试卷！请先配置 BYOK API 接口，或点下方手动补录。'
          }
        }
      } catch {}
    }, 3000)
  }
}

function stopPoll() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

async function copyQrUrl() {
  try {
    await navigator.clipboard.writeText(qrUrl.value)
    copyTip.value = '已复制'
    setTimeout(() => (copyTip.value = ''), 1800)
  } catch {
    window.prompt('复制这个局域网地址：', qrUrl.value)
  }
}

function reset() {
  step.value = 1
  errMsg.value = ''
  pageErrors.value = []
  pageWarnings.value = []
  retryingPage.value = null
  uploadData.value = null
  items.value = []
  createdIds.value = []
  if (props.open) initLanAndPoll()
}

async function onFileChange(e) {
  const files = Array.from(e.target.files || [])
  e.target.value = ''
  if (!files.length) return
  errMsg.value = ''
  if (files.length > MAX_UPLOAD_PAGES) {
    errMsg.value = `单次最多上传 ${MAX_UPLOAD_PAGES} 张试卷照片（您本次选择了 ${files.length} 张）。一套完整试卷通常 4~6 页，请按套分批上传，既可避免识别超时、节省 API 费用，也方便按试卷名归档。`
    return
  }
  const oversized = files.find((f) => f.size > MAX_SINGLE_IMAGE_MB * 1024 * 1024)
  if (oversized) {
    const mb = (oversized.size / (1024 * 1024)).toFixed(1)
    errMsg.value = `照片「${oversized.name}」体积约 ${mb} MB，超过单张 ${MAX_SINGLE_IMAGE_MB} MB 上限，请先压缩或重新拍摄后再传。`
    return
  }
  stopPoll()
  uploading.value = true
  try {
    const fd = new FormData()
    files.forEach((f) => fd.append('files', f))
    fd.append('student_id', String(props.studentId))
    fd.append('subject', props.subject || '数学')
    fd.append('exam_title', examTitle.value)
    fd.append('exam_date', examDate.value)
    uploadData.value = await api.uploadPhotos(fd)
    step.value = 2
    if (props.aiConfigured) {
      await runAnalyze()
    } else {
      errMsg.value = '尚未配置 BYOK AI 接口，您可以先去「家长与 API」填入模型地址，或点下方手动添加错题条目。'
    }
  } catch (err) {
    errMsg.value = err.message
  } finally {
    uploading.value = false
  }
}

async function runAnalyze(onlyPage = null) {
  if (!uploadData.value) return
  if (onlyPage != null) {
    retryingPage.value = onlyPage
  } else {
    analyzing.value = true
    pageErrors.value = []
    pageWarnings.value = []
  }
  errMsg.value = ''
  try {
    const res = await api.analyzeUpload(uploadData.value.upload_id, onlyPage)
    if (res.promo_quota) promoQuota.value = res.promo_quota
    if (!examTitle.value && res.exam_title) examTitle.value = res.exam_title
    items.value = (res.items || []).map((it) => ({
      ...it,
      selected: true,
      editing: false,
      user_adjusted: false,
      stem_txt: it.stem_txt || '',
      has_figure: !!it.has_figure,
      crop_warning: it.crop_warning || '',
      stepsText: (it.steps || []).join('\n'),
    }))
    if (onlyPage != null) {
      pageErrors.value = pageErrors.value.filter((pe) => pe.page !== onlyPage).concat(res.page_errors || [])
      pageWarnings.value = pageWarnings.value.filter((pw) => pw.page !== onlyPage).concat(res.page_warnings || [])
    } else {
      pageErrors.value = res.page_errors || []
      pageWarnings.value = res.page_warnings || []
    }
    if (!items.value.length && !pageErrors.value.length) {
      errMsg.value = 'AI 未从照片中识别到明显错题，您可以点下方「+ 手动补录一题」。'
    }
  } catch (err) {
    errMsg.value = err.message
  } finally {
    analyzing.value = false
    retryingPage.value = null
  }
}

function addManualItem() {
  const f = uploadData.value?.files?.[0]
  items.value.push({
    selected: true,
    editing: true,
    user_adjusted: true,
    page: f?.page || 1,
    page_path: f?.path || '',
    page_url: f?.url || '',
    qno: `第 ${items.value.length + 1} 题`,
    kp: props.subject === '语文' ? '1.1' : (props.subject === '英语' ? '7.1' : (props.subject === '化学' ? '3.5' : (props.subject === '物理' ? '4.5' : '21.6'))),
    stem_txt: '',
    has_figure: false,
    crop_warning: '',
    kaofa: '',
    kaofa_kw: [],
    student_ans: '',
    correct_ans: '',
    wrong_txt: '',
    why_txt: '',
    fix_txt: '',
    stepsText: '',
    teach: true,
    confidence: 1.0,
    guard_passed: true,
    guard_hits: [],
    box: { x: 0.02, y: 0.05, w: 0.96, h: 0.28 },
  })
}

async function confirmAll() {
  const chosen = items.value.filter((x) => x.selected)
  if (!chosen.length) {
    errMsg.value = '请至少勾选一道要入库的错题'
    return
  }
  confirming.value = true
  errMsg.value = ''
  try {
    const res = await api.confirmUpload(uploadData.value.upload_id, {
      exam_title: examTitle.value || `${props.subject || '数学'}练习`,
      exam_date: examDate.value,
      items: chosen.map((it) => ({
        page: it.page || 1,
        page_path: it.page_path,
        qno: it.qno,
        kp: it.kp || (props.subject === '语文' ? '1.1' : (props.subject === '英语' ? '0.1' : (props.subject === '化学' ? '1.1' : (props.subject === '物理' ? '1.1' : '19.1')))),
        stem_txt: it.stem_txt || '',
        has_figure: !!it.has_figure,
        kaofa: it.kaofa || '',
        kaofa_kw: it.kaofa_kw || [],
        student_ans: it.student_ans || '',
        correct_ans: it.correct_ans || '',
        wrong_txt: it.wrong_txt || '',
        why_txt: it.why_txt || '',
        fix_txt: it.fix_txt || '',
        steps: (it.stepsText || '').split('\n').map((s) => s.trim()).filter(Boolean),
        teach: !!it.teach,
        user_adjusted: !!it.user_adjusted,
        box: it.box || { x: 0.02, y: 0.05, w: 0.96, h: 0.28 },
      })),
    })
    createdIds.value = res.created_ids || []
    step.value = 3
    emit('done')
  } catch (err) {
    errMsg.value = err.message
  } finally {
    confirming.value = false
  }
}

function closeSelf() {
  stopPoll()
  step.value = 1
  errMsg.value = ''
  pageErrors.value = []
  pageWarnings.value = []
  retryingPage.value = null
  uploadData.value = null
  items.value = []
  createdIds.value = []
  emit('close')
}

watch(() => props.open, (isOpen) => {
  if (isOpen) {
    refreshPromoQuota()
    if (step.value === 1) initLanAndPoll()
  } else {
    stopPoll()
  }
})
watch([selectedIp, qrMode], renderQr)
onUnmounted(stopPoll)
</script>

<template>
  <div v-if="open" class="no-print fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/55 backdrop-blur-xs" @click.self="closeSelf">
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden">
      <div class="px-5 py-3.5 border-b border-[#e6ece8] flex items-center justify-between">
        <div>
          <div class="font-bold text-sm">📷 手机扫码直拍 / 电脑选图录错题</div>
          <div class="text-xs text-[#607268]">手机同 Wi-Fi 扫右侧二维码拍完即传 → 电脑 3 秒自动感应并调 BYOK AI 识别 → 确认自动配同考法 3 题</div>
        </div>
        <button @click="closeSelf" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer">×</button>
      </div>

      <div class="p-5 overflow-y-auto flex-1 space-y-4">
        <!-- 步骤条 + 当前识卷通道/免配置剩余页数提示 -->
        <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div class="flex flex-wrap items-center gap-2">
            <span v-for="(s, idx) in ['1. 手机扫码直拍 / 电脑选图', '2. AI 识别与家长确认', '3. 同步到错题攻克']" :key="s"
              class="px-3 py-1 rounded-full"
              :class="step >= idx + 1 ? 'bg-[#1f6f54] text-white font-semibold' : 'bg-[#f4f6f4] text-[#607268]'"
            >{{ s }}</span>
          </div>
          <div v-if="aiMode === 'official_promo' && promoQuota?.ok" class="flex items-center gap-2 text-[11px]">
            <span
              class="px-2.5 py-1 rounded-full border font-semibold"
              :class="promoQuota.can_use ? 'bg-[#eef6f2] border-[#bfe0d0] text-[#14533c]' : 'bg-amber-50 border-amber-300 text-amber-900'"
            >
              ✨ 免配置通道 · 本机累计余 {{ promoQuota.device_remaining }}/{{ promoQuota.device_limit }} 页（今日余 {{ promoQuota.daily_remaining ?? 20 }}/{{ promoQuota.daily_limit ?? 20 }}）
            </span>
            <button type="button" @click="closeSelf(); emit('go-settings')" class="text-[#1f6f54] hover:underline cursor-pointer">
              切换自备 API →
            </button>
          </div>
          <div v-else-if="aiMode === 'byok'" class="text-[11px] text-[#607268]">
            🔑 当前使用自备 API（不限页数）
          </div>
        </div>

        <div v-if="aiMode === 'official_promo' && promoQuota && !promoQuota.can_use && !errMsg" class="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs flex flex-wrap items-center justify-between gap-2 leading-relaxed">
          <span>⚠️ {{ promoQuota.reason }}</span>
          <div class="flex gap-2 shrink-0">
            <button v-if="promoQuota.ok && !promoQuota.activated && promoQuota.global_remaining > 0" @click="closeSelf(); emit('open-license')" class="px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">
              🔑 激活解锁 50 页 →
            </button>
            <button @click="closeSelf(); emit('go-settings')" class="px-2.5 py-1 rounded-lg border border-[#1f6f54] text-[#1f6f54] bg-white font-semibold cursor-pointer">
              填写自己的 API（2 分钟教程）→
            </button>
          </div>
        </div>

        <div v-if="errMsg" class="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs flex flex-wrap items-center justify-between gap-2 leading-relaxed">
          <span>⚠️ {{ errMsg }}</span>
          <div class="flex gap-2 shrink-0">
            <button v-if="errMsg.includes('激活') || errMsg.includes('免费')" @click="closeSelf(); emit('open-license')" class="px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">
              🔑 立即解锁完整版 →
            </button>
            <button v-if="!aiConfigured || /API|密钥|余额|模型|连接|额度|领完|用完/.test(errMsg)" @click="closeSelf(); emit('go-settings')" class="px-2.5 py-1 rounded-lg border border-[#1f6f54] text-[#1f6f54] bg-white font-semibold cursor-pointer">
              填写 / 检查 API 设置 →
            </button>
          </div>
        </div>

        <!-- 逐页告警（例如单页错题过多触发截断抢救） -->
        <div v-if="pageWarnings.length" class="space-y-1.5">
          <div v-for="pw in pageWarnings" :key="'pw-' + pw.page" class="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs leading-relaxed">
            💡 <b>第 {{ pw.page }} 页提示：</b>{{ pw.message }}
          </div>
        </div>

        <!-- 逐页失败容错卡（保留其他成功页，仅重试失败页） -->
        <div v-if="pageErrors.length" class="space-y-2">
          <div v-for="pe in pageErrors" :key="'pe-' + pe.page" class="p-3 rounded-xl bg-red-50 border border-red-200 text-red-900 text-xs flex flex-wrap items-center justify-between gap-2 leading-relaxed">
            <div>
              <b>⚠️ 第 {{ pe.page }} 页识别失败（其他页已保留）：</b>{{ pe.message }}
            </div>
            <div class="flex gap-2 shrink-0">
              <button
                @click="runAnalyze(pe.page)"
                :disabled="retryingPage === pe.page || analyzing"
                class="px-2.5 py-1 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 disabled:opacity-50 cursor-pointer"
              >
                {{ retryingPage === pe.page ? '重试中…' : `🔄 仅重试第 ${pe.page} 页` }}
              </button>
              <button v-if="/API|密钥|余额|模型|连接/.test(pe.message)" @click="closeSelf(); emit('go-settings')" class="px-2.5 py-1 rounded-lg border border-red-300 bg-white text-red-800 font-semibold cursor-pointer">
                检查 API
              </button>
            </div>
          </div>
        </div>

        <!-- Step 1: 手机直拍 + 局域网二维码 -->
        <div v-if="step === 1" class="space-y-4">
          <div class="grid sm:grid-cols-2 gap-3 text-xs">
            <label class="block">
              <span class="font-semibold">试卷名称（可留空，AI 自动读卷头）</span>
              <input v-model="examTitle" :placeholder="subject === '语文' ? '如：八上语文期末练习（1）' : (subject === '英语' ? '如：八上英语期末练习（1）' : (subject === '化学' ? '如：八上化学小练习（1）' : (subject === '物理' ? '如：八上物理小练习（1）' : '如：八上数学小练习（13）')))" class="w-full mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]" />
            </label>
            <label class="block">
              <span class="font-semibold">考试日期</span>
              <input v-model="examDate" type="date" class="w-full mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]" />
            </label>
          </div>

          <div class="grid md:grid-cols-2 gap-4">
            <!-- 左卡：直接拍照/选图 -->
            <div class="space-y-3 flex flex-col">
              <label class="flex-1 p-6 rounded-2xl border-2 border-dashed border-[#1f6f54]/45 bg-[#f4faf7] hover:border-[#1f6f54] text-center cursor-pointer flex flex-col items-center justify-center gap-2 transition">
                <span class="text-4xl">📸</span>
                <b class="text-sm text-[#1f6f54]">{{ isMobileAccess ? '点击立即调手机相机拍试卷' : '从电脑选择整页试卷照片（单次最多 6 页）' }}</b>
                <span class="text-xs text-[#607268]">单次最多 {{ MAX_UPLOAD_PAGES }} 页、单张 ≤ {{ MAX_SINGLE_IMAGE_MB }} MB（刚好覆盖一整套试卷，多套建议按套分批上传）</span>
                <input
                  type="file"
                  accept="image/*"
                  :capture="isMobileAccess ? 'environment' : undefined"
                  multiple
                  class="hidden"
                  @change="onFileChange"
                />
                <span class="mt-2 px-5 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-xs">
                  {{ uploading ? '上传并旋正中…' : (isMobileAccess ? '打开相机 / 相册' : '选择试卷照片') }}
                </span>
              </label>

              <label v-if="isMobileAccess" class="p-3 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] text-center text-xs cursor-pointer hover:border-[#1f6f54]">
                🖼️ 从手机相册多选已拍好的照片
                <input type="file" accept="image/*" multiple class="hidden" @change="onFileChange" />
              </label>
            </div>

            <!-- 右卡：局域网二维码（电脑端显示，手机扫码即拍即传 / iPad 扫码大屏复习） -->
            <div class="p-5 rounded-2xl border border-[#dfe6e1] bg-[#f9faf9] flex flex-col items-center text-center gap-3">
              <div class="flex gap-1.5 text-[11px] bg-white p-1 rounded-xl border border-[#e6ece8]">
                <button
                  @click="qrMode = 'snap'"
                  class="px-2.5 py-1 rounded-lg cursor-pointer transition"
                  :class="qrMode === 'snap' ? 'bg-[#1f6f54] text-white font-semibold' : 'text-[#607268]'"
                >
                  📱 手机扫码直拍
                </button>
                <button
                  @click="qrMode = 'ipad'"
                  class="px-2.5 py-1 rounded-lg cursor-pointer transition"
                  :class="qrMode === 'ipad' ? 'bg-[#1f6f54] text-white font-semibold' : 'text-[#607268]'"
                >
                  📲 iPad 扫码大屏复习
                </button>
              </div>

              <div class="p-2.5 bg-white rounded-2xl border border-[#dfe6e1] shadow-xs">
                <img v-if="qrDataUrl" :src="qrDataUrl" class="w-40 h-40 block" alt="局域网二维码" />
                <div v-else class="w-40 h-40 flex items-center justify-center text-xs text-[#607268]">生成二维码中…</div>
              </div>

              <div class="w-full space-y-1.5 text-xs">
                <div class="font-semibold text-[#17261f]">
                  {{ qrMode === 'snap' ? '手机连家里同一 Wi-Fi，扫码即可直接拍卷上传' : 'iPad 连同一 Wi-Fi 扫码，免装软件同步看精讲与动图' }}
                </div>
                <div class="flex items-center justify-center gap-1.5">
                  <code class="px-2 py-1 rounded bg-white border border-[#e6ece8] text-[11px] text-[#1f6f54] truncate max-w-[230px]">{{ qrUrl }}</code>
                  <button @click="copyQrUrl" class="px-2 py-1 rounded border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[11px] cursor-pointer">
                    {{ copyTip || '复制' }}
                  </button>
                </div>

                <!-- 多网卡切换（兼容 VPN / 虚拟机） -->
                <div v-if="lanIps.length > 1" class="flex items-center justify-center gap-1.5 pt-1 text-[11px] text-[#607268]">
                  <span>扫不开？切换网卡 IP：</span>
                  <select v-model="selectedIp" class="px-2 py-0.5 rounded border border-[#dfe6e1] bg-white text-[11px]">
                    <option v-for="ip in lanIps" :key="ip" :value="ip">{{ ip }}</option>
                  </select>
                </div>

                <div v-if="!isMobileAccess && qrMode === 'snap'" class="text-[11px] text-emerald-700 pt-1 flex items-center justify-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                  <span>正在静默等待手机传图… 拍完上传后这里会自动跳转</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Step 2: 识别结果与人工确认 -->
        <div v-else-if="step === 2" class="space-y-4">
          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span>已收到 <b>{{ uploadData?.files?.length || 0 }}</b> 页试卷</span>
            <button @click="runAnalyze()" :disabled="analyzing || retryingPage !== null" class="px-3 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer disabled:opacity-50">
              {{ analyzing ? '正在逐页调用 BYOK 视觉模型识别中…' : '✨ 重新识别全部页' }}
            </button>
            <button @click="addManualItem" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">
              + 手动补录一题
            </button>
          </div>

          <div class="grid md:grid-cols-[290px_1fr] gap-4 items-start">
            <div class="space-y-3 md:sticky md:top-0">
              <div v-for="f in uploadData?.files" :key="f.page" class="rounded-xl border border-[#dfe6e1] overflow-hidden bg-[#f9faf9]">
                <div class="relative select-none">
                  <img :src="f.url" class="w-full h-auto block" alt="上传试卷" />
                  <!-- 实时叠画每道题的裁剪定位框（点击直接打开大图拖拽微调） -->
                  <button
                    v-for="entry in itemsOnPage(f.page)"
                    :key="'ov-' + entry.idx"
                    type="button"
                    @click="openCropEditor(entry.idx)"
                    @mouseenter="activeIdx = entry.idx"
                    class="absolute text-left transition cursor-pointer group"
                    :style="{
                      left: `${(entry.it.box?.x || 0) * 100}%`,
                      top: `${(entry.it.box?.y || 0) * 100}%`,
                      width: `${(entry.it.box?.w || 0.9) * 100}%`,
                      height: `${(entry.it.box?.h || 0.2) * 100}%`,
                    }"
                    :class="
                      entry.it.crop_warning
                        ? 'border-2 border-red-500 bg-red-500/15'
                        : activeIdx === entry.idx
                          ? 'border-2 border-[#1f6f54] bg-[#1f6f54]/15 z-10'
                          : 'border-[1.5px] border-blue-500/80 bg-blue-500/5 hover:bg-blue-500/15'
                    "
                    :title="`点击微调 ${entry.it.qno} 的裁剪框`"
                  >
                    <span
                      class="inline-block px-1 py-0.5 text-[9.5px] font-bold leading-none text-white rounded-br"
                      :class="entry.it.crop_warning ? 'bg-red-600' : activeIdx === entry.idx ? 'bg-[#1f6f54]' : 'bg-blue-600/90'"
                    >
                      #{{ entry.idx + 1 }} {{ entry.it.qno }}
                    </span>
                  </button>
                </div>
                <div class="text-[11px] text-center py-1 text-[#607268]">
                  第 {{ f.page }} 页 ({{ f.w }}×{{ f.h }}) · 点击红/蓝框可拖拽调框
                </div>
              </div>
            </div>

            <div class="space-y-3">
              <div v-if="analyzing" class="p-8 rounded-xl border border-[#e6ece8] text-center text-xs text-[#607268]">
                ⏳ 正在逐页调用您配置的视觉模型（已启用 0~100 坐标标尺辅助定位 + 题干转录），每页约 10–30 秒…
              </div>
              <div
                v-for="(it, idx) in items"
                :key="idx"
                @mouseenter="activeIdx = idx"
                class="p-3.5 rounded-xl border space-y-2.5 text-xs transition"
                :class="
                  it.crop_warning
                    ? 'border-red-300 bg-red-50/30'
                    : it.selected
                      ? (activeIdx === idx ? 'border-[#1f6f54] ring-1 ring-[#1f6f54]/25 bg-[#f9faf9]' : 'border-[#1f6f54] bg-[#f9faf9]')
                      : 'border-[#e6ece8] opacity-60'
                "
              >
                <div class="flex flex-wrap items-center gap-2">
                  <input type="checkbox" v-model="it.selected" class="accent-[#1f6f54] w-4 h-4" />
                  <span class="px-1.5 py-0.5 rounded bg-[#141f1a] text-white font-mono text-[10px]">#{{ idx + 1 }}</span>
                  <input v-model="it.qno" class="w-28 px-2 py-1 rounded border border-[#dfe6e1] bg-white font-bold" />
                  <input v-model="it.kp" placeholder="考点如 21.6" class="w-20 px-2 py-1 rounded border border-[#dfe6e1] bg-white font-mono" />
                  <label class="inline-flex items-center gap-1 text-[11px] text-[#607268] cursor-pointer" title="纯计算/填空题取消勾选后，打印 A4 空白卷时优先印干净无红叉题干">
                    <input type="checkbox" v-model="it.has_figure" class="accent-[#1f6f54]" />
                    <span>含几何图</span>
                  </label>
                  <span v-if="it.confidence < 0.8" class="px-2 py-0.5 rounded bg-amber-100 text-amber-800 font-semibold">
                    置信度 {{ Math.round(it.confidence * 100) }}% · 请复核
                  </span>
                  <span v-if="!it.guard_passed" class="px-2 py-0.5 rounded bg-red-100 text-red-700 font-semibold">
                    ⚠️ 护栏命中：{{ it.guard_hits.join('、') }}
                  </span>
                  <div class="ml-auto flex items-center gap-1.5">
                    <button
                      type="button"
                      @click="openCropEditor(idx)"
                      class="px-2.5 py-1 rounded-lg border text-[11px] font-semibold cursor-pointer transition"
                      :class="it.crop_warning ? 'bg-red-600 text-white border-red-600 hover:bg-red-700' : it.user_adjusted ? 'bg-emerald-50 border-emerald-400 text-emerald-800' : 'bg-white border-[#dfe6e1] text-[#17261f] hover:border-[#1f6f54]'"
                    >
                      {{ it.user_adjusted ? '✓ 已校框 · 重调' : '✂️ 框选微调' }}
                    </button>
                    <button
                      type="button"
                      @click="it.editing = !it.editing"
                      class="px-2.5 py-1 rounded-lg border text-[11px] font-semibold cursor-pointer transition"
                      :class="it.editing ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dfe6e1] text-[#1f6f54] hover:border-[#1f6f54]'"
                    >
                      {{ it.editing ? '✓ 完成微调' : '✏️ 微调原文' }}
                    </button>
                  </div>
                </div>

                <!-- 空白/异常裁图即时告警 -->
                <div v-if="it.crop_warning" class="px-3 py-2 rounded-lg bg-red-50 border border-red-200 text-red-800 text-[11.5px] flex flex-wrap items-center justify-between gap-2">
                  <span>⚠️ {{ it.crop_warning }}</span>
                  <button type="button" @click="openCropEditor(idx)" class="px-2 py-0.5 rounded bg-red-600 text-white font-semibold cursor-pointer">
                    立即拖框修正 →
                  </button>
                </div>

                <!-- 实时裁图缩略预览（告别入库盲盒！） -->
                <div v-if="it.page_url" class="rounded-lg bg-white border border-[#e6ece8] p-2 space-y-1">
                  <div class="flex items-center justify-between text-[10.5px] text-[#607268]">
                    <span>📷 裁图预览（第 {{ it.page || 1 }} 页 · 点击图片可直接拖框修正）</span>
                    <button type="button" @click="openCropEditor(idx)" class="text-[#1f6f54] font-semibold hover:underline cursor-pointer">
                      框偏了？点此微调 ✂️
                    </button>
                  </div>
                  <div @click="openCropEditor(idx)" class="cursor-pointer flex justify-center">
                    <CropThumb :src="it.page_url" :box="it.box" :max-width="580" :max-height="150" />
                  </div>
                </div>

                <!-- 默认：统一印刷级公式预览态（纯净题干 + 根号顶线、上下分子分母、真实幂次上标） -->
                <div v-if="!it.editing" class="space-y-2">
                  <div v-if="it.stem_txt" class="px-2.5 py-2 rounded-lg bg-white border border-[#cde6da] math-rich">
                    <span class="text-[#1f6f54] font-bold mr-1">纯净题干：</span>
                    <span class="text-[#17261f]" v-html="renderMathHtml(it.stem_txt)"></span>
                  </div>
                  <div class="grid sm:grid-cols-2 gap-2">
                    <div class="px-2.5 py-1.5 rounded-lg bg-red-50/70 border border-red-200/70 math-rich">
                      <span class="text-red-700 font-bold mr-1">孩子作答：</span>
                      <span v-html="renderMathHtml(it.student_ans || '未作答')"></span>
                    </div>
                    <div class="px-2.5 py-1.5 rounded-lg bg-emerald-50/80 border border-emerald-200/80 math-rich">
                      <span class="text-emerald-800 font-bold mr-1">正确答案：</span>
                      <span class="font-semibold text-emerald-900" v-html="renderMathHtml(it.correct_ans || '待补充')"></span>
                    </div>
                  </div>
                  <div v-if="it.kaofa" class="px-2.5 py-1.5 rounded-lg bg-white border border-[#e6ece8] math-rich">
                    <span class="text-[#607268] font-semibold mr-1">考法：</span>
                    <span v-html="renderMathHtml(it.kaofa)"></span>
                  </div>
                  <div v-if="it.wrong_txt" class="px-2.5 py-1.5 rounded-lg bg-white border-l-3 border-red-400 math-rich">
                    <span class="text-red-700 font-bold mr-1">错因：</span>
                    <span v-html="renderMathHtml(it.wrong_txt)"></span>
                  </div>
                  <div v-if="it.stepsText" class="px-2.5 py-1.5 rounded-lg bg-white border-l-3 border-blue-500 math-rich">
                    <div class="text-blue-800 font-bold mb-0.5">解题步骤：</div>
                    <div v-html="renderMathHtml(it.stepsText)"></div>
                  </div>
                </div>

                <!-- 展开编辑态：可随时修改原文与纯净题干 -->
                <template v-else>
                  <textarea v-model="it.stem_txt" rows="2" placeholder="纯净印刷版题干（去掉手写与红叉，用于展示和打印 A4 空白重做卷）" class="w-full px-2 py-1.5 rounded border border-[#dfe6e1] bg-white"></textarea>
                  <div class="grid sm:grid-cols-2 gap-2">
                    <input v-model="it.student_ans" placeholder="孩子作答" class="px-2 py-1 rounded border border-[#dfe6e1] bg-white" />
                    <input v-model="it.correct_ans" placeholder="正确答案" class="px-2 py-1 rounded border border-[#dfe6e1] bg-white" />
                  </div>
                  <input v-model="it.kaofa" placeholder="考法一句话概括（用于匹配同考法题）" class="w-full px-2 py-1 rounded border border-[#dfe6e1] bg-white" />
                  <textarea v-model="it.wrong_txt" rows="2" placeholder="错在哪…" class="w-full px-2 py-1 rounded border border-[#dfe6e1] bg-white"></textarea>
                  <textarea v-model="it.stepsText" rows="3" placeholder="解题步骤（每行一步，仅用八上工具）" class="w-full px-2 py-1 rounded border border-[#dfe6e1] bg-white"></textarea>
                </template>
              </div>
            </div>
          </div>

          <div class="flex justify-end gap-2 pt-2 border-t border-[#e6ece8]">
            <button @click="reset" class="px-4 py-2 rounded-xl border border-[#dfe6e1] text-xs cursor-pointer">重新上传</button>
            <button @click="confirmAll" :disabled="confirming || !items.length" class="px-5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold disabled:opacity-40 cursor-pointer">
              {{ confirming ? '裁图并匹配同考法中…' : '确认入库并自动配同考法 3 题 →' }}
            </button>
          </div>
        </div>

        <!-- Step 3: 完成 -->
        <div v-else class="py-8 text-center space-y-3">
          <div class="text-5xl">🎉</div>
          <div class="text-base font-bold">已成功入库 {{ createdIds.length }} 道错题卡！</div>
          <p class="text-xs text-[#607268]">系统已自动裁出单题图、完成八上超纲护栏校验，并从真题库为每道错题匹配了 3 道同考法检验题。</p>
          <div class="flex justify-center gap-2 pt-2">
            <button @click="closeSelf" class="px-5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer">
              立即查看错题攻克 →
            </button>
            <button @click="reset" class="px-4 py-2 rounded-xl border border-[#dfe6e1] text-xs cursor-pointer">
              继续拍下一张
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 入库前可视化拖拽框选微调弹层 -->
    <CropBoxEditor
      :open="cropModal.open"
      :title="`调整「${items[cropModal.idx]?.qno || '本题'}」的裁剪框`"
      :pages="uploadData?.files || []"
      :active-page-path="items[cropModal.idx]?.page_path || ''"
      :box="items[cropModal.idx]?.box || { x: 0.02, y: 0.05, w: 0.96, h: 0.25 }"
      @close="cropModal = { open: false, idx: -1 }"
      @confirm="onCropConfirm"
    />
  </div>
</template>
