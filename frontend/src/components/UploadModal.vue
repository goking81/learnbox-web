<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import QRCode from 'qrcode'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import CropThumb from './CropThumb.vue'
import CropBoxEditor from './CropBoxEditor.vue'
import MobileSingleCropper from './MobileSingleCropper.vue'

const props = defineProps({
  open: Boolean,
  studentId: Number,
  subject: { type: String, default: '数学' },
  aiConfigured: Boolean,
  aiMode: { type: String, default: 'official_promo' },
  cloudMode: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'done', 'go-settings', 'open-license'])

const MAX_UPLOAD_PAGES = 6
const MAX_SINGLE_IMAGE_MB = 15

// 拍卷模式：'single' 拍单题（当场拉白框切题即识） | 'full' 拍整页（连拍多页扫全卷）
const captureMode = ref('full')
const singleCropper = ref({ open: false, file: null })
const lastAnalyzeSingle = ref(false)

const step = ref(1) // 1 拍照/选图队列 -> 2 识别与确认 -> 3 完成 -> 4 手机已传至电脑提示
const examTitle = ref('')
const examDate = ref(new Date().toISOString().slice(0, 10))
const uploading = ref(false)
const analyzing = ref(false)
const analyzingDeep = ref(false)
const analyzeElapsedSec = ref(0)
const analyzeProgress = ref({ done: 0, total: 1 })
let analyzeTickTimer = null
let analyzeRunSeq = 0
const rotatingKey = ref('') // '' | 'all' | 'p1' ...
const retryingPage = ref(null)
const confirming = ref(false)
const errMsg = ref('')
const infoMsg = ref('')
const pageErrors = ref([])
const pageWarnings = ref([])

// 待上传连拍/多选队列（支持手机连续拍多页 + 预览 + 90° 旋正 + 删除后再统一上传）
// item: { id, file, rawUrl, thumbUrl, rotation: 0|90|180|270, origW, origH }
const pendingFiles = ref([])
let pendingSeq = 1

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

// 局域网 / 云端二维码与手机直传状态
const lanIps = ref([])
const selectedIp = ref('')
const cloudOrigin = ref('')
const cloudQrToken = ref('')
const detectedCloudMode = ref(false)
const isCloud = computed(() => props.cloudMode || detectedCloudMode.value)
const qrMode = ref('snap') // 'snap' 手机直拍 | 'ipad' iPad 大屏复习
const qrDataUrl = ref('')
const copyTip = ref('')
const pollSince = ref('')
let pollTimer = null

const isMobileAccess = computed(() => {
  if (typeof window === 'undefined') return false
  return window.innerWidth < 768 || new URLSearchParams(window.location.search).get('snap') === '1'
})

const hasLandscapePending = computed(() =>
  pendingFiles.value.some((pf) => {
    const swap = pf.rotation % 180 !== 0
    const ew = swap ? pf.origH : pf.origW
    const eh = swap ? pf.origW : pf.origH
    return ew > 0 && eh > 0 && ew > eh * 1.15
  }),
)

const hasLandscapeUploaded = computed(() =>
  !lastAnalyzeSingle.value &&
  (uploadData.value?.files || []).some((f) => f.w > 0 && f.h > 0 && f.w > f.h * 1.15),
)

function effectiveSize(pf) {
  const swap = pf.rotation % 180 !== 0
  return {
    w: swap ? pf.origH : pf.origW,
    h: swap ? pf.origW : pf.origH,
  }
}

function isPfLandscape(pf) {
  const { w, h } = effectiveSize(pf)
  return w > 0 && h > 0 && w > h * 1.15
}

// 用 Canvas 渲染带旋转角度的预览缩略图，保证旋转 90° 后纵横比完全真实无裁切
function renderRotatedThumb(rawUrl, rotationDeg) {
  return new Promise((resolve) => {
    const img = new Image()
    img.onload = () => {
      const origW = img.naturalWidth || 0
      const origH = img.naturalHeight || 0
      const deg = ((rotationDeg || 0) % 360 + 360) % 360
      const maxDim = 420
      const scale = Math.min(1, maxDim / Math.max(origW || 1, origH || 1))
      const sw = Math.max(1, Math.round(origW * scale))
      const sh = Math.max(1, Math.round(origH * scale))
      const swap = deg === 90 || deg === 270
      const cw = swap ? sh : sw
      const ch = swap ? sw : sh
      const canvas = document.createElement('canvas')
      canvas.width = cw
      canvas.height = ch
      const ctx = canvas.getContext('2d')
      if (ctx) {
        ctx.translate(cw / 2, ch / 2)
        ctx.rotate((deg * Math.PI) / 180)
        ctx.drawImage(img, -sw / 2, -sh / 2, sw, sh)
        resolve({ thumbUrl: canvas.toDataURL('image/jpeg', 0.8), origW, origH })
      } else {
        resolve({ thumbUrl: rawUrl, origW, origH })
      }
    }
    img.onerror = () => resolve({ thumbUrl: rawUrl, origW: 0, origH: 0 })
    img.src = rawUrl
  })
}

function clearPendingFiles() {
  for (const pf of pendingFiles.value) {
    if (pf.rawUrl) {
      try { URL.revokeObjectURL(pf.rawUrl) } catch {}
    }
  }
  pendingFiles.value = []
}

async function appendPendingFiles(fileList) {
  const incoming = Array.from(fileList || [])
  if (!incoming.length) return
  errMsg.value = ''
  infoMsg.value = ''

  const remain = MAX_UPLOAD_PAGES - pendingFiles.value.length
  if (remain <= 0) {
    errMsg.value = `单次最多上传 ${MAX_UPLOAD_PAGES} 页试卷，请先点下方上传，或删除不需要的页面后再补拍。`
    return
  }

  let toAdd = incoming
  if (incoming.length > remain) {
    toAdd = incoming.slice(0, remain)
    errMsg.value = `单次最多 ${MAX_UPLOAD_PAGES} 页，已自动保留前 ${remain} 张，其余请分批上传。`
  }

  for (const f of toAdd) {
    if (f.size > MAX_SINGLE_IMAGE_MB * 1024 * 1024) {
      const mb = (f.size / (1024 * 1024)).toFixed(1)
      errMsg.value = `照片「${f.name || '未命名'}」体积约 ${mb} MB，超过单张 ${MAX_SINGLE_IMAGE_MB} MB 上限，已跳过。`
      continue
    }
    const rawUrl = URL.createObjectURL(f)
    const entry = {
      id: pendingSeq++,
      file: f,
      rawUrl,
      thumbUrl: rawUrl,
      rotation: 0,
      manualRotated: false,
      origW: 0,
      origH: 0,
    }
    pendingFiles.value.push(entry)
    const idx = pendingFiles.value.length - 1
    renderRotatedThumb(rawUrl, 0).then(({ thumbUrl, origW, origH }) => {
      if (pendingFiles.value[idx] && pendingFiles.value[idx].id === entry.id) {
        pendingFiles.value[idx].thumbUrl = thumbUrl
        pendingFiles.value[idx].origW = origW
        pendingFiles.value[idx].origH = origH
      }
    })
  }
}

async function rotatePending(idx, deltaDeg) {
  const pf = pendingFiles.value[idx]
  if (!pf) return
  pf.rotation = ((pf.rotation + deltaDeg) % 360 + 360) % 360
  pf.manualRotated = true
  const { thumbUrl } = await renderRotatedThumb(pf.rawUrl, pf.rotation)
  pf.thumbUrl = thumbUrl
}

async function rotateAllPending(deltaDeg) {
  for (let i = 0; i < pendingFiles.value.length; i++) {
    await rotatePending(i, deltaDeg)
  }
}

function removePending(idx) {
  const [removed] = pendingFiles.value.splice(idx, 1)
  if (removed?.rawUrl) {
    try { URL.revokeObjectURL(removed.rawUrl) } catch {}
  }
}

async function onCameraOrFileChange(e) {
  const files = Array.from(e.target.files || [])
  e.target.value = ''
  if (!files.length) return
  if (captureMode.value === 'single') {
    const f = files[0]
    errMsg.value = ''
    infoMsg.value = ''
    if (f.size > MAX_SINGLE_IMAGE_MB * 1024 * 1024) {
      const mb = (f.size / (1024 * 1024)).toFixed(1)
      errMsg.value = `照片体积约 ${mb} MB，超过单张 ${MAX_SINGLE_IMAGE_MB} MB 上限，请重新拍摄。`
      return
    }
    singleCropper.value = { open: true, file: f }
    return
  }
  await appendPendingFiles(files)
}

async function onSingleCropConfirm({ file }) {
  singleCropper.value = { open: false, file: null }
  if (!file || uploading.value) return
  errMsg.value = ''
  infoMsg.value = ''
  stopPoll()
  uploading.value = true
  lastAnalyzeSingle.value = true
  try {
    const fd = new FormData()
    fd.append('files', file)
    fd.append('student_id', String(props.studentId))
    fd.append('subject', props.subject || '数学')
    fd.append('exam_title', examTitle.value || `${props.subject || '数学'}单题错题`)
    fd.append('exam_date', examDate.value)
    fd.append('rotations', JSON.stringify([0]))
    fd.append('auto_orient', 'false')
    fd.append('client_analyze', 'true')

    uploadData.value = await api.uploadPhotos(fd)
    step.value = 2
    if (props.aiConfigured) {
      await runAnalyze(null, true)
    } else {
      errMsg.value = '尚未配置 BYOK AI 接口，您可以先去「家长与 API」填入模型地址，或点下方手动补录。'
    }
  } catch (err) {
    errMsg.value = err.message
  } finally {
    uploading.value = false
  }
}

async function submitPendingFiles() {
  if (!pendingFiles.value.length || uploading.value) return
  errMsg.value = ''
  infoMsg.value = ''
  stopPoll()
  uploading.value = true
  try {
    const fd = new FormData()
    const rots = []
    for (const pf of pendingFiles.value) {
      fd.append('files', pf.file)
      rots.push(pf.manualRotated ? (pf.rotation || 0) : null)
    }
    fd.append('student_id', String(props.studentId))
    fd.append('subject', props.subject || '数学')
    fd.append('exam_title', examTitle.value)
    fd.append('exam_date', examDate.value)
    fd.append('rotations', JSON.stringify(rots))
    fd.append('auto_orient', 'true')

    lastAnalyzeSingle.value = false
    uploadData.value = await api.uploadPhotos(fd)
    clearPendingFiles()

    // 手机通过 ?snap=1 扫码连拍上传时，直接提示“已传到电脑”，避免手机小屏卡在识别页跟电脑抢资源
    const isSnapLink = typeof window !== 'undefined' && new URLSearchParams(window.location.search).get('snap') === '1'
    if (isSnapLink) {
      step.value = 4
      return
    }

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

async function continueAnalyzeOnPhone() {
  step.value = 2
  if (props.aiConfigured) {
    await runAnalyze()
  } else {
    errMsg.value = '尚未配置 BYOK AI 接口，您可以先去「家长与 API」填入模型地址，或点下方手动添加错题条目。'
  }
}

// Step 2：原地旋转已上传的试卷页（顺时针 +90 / 逆时针 -90）
async function rotateUploadedPage(pageNo, angleDeg) {
  if (!uploadData.value?.upload_id || rotatingKey.value || analyzing.value) return
  rotatingKey.value = pageNo === 0 ? 'all' : `p${pageNo}`
  errMsg.value = ''
  infoMsg.value = ''
  try {
    const res = await api.rotateUpload(uploadData.value.upload_id, pageNo, angleDeg)
    if (res.files) {
      uploadData.value = { ...uploadData.value, files: res.files }
    }
    // 同步刷新前端当前 items 里的预览地址与旋转后的框坐标
    const urlByPage = new Map((res.files || []).map((f) => [f.page, f.url]))
    const deg = ((angleDeg % 360) + 360) % 360
    for (const it of items.value) {
      const pno = it.page || 1
      if (pageNo === 0 || pno === pageNo) {
        if (urlByPage.has(pno)) it.page_url = urlByPage.get(pno)
        if (it.box) {
          const { x = 0, y = 0, w = 0.9, h = 0.2 } = it.box
          if (deg === 90) {
            it.box = { x: +(1 - (y + h)).toFixed(4), y: +x.toFixed(4), w: +h.toFixed(4), h: +w.toFixed(4) }
          } else if (deg === 270) {
            it.box = { x: +y.toFixed(4), y: +(1 - (x + w)).toFixed(4), w: +h.toFixed(4), h: +w.toFixed(4) }
          } else if (deg === 180) {
            it.box = { x: +(1 - (x + w)).toFixed(4), y: +(1 - (y + h)).toFixed(4), w: +w.toFixed(4), h: +h.toFixed(4) }
          }
        }
      }
    }
    infoMsg.value = pageNo === 0
      ? '已将全部页面旋正！如果之前是在横图状态下识别的，请点击上方「✨ 重新识别全部页」让选框与题干 100% 精准。'
      : `已将第 ${pageNo} 页旋正！如需重算该页选框，请点击「重新识别」或直接点图框微调。`
  } catch (err) {
    errMsg.value = err.message
  } finally {
    rotatingKey.value = ''
  }
}

const qrUrl = computed(() => {
  const subQ = `&subject=${encodeURIComponent(props.subject || '数学')}`
  if (isCloud.value) {
    const origin = cloudOrigin.value || (typeof window !== 'undefined' ? window.location.origin : 'https://app.learnbox.cc')
    const qtQ = cloudQrToken.value ? `&qt=${encodeURIComponent(cloudQrToken.value)}` : ''
    if (qrMode.value === 'snap') {
      return `${origin}/?snap=1&student=${props.studentId}${subQ}${qtQ}`
    }
    return `${origin}/?student=${props.studentId}${subQ}${qtQ}`
  }
  const port = (typeof window !== 'undefined' && window.location.port) ? window.location.port : '8000'
  const host = selectedIp.value || '127.0.0.1'
  if (qrMode.value === 'snap') {
    return `http://${host}:${port}/?snap=1&student=${props.studentId}${subQ}`
  }
  return `http://${host}:${port}/?student=${props.studentId}${subQ}`
})

const qrDisplayUrl = computed(() => {
  const subQ = `&subject=${encodeURIComponent(props.subject || '数学')}`
  if (isCloud.value) {
    const origin = cloudOrigin.value || (typeof window !== 'undefined' ? window.location.origin : 'https://app.learnbox.cc')
    return qrMode.value === 'snap'
      ? `${origin}/?snap=1&student=${props.studentId}${subQ}`
      : `${origin}/?student=${props.studentId}${subQ}`
  }
  return qrUrl.value
})

async function renderQr() {
  if (!isCloud.value && !selectedIp.value) return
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
    if (info.cloud_mode || props.cloudMode) {
      detectedCloudMode.value = true
      cloudOrigin.value = info.public_origin || (typeof window !== 'undefined' ? window.location.origin : 'https://app.learnbox.cc')
      cloudQrToken.value = info.qr_token || ''
      lanIps.value = []
      selectedIp.value = ''
      await renderQr()
    } else {
      lanIps.value = info.all_ips || [info.lan_ip]
      const prefer = lanIps.value.find((ip) => ip.startsWith('192.168.') || ip.startsWith('10.'))
      selectedIp.value = prefer || info.lan_ip || lanIps.value[0] || '127.0.0.1'
      await renderQr()
    }
  } catch {
    if (props.cloudMode) {
      cloudOrigin.value = typeof window !== 'undefined' ? window.location.origin : 'https://app.learnbox.cc'
      await renderQr()
    } else {
      selectedIp.value = window.location.hostname
      await renderQr()
    }
  }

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
  analyzeRunSeq += 1
  analyzing.value = false
  stopAnalyzeClock()
  step.value = 1
  errMsg.value = ''
  infoMsg.value = ''
  pageErrors.value = []
  pageWarnings.value = []
  retryingPage.value = null
  uploadData.value = null
  items.value = []
  createdIds.value = []
  clearPendingFiles()
  if (props.open) initLanAndPoll()
}

function startAnalyzeClock() {
  stopAnalyzeClock()
  analyzeElapsedSec.value = 0
  analyzeTickTimer = setInterval(() => {
    analyzeElapsedSec.value += 1
  }, 1000)
}

function stopAnalyzeClock() {
  if (analyzeTickTimer) {
    clearInterval(analyzeTickTimer)
    analyzeTickTimer = null
  }
}

async function runAnalyze(onlyPage = null, forceSingle = null, deepThink = false) {
  if (!uploadData.value) return
  const uploadId = uploadData.value.upload_id
  const useSingle = forceSingle !== null ? !!forceSingle : lastAnalyzeSingle.value
  const mySeq = ++analyzeRunSeq
  analyzingDeep.value = !!deepThink
  if (onlyPage != null) {
    retryingPage.value = onlyPage
    startAnalyzeClock()
  } else {
    analyzing.value = true
    analyzeProgress.value = { done: 0, total: onlyPage != null ? 1 : (uploadData.value?.files?.length || 1) }
    startAnalyzeClock()
    pageErrors.value = []
    pageWarnings.value = []
  }
  errMsg.value = ''
  infoMsg.value = ''
  try {
    // 1. 异步启动任务（50ms 返回，彻底免疫手机 5G/Wi-Fi 切换与 Cloudflare 长连接丢包）
    let startRes = null
    for (let attempt = 0; attempt < 2; attempt++) {
      try {
        startRes = await api.startAnalyzeUpload(uploadId, onlyPage, useSingle, !!deepThink)
        break
      } catch (startErr) {
        if (attempt === 1) throw startErr
        await new Promise((r) => setTimeout(r, 1000))
      }
    }
    if (mySeq !== analyzeRunSeq) return
    if (startRes?.total_pages) {
      analyzeProgress.value = { done: startRes.done_pages || 0, total: startRes.total_pages }
    }

    // 2. 每 1.5s 短轮询结果（单次请求上限 12s，容忍移动网络瞬时切换）
    let res = null
    let transientFails = 0
    const deadline = Date.now() + 180_000
    while (Date.now() < deadline) {
      if (mySeq !== analyzeRunSeq || !props.open) return
      await new Promise((r) => setTimeout(r, 1500))
      if (mySeq !== analyzeRunSeq || !props.open) return
      try {
        const st = await api.getUploadStatus(uploadId)
        transientFails = 0
        if (st.status === 'analyzing') {
          if (st.total_pages) {
            analyzeProgress.value = { done: st.done_pages || 0, total: st.total_pages }
          }
          continue
        }
        if (st.status === 'analyzed') {
          res = st
          break
        }
        if (st.status === 'error') {
          throw new Error(st.error || 'AI 识别失败，请重试')
        }
      } catch (pollErr) {
        if (pollErr?.message && !/网络|超时|Failed to fetch|Load failed|NetworkError|HTTP 50[234]/i.test(pollErr.message)) {
          throw pollErr
        }
        transientFails += 1
        if (transientFails >= 12) {
          throw new Error('手机网络持续波动，未能拉回识别结果，请点上方「重新识别」重试（已识别结果不会重复扣次）。')
        }
      }
    }
    if (mySeq !== analyzeRunSeq) return
    if (!res) {
      throw new Error('识别等待超过 3 分钟仍未完成，请点上方「重新识别」重试。')
    }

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
      answer_warning: it.answer_warning || '',
      choice_mismatch: !!it.choice_mismatch,
      deep_thought: !!it.deep_thought,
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
    if (mySeq === analyzeRunSeq) {
      errMsg.value = err.message
    }
  } finally {
    if (mySeq === analyzeRunSeq) {
      analyzing.value = false
      analyzingDeep.value = false
      retryingPage.value = null
      stopAnalyzeClock()
    }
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
  analyzeRunSeq += 1
  analyzing.value = false
  stopAnalyzeClock()
  stopPoll()
  step.value = 1
  errMsg.value = ''
  infoMsg.value = ''
  pageErrors.value = []
  pageWarnings.value = []
  retryingPage.value = null
  uploadData.value = null
  items.value = []
  createdIds.value = []
  clearPendingFiles()
  emit('close')
}

watch(() => props.open, (isOpen) => {
  if (isOpen) {
    // 手机/平板端打开默认进入「拍单题 · 当场框选即识」，电脑端默认「拍整页」，均可一键切换
    const preferSingle = typeof window !== 'undefined' && (window.innerWidth <= 1024 || new URLSearchParams(window.location.search).get('snap') === '1')
    captureMode.value = preferSingle ? 'single' : 'full'
    refreshPromoQuota()
    if (step.value === 1) initLanAndPoll()
  } else {
    stopPoll()
    singleCropper.value = { open: false, file: null }
  }
})
watch([selectedIp, qrMode, cloudOrigin, cloudQrToken], renderQr)
onUnmounted(() => {
  analyzeRunSeq += 1
  stopPoll()
  stopAnalyzeClock()
  clearPendingFiles()
})
</script>

<template>
  <!-- 手机端全屏贴合零灰边零偏移，平板/电脑端居中弹窗 -->
  <div
    v-if="open"
    class="no-print fixed inset-0 z-50 flex items-center justify-center p-0 sm:p-4 bg-black/55 backdrop-blur-xs overflow-hidden"
    @click.self="closeSelf"
  >
    <div class="bg-white border-0 sm:border sm:border-[#dfe6e1] rounded-none sm:rounded-2xl shadow-2xl w-full max-w-full sm:max-w-4xl h-[100dvh] sm:h-auto sm:max-h-[90vh] flex flex-col overflow-hidden">
      <div class="px-4 sm:px-5 py-3.5 border-b border-[#e6ece8] flex items-center justify-between gap-2 shrink-0">
        <div class="min-w-0 flex-1">
          <div class="font-bold text-sm truncate">📷 手机扫码直拍 / 电脑选图录错题</div>
          <div class="text-[11px] sm:text-xs text-[#607268] leading-snug mt-0.5">
            {{ isMobileAccess
              ? '支持连续拍多页试卷 + 预览旋正 → 一键传到电脑自动 AI 识别'
              : (isCloud
                ? '微信 / 相机扫右侧二维码连拍直传（4G/5G/任意 Wi-Fi 均可，免重输激活码）→ 电脑 3 秒自动感应并 AI 识别'
                : '手机同 Wi-Fi 扫右侧二维码连拍直传 → 电脑 3 秒自动感应并 AI 识别') }}
          </div>
        </div>
        <button @click="closeSelf" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer shrink-0 flex items-center justify-center">×</button>
      </div>

      <div class="p-4 sm:p-5 overflow-y-auto overflow-x-hidden flex-1 space-y-4 min-w-0">
        <!-- 步骤条 + 当前识卷通道/免配置剩余页数提示 -->
        <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div class="flex flex-wrap items-center gap-1.5 sm:gap-2">
            <span v-for="(s, idx) in ['1. 连拍/选图与旋正', '2. AI 识别与确认', '3. 同步错题本']" :key="s"
              class="px-2.5 sm:px-3 py-1 rounded-full"
              :class="(step === 4 ? 1 : step) >= idx + 1 ? 'bg-[#1f6f54] text-white font-semibold' : 'bg-[#f4f6f4] text-[#607268]'"
            >{{ s }}</span>
          </div>
          <div v-if="aiMode === 'official_promo' && promoQuota?.ok" class="flex flex-wrap items-center gap-2 text-[11px]">
            <span
              v-if="promoQuota.unlimited"
              class="px-2.5 py-1 rounded-full border font-semibold bg-[#eef6f2] border-[#bfe0d0] text-[#14533c]"
            >
              🌟 种子内测专属 · 免配置识卷不限页数（已识 {{ promoQuota.device_used || 0 }} 页）
            </span>
            <span
              v-else
              class="px-2.5 py-1 rounded-full border font-semibold"
              :class="promoQuota.can_use ? 'bg-[#eef6f2] border-[#bfe0d0] text-[#14533c]' : 'bg-amber-50 border-amber-300 text-amber-900'"
            >
              ✨ 免配置通道 · 余 {{ promoQuota.device_remaining }}/{{ promoQuota.device_limit }} 页（今日余 {{ promoQuota.daily_remaining ?? 20 }}/{{ promoQuota.daily_limit ?? 20 }}）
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

        <div v-if="infoMsg" class="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs leading-relaxed">
          ✅ {{ infoMsg }}
        </div>

        <div v-if="errMsg" class="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs flex flex-wrap items-center justify-between gap-2 leading-relaxed">
          <span class="min-w-0 break-words">⚠️ {{ errMsg }}</span>
          <div class="flex gap-2 shrink-0">
            <button v-if="errMsg.includes('激活') || errMsg.includes('免费')" @click="closeSelf(); emit('open-license')" class="px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">
              🔑 立即解锁完整版 →
            </button>
            <button v-if="!aiConfigured || /API|密钥|余额|模型|连接|额度|领完|用完/.test(errMsg)" @click="closeSelf(); emit('go-settings')" class="px-2.5 py-1 rounded-lg border border-[#1f6f54] text-[#1f6f54] bg-white font-semibold cursor-pointer">
              填写 / 检查 API 设置 →
            </button>
          </div>
        </div>

        <!-- 逐页告警 -->
        <div v-if="pageWarnings.length" class="space-y-1.5">
          <div v-for="pw in pageWarnings" :key="'pw-' + pw.page" class="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs leading-relaxed">
            💡 <b>第 {{ pw.page }} 页提示：</b>{{ pw.message }}
          </div>
        </div>

        <!-- 逐页失败容错卡 -->
        <div v-if="pageErrors.length" class="space-y-2">
          <div v-for="pe in pageErrors" :key="'pe-' + pe.page" class="p-3 rounded-xl bg-red-50 border border-red-200 text-red-900 text-xs flex flex-wrap items-center justify-between gap-2 leading-relaxed">
            <div class="min-w-0 break-words">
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

        <!-- Step 1: 拍单题（当场白框切题即识） / 拍整页（多页连拍队列）双模式 -->
        <div v-if="step === 1" class="space-y-4 min-w-0">
          <!-- 双模式切换胶囊（两列等宽对称上下结构，窄屏手机零丑陋折行） -->
          <div class="space-y-1.5">
            <div class="grid grid-cols-2 w-full sm:w-auto sm:inline-grid p-1 rounded-xl border border-[#dfe6e1] bg-[#f4f7f6] gap-1 text-xs">
              <button
                type="button"
                @click="captureMode = 'single'; errMsg = ''"
                class="px-3 sm:px-4 py-2 rounded-lg transition cursor-pointer flex flex-col items-center justify-center text-center leading-tight"
                :class="captureMode === 'single' ? 'bg-white text-[#1f6f54] shadow-xs ring-1 ring-[#1f6f54]/20' : 'text-[#55675e] hover:text-[#17261f]'"
              >
                <span class="font-bold whitespace-nowrap">🎯 拍单题</span>
                <span class="text-[10.5px] opacity-80 mt-0.5 whitespace-nowrap">当场拉框秒识</span>
              </button>
              <button
                type="button"
                @click="captureMode = 'full'; errMsg = ''"
                class="px-3 sm:px-4 py-2 rounded-lg transition cursor-pointer flex flex-col items-center justify-center text-center leading-tight"
                :class="captureMode === 'full' ? 'bg-white text-[#1f6f54] shadow-xs ring-1 ring-[#1f6f54]/20' : 'text-[#55675e] hover:text-[#17261f]'"
              >
                <span class="font-bold whitespace-nowrap">📄 拍整页</span>
                <span class="text-[10.5px] opacity-80 mt-0.5 whitespace-nowrap">连拍多页扫全卷</span>
              </button>
            </div>
            <div class="text-[11px] text-[#607268] leading-snug">
              {{ captureMode === 'single' ? '日常只错 1~2 题推荐：拍完手指拉白框，当场秒出解析与答案' : '整张卷子错题多推荐：连拍最多 6 页，系统自动旋正并批量识别' }}
            </div>
          </div>

          <div class="grid sm:grid-cols-2 gap-3 text-xs min-w-0">
            <label class="block min-w-0">
              <span class="font-semibold">试卷名称（可留空，AI 自动读卷头）</span>
              <input
                v-model="examTitle"
                :placeholder="subject === '语文' ? '如：八上语文期末练习（1）' : (subject === '英语' ? '如：八上英语期末练习（1）' : (subject === '化学' ? '如：八上化学小练习（1）' : (subject === '物理' ? '如：八上物理小练习（1）' : '如：八上数学小练习（13）')))"
                class="w-full min-w-0 max-w-full box-border mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]"
              />
            </label>
            <label class="block min-w-0">
              <span class="font-semibold">考试日期</span>
              <input
                v-model="examDate"
                type="date"
                class="w-full min-w-0 max-w-full box-border mt-1 px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]"
              />
            </label>
          </div>

          <div class="grid gap-4 min-w-0" :class="isMobileAccess ? 'grid-cols-1' : 'md:grid-cols-2'">
            <!-- 左卡：拍单题入口 或 整页连拍队列 -->
            <div class="space-y-3 flex flex-col min-w-0">
              <!-- 模式 A：🎯 拍单题（拍完立刻全屏手拉白框裁切 -> 秒出解析） -->
              <template v-if="captureMode === 'single'">
                <label class="flex-1 p-5 sm:p-6 rounded-2xl border-2 border-dashed border-[#1f6f54]/55 bg-[#f4faf7] hover:border-[#1f6f54] text-center cursor-pointer flex flex-col items-center justify-center gap-2 transition">
                  <span class="text-4xl">🎯</span>
                  <b class="text-sm text-[#1f6f54]">
                    {{ isMobileAccess ? '拍一道错题 · 拍完当场拉白框识别' : '选一张试卷照 · 手动拉白框切出单题识别' }}
                  </b>
                  <span class="text-xs text-[#607268] leading-relaxed">
                    拍完立即全屏拖动四角白框套住那一道错题 → 点绿勾直接出答案与解析，零裁偏、速度快 3 倍！
                  </span>
                  <input
                    type="file"
                    accept="image/*"
                    :capture="isMobileAccess ? 'environment' : undefined"
                    class="hidden"
                    @change="onCameraOrFileChange"
                  />
                  <span class="mt-2 px-5 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-xs">
                    {{ uploading ? '上传并极速识别中…' : (isMobileAccess ? '📷 打开相机拍单题' : '🖼️ 选择试卷照片框单题') }}
                  </span>
                </label>

                <label v-if="isMobileAccess" class="p-3.5 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] text-center text-xs font-semibold text-[#17261f] cursor-pointer hover:border-[#1f6f54] active:bg-[#eef6f2]">
                  🖼️ 从手机相册选一张图来框选单题
                  <input type="file" accept="image/*" class="hidden" @change="onCameraOrFileChange" />
                </label>
              </template>

              <!-- 模式 B：📄 拍整页（空队列大号主入口） -->
              <template v-else-if="!pendingFiles.length">
                <label class="flex-1 p-5 sm:p-6 rounded-2xl border-2 border-dashed border-[#1f6f54]/45 bg-[#f4faf7] hover:border-[#1f6f54] text-center cursor-pointer flex flex-col items-center justify-center gap-2 transition">
                  <span class="text-4xl">📸</span>
                  <b class="text-sm text-[#1f6f54]">
                    {{ isMobileAccess ? '点击拍第 1 页（支持连拍多页）' : '从电脑选择整页试卷照片（最多 6 页）' }}
                  </b>
                  <span class="text-xs text-[#607268] leading-relaxed">
                    {{ isMobileAccess ? `拍完第 1 页会自动加入下方队列，点「继续拍下一页」可连拍最多 ${MAX_UPLOAD_PAGES} 页再一起上传` : `单次最多 ${MAX_UPLOAD_PAGES} 页、单张 ≤ ${MAX_SINGLE_IMAGE_MB} MB，选完可预览旋正再识别` }}
                  </span>
                  <input
                    type="file"
                    accept="image/*"
                    :capture="isMobileAccess ? 'environment' : undefined"
                    :multiple="!isMobileAccess"
                    class="hidden"
                    @change="onCameraOrFileChange"
                  />
                  <span class="mt-2 px-5 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-xs">
                    {{ isMobileAccess ? '📷 打开相机拍第 1 页' : '选择试卷照片' }}
                  </span>
                </label>

                <label v-if="isMobileAccess" class="p-3.5 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] text-center text-xs font-semibold text-[#17261f] cursor-pointer hover:border-[#1f6f54] active:bg-[#eef6f2]">
                  🖼️ 从手机相册一次多选已拍好的照片（最多 {{ MAX_UPLOAD_PAGES }} 张）
                  <input type="file" accept="image/*" multiple class="hidden" @change="onCameraOrFileChange" />
                </label>
              </template>

              <!-- 已有待传队列：缩略图预览 + 旋正 + 继续连拍 + 一键全部上传 -->
              <template v-else>
                <div class="rounded-2xl border border-[#cfe0d7] bg-[#f8fbf9] p-3 sm:p-3.5 space-y-3 min-w-0">
                  <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
                    <span class="font-bold text-[#14533c]">
                      📚 待上传试卷（已选 {{ pendingFiles.length }}/{{ MAX_UPLOAD_PAGES }} 页）
                    </span>
                    <div class="flex flex-wrap items-center gap-1.5 text-[11px]">
                      <button
                        type="button"
                        @click="rotateAllPending(90)"
                        class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[#17261f] font-semibold cursor-pointer"
                        title="全部顺时针旋转 90°"
                      >
                        ↻ 全部转正90°
                      </button>
                      <button
                        type="button"
                        @click="clearPendingFiles"
                        class="px-2 py-1 rounded-lg text-[#607268] hover:text-red-600 cursor-pointer"
                      >
                        清空
                      </button>
                    </div>
                  </div>

                  <!-- 自动旋正说明条（无需手动旋转，上传时系统全自动识别文字方向旋正） -->
                  <div
                    class="px-2.5 py-2 rounded-xl text-[11.5px] leading-relaxed border"
                    :class="hasLandscapePending ? 'bg-[#eef6f2] border-[#bfe0d0] text-[#14533c]' : 'bg-white border-[#e6ece8] text-[#607268]'"
                  >
                    <template v-if="hasLandscapePending">
                      ✨ 检测到横版照片，<b>无需手动旋转</b>——直接点下方上传，系统会自动识别文字正反并帮你旋正成竖版！
                    </template>
                    <template v-else>
                      ✨ 拍歪/横倒也<b>无需手动旋转</b>，上传时系统会自动识别文字方向并旋正成竖版（下方左/右转仅作微调备用）。
                    </template>
                  </div>

                  <!-- 缩略图网格 -->
                  <div class="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                    <div
                      v-for="(pf, idx) in pendingFiles"
                      :key="pf.id"
                      class="rounded-xl border border-[#dfe6e1] bg-white overflow-hidden flex flex-col"
                    >
                      <div class="relative bg-[#eef2ef] aspect-[3/4] flex items-center justify-center overflow-hidden p-1">
                        <img :src="pf.thumbUrl" class="max-w-full max-h-full object-contain rounded" :alt="`第 ${idx + 1} 页`" />
                        <span class="absolute top-1 left-1 px-1.5 py-0.5 rounded bg-black/65 text-white text-[10px] font-bold">
                          第 {{ idx + 1 }} 页
                        </span>
                        <span
                          v-if="isPfLandscape(pf) && !pf.manualRotated"
                          class="absolute bottom-1 left-1 right-1 text-center px-1 py-0.5 rounded bg-[#1f6f54]/90 text-white text-[10px] font-semibold"
                        >
                          ✨ 上传时自动旋正
                        </span>
                      </div>
                      <div class="grid grid-cols-3 border-t border-[#e6ece8] text-[11px] divide-x divide-[#e6ece8]">
                        <button
                          type="button"
                          @click="rotatePending(idx, -90)"
                          class="py-1.5 hover:bg-[#eef6f2] active:bg-[#dceee6] cursor-pointer font-semibold text-[#17261f]"
                          title="逆时针旋转 90°"
                        >
                          ↺ 左转
                        </button>
                        <button
                          type="button"
                          @click="rotatePending(idx, 90)"
                          class="py-1.5 hover:bg-[#eef6f2] active:bg-[#dceee6] cursor-pointer font-semibold text-[#1f6f54]"
                          title="顺时针旋转 90°"
                        >
                          ↻ 右转
                        </button>
                        <button
                          type="button"
                          @click="removePending(idx)"
                          class="py-1.5 hover:bg-red-50 text-red-600 cursor-pointer"
                          title="移除本页"
                        >
                          删除
                        </button>
                      </div>
                    </div>
                  </div>

                  <!-- 继续连拍 / 追加照片按钮 -->
                  <div v-if="pendingFiles.length < MAX_UPLOAD_PAGES" class="grid grid-cols-2 gap-2 pt-1">
                    <label class="py-2.5 px-3 rounded-xl border-2 border-dashed border-[#1f6f54]/60 bg-white hover:bg-[#f4faf7] text-center text-xs font-bold text-[#1f6f54] cursor-pointer flex items-center justify-center gap-1">
                      <span>📸</span>
                      <span>{{ isMobileAccess ? `继续拍第 ${pendingFiles.length + 1} 页` : '+ 继续添加页' }}</span>
                      <input
                        type="file"
                        accept="image/*"
                        :capture="isMobileAccess ? 'environment' : undefined"
                        :multiple="!isMobileAccess"
                        class="hidden"
                        @change="onCameraOrFileChange"
                      />
                    </label>
                    <label class="py-2.5 px-3 rounded-xl border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-center text-xs font-semibold text-[#17261f] cursor-pointer flex items-center justify-center gap-1">
                      <span>🖼️</span>
                      <span>相册多选追加</span>
                      <input type="file" accept="image/*" multiple class="hidden" @change="onCameraOrFileChange" />
                    </label>
                  </div>

                  <!-- 统一上传主按钮 -->
                  <button
                    type="button"
                    @click="submitPendingFiles"
                    :disabled="uploading"
                    class="w-full py-3 rounded-xl bg-[#1f6f54] hover:opacity-95 text-white text-sm font-bold shadow-sm cursor-pointer disabled:opacity-50 transition"
                  >
                    {{
                      uploading
                        ? `正在旋正并上传全部 ${pendingFiles.length} 页…`
                        : (isMobileAccess ? `🚀 全部拍好 · 上传这 ${pendingFiles.length} 页到电脑` : `🚀 开始上传并 AI 识别（共 ${pendingFiles.length} 页）`)
                    }}
                  </button>
                </div>
              </template>
            </div>

            <!-- 右卡：局域网二维码（仅电脑/大屏端显示，手机扫码进来不显示冗余二维码） -->
            <div v-if="!isMobileAccess" class="p-5 rounded-2xl border border-[#dfe6e1] bg-[#f9faf9] flex flex-col items-center text-center gap-3 min-w-0">
              <div class="flex gap-1.5 text-[11px] bg-white p-1 rounded-xl border border-[#e6ece8]">
                <button
                  @click="qrMode = 'snap'"
                  class="px-2.5 py-1 rounded-lg cursor-pointer transition"
                  :class="qrMode === 'snap' ? 'bg-[#1f6f54] text-white font-semibold' : 'text-[#607268]'"
                >
                  📱 手机扫码连拍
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

              <div class="w-full space-y-1.5 text-xs min-w-0">
                <div class="font-semibold text-[#17261f]">
                  <template v-if="isCloud">
                    {{ qrMode === 'snap' ? '微信 / 相机扫码连拍直传（10 分钟免重输激活码，不限 Wi-Fi）' : 'iPad 扫码免输激活码进入同家庭大屏工作台' }}
                  </template>
                  <template v-else>
                    {{ qrMode === 'snap' ? '手机连家里同一 Wi-Fi，扫码可连续拍多页一键传过来' : 'iPad 连同一 Wi-Fi 扫码，免装软件同步看精讲与动图' }}
                  </template>
                </div>
                <div class="flex items-center justify-center gap-1.5 min-w-0">
                  <code class="px-2 py-1 rounded bg-white border border-[#e6ece8] text-[11px] text-[#1f6f54] truncate max-w-[230px]">{{ qrDisplayUrl }}</code>
                  <button @click="copyQrUrl" class="px-2 py-1 rounded border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[11px] cursor-pointer shrink-0">
                    {{ copyTip || '复制' }}
                  </button>
                </div>

                <!-- 多网卡切换（仅局域网桌面版显示，云端模式隐藏） -->
                <div v-if="!isCloud && lanIps.length > 1" class="flex items-center justify-center gap-1.5 pt-1 text-[11px] text-[#607268]">
                  <span>扫不开？切换网卡 IP：</span>
                  <select v-model="selectedIp" class="px-2 py-0.5 rounded border border-[#dfe6e1] bg-white text-[11px]">
                    <option v-for="ip in lanIps" :key="ip" :value="ip">{{ ip }}</option>
                  </select>
                </div>

                <div v-if="qrMode === 'snap'" class="text-[11px] text-emerald-700 pt-1 flex items-center justify-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                  <span>正在静默等待手机传图… 拍完上传后这里会自动跳转</span>
                </div>

                <details v-if="!isCloud" class="pt-1 text-left">
                  <summary class="text-[11px] text-[#607268] hover:text-[#1f6f54] cursor-pointer text-center select-none">
                    🛡️ 扫不开 / 提示「服务器已停止响应」？点此看 10 秒解决
                  </summary>
                  <div class="mt-1.5 p-2.5 rounded-xl bg-amber-50/80 border border-amber-200 text-amber-950 text-[11px] leading-relaxed space-y-1">
                    <div>1. 电脑打开「设置 → 网络和 Internet → WLAN → 点当前 Wi-Fi」，把「公用网络」改为<b>「专用网络」</b>，手机/平板刷新即可；</div>
                    <div>2. 确认与电脑连同一家庭 Wi-Fi（非访客网、未开全局 VPN）。</div>
                  </div>
                </details>
              </div>
            </div>
          </div>
        </div>

        <!-- Step 4: 手机扫码端上传完成专属反馈页 -->
        <div v-else-if="step === 4" class="py-8 px-2 text-center space-y-4">
          <div class="text-5xl">✅</div>
          <div class="text-base font-bold text-[#14533c]">
            已成功上传 {{ uploadData?.files?.length || 0 }} 页试卷到电脑！
          </div>
          <div v-if="uploadData?.auto_rotated_count > 0" class="inline-block px-3 py-1 rounded-full bg-[#eef6f2] border border-[#bfe0d0] text-[#14533c] text-xs font-semibold">
            ✨ 已自动识别文字方向，帮你旋正了 {{ uploadData.auto_rotated_count }} 页竖版试卷
          </div>
          <p class="text-xs text-[#607268] leading-relaxed max-w-sm mx-auto">
            电脑端会在 <b>3 秒内自动接收并开始 AI 识别与框选</b>，你可以直接回到电脑大屏核对入库；也可以点下方继续拍下一套试卷。
          </p>
          <div class="flex flex-col sm:flex-row justify-center gap-2.5 pt-2 max-w-xs mx-auto">
            <button
              type="button"
              @click="reset"
              class="w-full py-3 px-4 rounded-xl bg-[#1f6f54] text-white text-xs font-bold shadow-xs cursor-pointer"
            >
              📸 继续拍下一套试卷
            </button>
            <button
              type="button"
              @click="continueAnalyzeOnPhone"
              class="w-full py-2.5 px-4 rounded-xl border border-[#dfe6e1] bg-white text-[#17261f] text-xs font-semibold cursor-pointer"
            >
              📱 在手机上直接看 AI 识别结果 →
            </button>
          </div>
        </div>

        <!-- Step 2: 识别结果与人工确认 -->
        <div v-else-if="step === 2" class="space-y-4 min-w-0">
          <!-- 横版原图一键拯救横幅 -->
          <div
            v-if="hasLandscapeUploaded"
            class="p-3 rounded-xl bg-amber-50 border border-amber-300 text-amber-900 text-xs flex flex-wrap items-center justify-between gap-2 leading-relaxed"
          >
            <div class="min-w-0">
              <b>⚠️ 检测到横版躺倒的试卷页</b>（手机俯拍时重力感应常误判方向，会导致框选错乱）。请先一键旋正，再点「重新识别全部页」：
            </div>
            <div class="flex flex-wrap gap-1.5 shrink-0">
              <button
                type="button"
                @click="rotateUploadedPage(0, 90)"
                :disabled="!!rotatingKey || analyzing"
                class="px-2.5 py-1.5 rounded-lg bg-amber-600 text-white font-bold hover:bg-amber-700 disabled:opacity-50 cursor-pointer whitespace-nowrap"
              >
                {{ rotatingKey === 'all' ? '旋正中…' : '↻ 全部顺时针转 90°' }}
              </button>
              <button
                type="button"
                @click="rotateUploadedPage(0, -90)"
                :disabled="!!rotatingKey || analyzing"
                class="px-2.5 py-1.5 rounded-lg border border-amber-400 bg-white text-amber-900 font-semibold hover:bg-amber-100 disabled:opacity-50 cursor-pointer whitespace-nowrap"
              >
                ↺ 全部逆时针转 90°
              </button>
            </div>
          </div>

          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="whitespace-nowrap">{{ lastAnalyzeSingle ? '已切出 1 道单题' : `已收到 ${uploadData?.files?.length || 0} 页试卷` }}</span>
            <button @click="runAnalyze(null, null, false)" :disabled="analyzing || retryingPage !== null || !!rotatingKey" class="px-3 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer disabled:opacity-50 whitespace-nowrap">
              {{ analyzing && !analyzingDeep
                ? (lastAnalyzeSingle ? `🎯 单题 AI 精读中… ${analyzeElapsedSec}s` : `⏳ 视觉模型识别中… ${analyzeElapsedSec}s`)
                : (lastAnalyzeSingle ? '✨ 重新识别本题' : '✨ 重新识别全部页') }}
            </button>
            <button
              @click="runAnalyze(null, null, true)"
              :disabled="analyzing || retryingPage !== null || !!rotatingKey"
              class="px-3 py-1.5 rounded-lg border border-indigo-300 bg-indigo-50 text-indigo-800 hover:bg-indigo-100 font-semibold cursor-pointer disabled:opacity-50 whitespace-nowrap"
              title="压轴几何/多解难题开启深度思考模型严谨验算（约 15–35 秒）"
            >
              {{ (analyzing || retryingPage !== null) && analyzingDeep ? `🧠 深度推理验算中… ${analyzeElapsedSec}s` : '🧠 深度思考重算' }}
            </button>
            <button @click="addManualItem" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer whitespace-nowrap">
              + 手动补录一题
            </button>
          </div>

          <div class="grid md:grid-cols-[290px_1fr] gap-4 items-start min-w-0">
            <div class="space-y-3 md:sticky md:top-0 min-w-0">
              <div v-for="f in uploadData?.files" :key="f.page" class="rounded-xl border border-[#dfe6e1] overflow-hidden bg-[#f9faf9]">
                <div class="relative select-none overflow-hidden">
                  <img :src="f.url" class="w-full h-auto block" alt="上传试卷" />
                  <!-- 实时叠画每道题的裁剪定位框（标签严格裁在容器内，绝不溢出屏幕） -->
                  <button
                    v-for="entry in itemsOnPage(f.page)"
                    :key="'ov-' + entry.idx"
                    type="button"
                    @click="openCropEditor(entry.idx)"
                    @mouseenter="activeIdx = entry.idx"
                    class="absolute text-left transition cursor-pointer group overflow-hidden"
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
                      class="inline-block max-w-full truncate px-1 py-0.5 text-[9.5px] font-bold leading-none text-white rounded-br"
                      :class="entry.it.crop_warning ? 'bg-red-600' : activeIdx === entry.idx ? 'bg-[#1f6f54]' : 'bg-blue-600/90'"
                    >
                      #{{ entry.idx + 1 }} {{ entry.it.qno }}
                    </span>
                  </button>
                </div>
                <div class="px-2 py-1.5 border-t border-[#e6ece8] flex flex-wrap items-center justify-between gap-1 text-[11px] text-[#607268]">
                  <span class="flex items-center gap-1">
                    <span>第 {{ f.page }} 页 ({{ f.w }}×{{ f.h }})</span>
                    <span v-if="f.auto_rotated" class="px-1.5 py-0.5 rounded bg-[#eef6f2] text-[#14533c] text-[10px] font-semibold">✨ 已自动旋正</span>
                  </span>
                  <div class="flex items-center gap-1">
                    <button
                      type="button"
                      @click="rotateUploadedPage(f.page, -90)"
                      :disabled="!!rotatingKey || analyzing"
                      class="px-1.5 py-0.5 rounded border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[#17261f] font-semibold cursor-pointer disabled:opacity-40"
                      title="逆时针旋转 90°"
                    >
                      ↺ 左转
                    </button>
                    <button
                      type="button"
                      @click="rotateUploadedPage(f.page, 90)"
                      :disabled="!!rotatingKey || analyzing"
                      class="px-1.5 py-0.5 rounded border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[#1f6f54] font-semibold cursor-pointer disabled:opacity-40"
                      title="顺时针旋转 90°"
                    >
                      ↻ 右转
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <div class="space-y-3 min-w-0">
              <div v-if="analyzing" class="p-6 sm:p-8 rounded-xl border border-[#e6ece8] bg-[#fafcf9] text-center text-xs text-[#607268] space-y-2">
                <div class="font-semibold text-[#17261f]">
                  {{ analyzingDeep
                    ? `🧠 正在开启深度推理链严谨验算（攻克几何/多解/压轴题）· 已耗时 ${analyzeElapsedSec} 秒`
                    : (lastAnalyzeSingle
                      ? `🎯 正在极速精读您框选的单道错题（若选择题异常将自动切深度验算）· 已耗时 ${analyzeElapsedSec} 秒`
                      : `⏳ 正在逐页调用视觉模型（已完成 ${analyzeProgress.done}/${analyzeProgress.total} 页）· 已耗时 ${analyzeElapsedSec} 秒`) }}
                </div>
                <div v-if="analyzeElapsedSec >= 20 || analyzingDeep" class="text-[11px] text-amber-700">
                  模型正在逐角推导与核对 A/B/C/D 选项（约 15–45 秒，已采用短轮询防断连，请稍候勿关闭页面）…
                </div>
                <div v-else class="text-[11px] text-[#7a8b82]">
                  {{ lastAnalyzeSingle ? '单题极速通道通常 6–15 秒内返回…' : '每页约 10–30 秒，请稍候…' }}
                </div>
              </div>
              <div
                v-for="(it, idx) in items"
                :key="idx"
                @mouseenter="activeIdx = idx"
                class="p-3.5 rounded-xl border space-y-2.5 text-xs transition min-w-0"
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
                  <span v-if="it.deep_thought" class="px-2 py-0.5 rounded bg-indigo-50 border border-indigo-200 text-indigo-700 font-semibold">
                    🧠 已深度验算
                  </span>
                  <span v-if="it.confidence < 0.8" class="px-2 py-0.5 rounded bg-amber-100 text-amber-800 font-semibold">
                    置信度 {{ Math.round(it.confidence * 100) }}% · 请复核
                  </span>
                  <span v-if="!it.guard_passed" class="px-2 py-0.5 rounded bg-red-100 text-red-700 font-semibold">
                    ⚠️ 护栏命中：{{ it.guard_hits.join('、') }}
                  </span>
                  <div class="ml-auto flex flex-wrap items-center gap-1.5">
                    <button
                      type="button"
                      @click="runAnalyze(it.page || 1, null, true)"
                      :disabled="analyzing || retryingPage !== null"
                      class="px-2.5 py-1 rounded-lg border text-[11px] font-semibold cursor-pointer transition disabled:opacity-40"
                      :class="it.choice_mismatch ? 'bg-indigo-600 text-white border-indigo-600 hover:bg-indigo-700' : 'bg-indigo-50/70 border-indigo-200 text-indigo-700 hover:bg-indigo-100'"
                      title="对本题开启深度思考链重新验算"
                    >
                      {{ retryingPage === (it.page || 1) && analyzingDeep ? `🧠 重算中 ${analyzeElapsedSec}s` : '🧠 深度重算' }}
                    </button>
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

                <!-- 选择题选项未命中告警 -->
                <div v-if="it.answer_warning" class="px-3 py-2 rounded-lg bg-amber-50 border border-amber-300 text-amber-900 text-[11.5px] flex flex-wrap items-center justify-between gap-2">
                  <span>⚠️ {{ it.answer_warning }}</span>
                  <button type="button" @click="runAnalyze(it.page || 1, null, true)" :disabled="analyzing || retryingPage !== null" class="px-2 py-0.5 rounded bg-indigo-600 text-white font-semibold cursor-pointer disabled:opacity-40">
                    🧠 立即深度重算
                  </button>
                </div>

                <!-- 空白/异常裁图即时告警 -->
                <div v-if="it.crop_warning" class="px-3 py-2 rounded-lg bg-red-50 border border-red-200 text-red-800 text-[11.5px] flex flex-wrap items-center justify-between gap-2">
                  <span>⚠️ {{ it.crop_warning }}</span>
                  <button type="button" @click="openCropEditor(idx)" class="px-2 py-0.5 rounded bg-red-600 text-white font-semibold cursor-pointer">
                    立即拖框修正 →
                  </button>
                </div>

                <!-- 实时裁图缩略预览 -->
                <div v-if="it.page_url" class="rounded-lg bg-white border border-[#e6ece8] p-2 space-y-1">
                  <div class="flex items-center justify-between gap-2 text-[10.5px] text-[#607268]">
                    <span class="truncate min-w-0">📷 裁图预览（第 {{ it.page || 1 }} 页）</span>
                    <button type="button" @click="openCropEditor(idx)" class="text-[#1f6f54] font-semibold hover:underline cursor-pointer shrink-0 whitespace-nowrap">
                      框偏了？点此微调 ✂️
                    </button>
                  </div>
                  <div @click="openCropEditor(idx)" class="cursor-pointer flex justify-center">
                    <CropThumb :src="it.page_url" :box="it.box" :max-width="580" :max-height="150" />
                  </div>
                </div>

                <!-- 默认：统一印刷级公式预览态 -->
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

                <!-- 展开编辑态 -->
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

          <div class="flex items-center justify-end gap-2 pt-2 border-t border-[#e6ece8]">
            <button @click="reset" class="px-3.5 sm:px-4 py-2 rounded-xl border border-[#dfe6e1] text-xs cursor-pointer whitespace-nowrap shrink-0">重新上传</button>
            <button @click="confirmAll" :disabled="confirming || !items.length" class="flex-1 sm:flex-none px-4 sm:px-5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold disabled:opacity-40 cursor-pointer text-center">
              {{ confirming ? '裁图并匹配同考法中…' : '确认入库并配同考法 3 题 →' }}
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
              {{ lastAnalyzeSingle ? '🎯 继续拍下一道错题' : '继续拍下一张' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 手机/平板全屏「拍单题」白框裁切器 -->
    <MobileSingleCropper
      :open="singleCropper.open"
      :file="singleCropper.file"
      @cancel="singleCropper = { open: false, file: null }"
      @confirm="onSingleCropConfirm"
    />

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
