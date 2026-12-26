<script setup>
import { ref, reactive, computed, watch, nextTick, onMounted, onBeforeUnmount } from 'vue'
import {
  MODELS,
  LANDING_KP,
  DEMO_KPS,
  LOCKED_KPS,
  COMPARE_ROWS,
  FAQS,
  createInitialMistakes,
  svgQuanDeng,
  svgJiangJun,
  svgDeltaLine,
} from './content/learnboxDemo.js'
import { KP_QUICK_DICT } from './content/kpQuickData.js'
import InteractiveModelLab from './components/InteractiveModelLab.vue'

const view = ref('landing') // 'landing' | 'demo'
const modalType = ref('') // '' | 'download' | 'buy' | 'guide' | 'privacy' | 'lock'
const lockText = ref('')
const buyEmail = ref('')
const buyGrade = ref('8a')
const buyPlatform = ref('windows')
const buyIntent = ref('beta_8a') // 'beta_8a' | 'other_grade' | 'wait_mac'
const buyNote = ref('')
const buySubmitting = ref(false)
const buyError = ref('')
const buySubmitted = ref(false)
const buyAlreadyExists = ref(false)
const openFaq = ref(0)
const copiedDownloadUrl = ref(false)
const copiedApiUrl = ref('')
const guideProvider = ref('dashscope') // 'dashscope' | 'siliconflow' | 'local'
const DOWNLOAD_URL = 'https://auth.learnbox.cc/download/LearnBox-win64.zip'
const WAITLIST_API = 'https://auth.learnbox.cc/v1/waitlist'
const SITE_URL = 'https://k12.learnbox.cc'

function detectDevicePlatform() {
  if (typeof navigator === 'undefined') return 'windows'
  const ua = navigator.userAgent || ''
  if (/Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini|Mobile|HarmonyOS|OpenHarmony/i.test(ua)) {
    return 'mobile'
  }
  if (/Macintosh/i.test(ua) && navigator.maxTouchPoints > 1) {
    return 'mobile'
  }
  if (navigator.userAgentData && navigator.userAgentData.mobile) {
    return 'mobile'
  }
  if (/Macintosh|Mac OS X/i.test(ua)) {
    return 'macos'
  }
  return 'windows'
}

const devicePlatform = ref(detectDevicePlatform())
const isMobileDevice = computed(() => devicePlatform.value === 'mobile')
const isMacDevice = computed(() => devicePlatform.value === 'macos')
buyPlatform.value = devicePlatform.value

async function copyTextSafe(text) {
  if (navigator.clipboard && navigator.clipboard.writeText) {
    await navigator.clipboard.writeText(text)
    return
  }
  const ta = document.createElement('textarea')
  ta.value = text
  ta.style.position = 'fixed'
  ta.style.opacity = '0'
  document.body.appendChild(ta)
  ta.select()
  document.execCommand('copy')
  document.body.removeChild(ta)
}

async function copySiteLinkForPc() {
  try {
    await copyTextSafe(SITE_URL)
    copiedDownloadUrl.value = true
    setTimeout(() => {
      copiedDownloadUrl.value = false
    }, 2600)
  } catch {
    window.prompt('请长按复制下方网址，在 Windows 电脑浏览器打开下载：', SITE_URL)
  }
}

async function copyApiBaseUrl(url) {
  try {
    await copyTextSafe(url)
    copiedApiUrl.value = url
    setTimeout(() => {
      if (copiedApiUrl.value === url) copiedApiUrl.value = ''
    }, 2000)
  } catch {
    window.prompt('请复制下方 API 地址：', url)
  }
}

function openWaitlistModal(presetPlatform = '') {
  buySubmitted.value = false
  buyError.value = ''
  buyAlreadyExists.value = false
  if (presetPlatform) buyPlatform.value = presetPlatform
  else buyPlatform.value = devicePlatform.value
  buyIntent.value = buyPlatform.value === 'macos' ? 'wait_mac' : 'beta_8a'
  modalType.value = 'buy'
}

function selectBuyIntent(intent) {
  buyIntent.value = intent
  if (intent === 'wait_mac') {
    buyPlatform.value = 'macos'
  } else if (intent === 'beta_8a') {
    buyGrade.value = '8a'
    if (buyPlatform.value === 'macos') buyPlatform.value = 'windows'
  } else if (intent === 'other_grade' && buyGrade.value === '8a') {
    buyGrade.value = '8b'
  }
}

/* 五步剥洋葱 · 知识点精讲直达弹层 */
const activeKpQuick = ref(null)
const kpScrollBody = ref(null)

/* 首页 02 剥洋葱、可拖动实验室与 04 错题区状态 */
const landingModelIdx = ref(0)
const landingStep = ref(0)
const landingMarks = reactive({})
const landingDragCode = ref('M14') // 'M14' (将军饮马) | 'M15_rotate' (旋转90°) | 'M15_fold' (矩形翻折)
const demoDragCode = ref('M14')
const mistakePhase = ref(2) // 默认展示 M001 真实实拍错题卡

/* 在线体验工作台状态 */
const demoTab = ref('overview') // 'overview' | 'handbook' | 'onion' | 'mistakes' | 'print'
const demoKpIdx = ref(0)
const masteredKp = reactive({})
const demoModelIdx = ref(0)
const demoStep = ref(0)
const demoMarks = reactive({})
const activeMistakeIdx = ref(1) // 工作台错题本默认展示 M009，与首页 M001 错开

const mistakes = ref(createInitialMistakes())

/* 全屏大图 Lightbox */
const lightbox = reactive({ open: false, src: '', caption: '' })

function isCleared(ms) {
  return ms.checks.every((c) => c.res === 'ok')
}

const clearedCount = computed(() => mistakes.value.filter(isCleared).length)
const remainingMistakes = computed(() => mistakes.value.length - clearedCount.value)
const masteredCount = computed(() => Object.values(masteredKp).filter(Boolean).length)
const printMistakeList = computed(() => {
  const unCleared = mistakes.value.filter((m) => !isCleared(m))
  return unCleared.length ? unCleared : mistakes.value
})

const curLandingModel = computed(() => MODELS[landingModelIdx.value])
const curLandingSvg = computed(() =>
  curLandingModel.value.id === 'hl'
    ? svgQuanDeng(landingStep.value)
    : curLandingModel.value.id === 'jjym'
      ? svgJiangJun(landingStep.value)
      : svgDeltaLine(landingStep.value),
)

const curDemoModel = computed(() => MODELS[demoModelIdx.value])
const curDemoSvg = computed(() =>
  curDemoModel.value.id === 'hl'
    ? svgQuanDeng(demoStep.value)
    : curDemoModel.value.id === 'jjym'
      ? svgJiangJun(demoStep.value)
      : svgDeltaLine(demoStep.value),
)

function openKpQuick(code) {
  const info = KP_QUICK_DICT[code]
  if (!info) return
  activeKpQuick.value = info
  nextTick(() => {
    if (kpScrollBody.value) kpScrollBody.value.scrollTop = 0
  })
}

function closeKpQuick() {
  activeKpQuick.value = null
}

function syncBodyScrollLock() {
  const anyOpen = !!(modalType.value || activeKpQuick.value || lightbox.open)
  if (anyOpen) {
    const sw = window.innerWidth - document.documentElement.clientWidth
    document.documentElement.style.overflow = 'hidden'
    document.body.style.overflow = 'hidden'
    if (sw > 0) document.body.style.paddingRight = sw + 'px'
  } else {
    document.documentElement.style.overflow = ''
    document.body.style.overflow = ''
    document.body.style.paddingRight = ''
  }
}

watch([modalType, activeKpQuick, () => lightbox.open], syncBodyScrollLock)

function onBackdropWheel(ev) {
  const sc = ev.target && ev.target.closest ? ev.target.closest('.modal-scroll-body') : null
  if (!sc || sc.scrollHeight <= sc.clientHeight) {
    ev.preventDefault()
    return
  }
  const atTop = sc.scrollTop <= 0 && ev.deltaY < 0
  const atBot = sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 1 && ev.deltaY > 0
  if (atTop || atBot) ev.preventDefault()
}

function onGlobalKeydown(ev) {
  if (ev.key === 'Escape') {
    activeKpQuick.value = null
    modalType.value = ''
    lightbox.open = false
  }
}

const curDemoKp = computed(() => DEMO_KPS[demoKpIdx.value])
const curDemoMistake = computed(() => mistakes.value[activeMistakeIdx.value])

function enterDemo(tab = 'overview', kpIdx) {
  modalType.value = ''
  view.value = 'demo'
  demoTab.value = tab
  if (typeof kpIdx === 'number') demoKpIdx.value = kpIdx
  window.scrollTo(0, 0)
  history.replaceState(null, '', '#demo' + (tab !== 'overview' ? '/' + tab : ''))
}

function exitDemo(anchor = '') {
  modalType.value = ''
  view.value = 'landing'
  history.replaceState(null, '', anchor ? '#' + anchor : '#')
  setTimeout(() => {
    if (anchor) {
      const el = document.getElementById(anchor)
      if (el) el.scrollIntoView({ behavior: 'smooth' })
    } else {
      window.scrollTo(0, 0)
    }
  }, 30)
}

function toggleMark(store, key, val) {
  store[key] = store[key] === val ? '' : val
}

function toggleMistakeCheck(checkItem, val) {
  checkItem.res = checkItem.res === val ? '' : val
}

function openZoom(ms) {
  lightbox.src = ms.photo
  lightbox.caption = ms.caption
  lightbox.open = true
}

function openLock(txt) {
  lockText.value = txt
  modalType.value = 'lock'
}

async function submitBuy() {
  const contact = buyEmail.value.trim()
  if (!contact || contact.length < 3) {
    buyError.value = '请填写有效的邮箱或微信号，方便正式发售或出新版时通知您'
    return
  }
  buySubmitting.value = true
  buyError.value = ''
  const intentMap = {
    beta_8a: '意图:申请八上首批内测码',
    other_grade: '意图:预约其他年级上线',
    wait_mac: '意图:预约Mac版上线',
  }
  const mergedNote = [intentMap[buyIntent.value] || '', buyNote.value.trim()].filter(Boolean).join(' | ')
  try {
    const resp = await fetch(WAITLIST_API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        contact,
        grade: buyGrade.value,
        platform: buyPlatform.value,
        note: mergedNote,
        source: isMacDevice.value ? 'k12-mac-waitlist' : isMobileDevice.value ? 'k12-mobile' : 'k12-desktop',
      }),
    })
    const data = await resp.json().catch(() => ({}))
    if (!resp.ok || !data.ok) {
      throw new Error(data.error || `提交失败（HTTP ${resp.status}），请稍后重试`)
    }
    buyAlreadyExists.value = !!data.already_registered
    buySubmitted.value = true
  } catch (err) {
    buyError.value = err?.message || '网络连接波动，请稍后重试'
  } finally {
    buySubmitting.value = false
  }
}

function printPage() {
  window.print()
}

function syncFromHash() {
  const h = window.location.hash || ''
  if (h.startsWith('#demo')) {
    const sub = h.split('/')[1] || 'overview'
    view.value = 'demo'
    if (['overview', 'handbook', 'onion', 'draglab', 'mistakes', 'print'].includes(sub)) {
      demoTab.value = sub
    }
  } else if (view.value === 'demo') {
    view.value = 'landing'
  }
}

onMounted(() => {
  window.addEventListener('keydown', onGlobalKeydown)
  window.addEventListener('hashchange', syncFromHash)
  syncFromHash()
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onGlobalKeydown)
  window.removeEventListener('hashchange', syncFromHash)
  document.documentElement.style.overflow = ''
  document.body.style.overflow = ''
  document.body.style.paddingRight = ''
})
</script>

<template>
  <!-- ========================================================= -->
  <!-- 视图 1：官网产品介绍页 -->
  <!-- ========================================================= -->
  <div v-if="view === 'landing'" class="min-h-screen flex flex-col">
    <!-- 顶部公告条 -->
    <div class="bg-[#141f1a] text-white/90 text-[11px] sm:text-xs py-2 px-3 sm:px-4 text-center leading-relaxed">
      <span>上海新教材初中离线复习工作台 · </span>
      <b class="text-emerald-300">八年级上五科（数 · 物 · 化 · 英 · 语）已全部就绪</b>
      <span class="hidden sm:inline"> · 免注册直接在线体验核心闭环，桌面版一次买断全科可用</span>
      <a href="#pricing" class="ml-1.5 sm:ml-2 underline underline-offset-2 text-amber-300 hover:text-white font-semibold whitespace-nowrap">了解版本与内测 →</a>
    </div>

    <!-- 吸顶导航栏 -->
    <header class="sticky top-0 z-30 bg-[#fafaf7]/92 backdrop-blur-md border-b border-[#e4e8e3]">
      <div class="max-w-6xl mx-auto px-3.5 sm:px-4 md:px-6 h-14 sm:h-16 flex items-center gap-2 sm:gap-6">
        <a href="#" class="flex items-center gap-2 sm:gap-2.5 shrink-0">
          <span class="w-7 h-7 sm:w-8 sm:h-8 rounded-xl bg-[#1f6f54] text-white flex items-center justify-center font-bold text-xs sm:text-sm shadow-xs">学</span>
          <span class="font-bold text-sm tracking-tight text-[#141f1a] whitespace-nowrap">学径 <span class="font-normal text-[#5a6b62]">LearnBox</span></span>
        </a>

        <nav class="hidden md:flex items-center gap-5 text-xs font-medium text-[#5a6b62]">
          <a href="#five-subjects" class="text-[#1f6f54] font-bold hover:text-[#141f1a]">八上五科全览</a>
          <a href="#play-mistake" class="hover:text-[#141f1a]">A4 空白重做卷</a>
          <a href="#play-onion" class="text-[#a61c3c] font-bold hover:text-[#141f1a]">0 超纲剥洋葱</a>
          <a href="#play-handbook" class="hover:text-[#141f1a]">考点精讲</a>
          <a href="#compare" class="hover:text-[#141f1a]">方案对比</a>
          <a href="#pricing" class="hover:text-[#141f1a]">体验与版本</a>
        </nav>

        <div class="ml-auto flex items-center gap-2 sm:gap-2.5 shrink-0">
          <!-- 手机端主推在线体验，次推电脑版下载弹窗 -->
          <button
            @click="modalType = 'download'"
            class="sm:hidden text-xs px-2.5 py-1.5 rounded-xl border border-[#dce2dd] text-[#3a4a42] bg-white font-semibold cursor-pointer whitespace-nowrap"
          >
            电脑版
          </button>
          <button
            @click="enterDemo('overview')"
            class="sm:hidden text-xs px-3 py-1.5 rounded-xl bg-[#1f6f54] text-white font-semibold shadow-xs cursor-pointer whitespace-nowrap"
          >
            在线体验 →
          </button>
          <!-- 桌面端保持原样双 CTA -->
          <button
            @click="enterDemo('overview')"
            class="hidden sm:inline-block text-xs px-3.5 py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] bg-white hover:bg-[#eef6f2] font-semibold transition cursor-pointer whitespace-nowrap"
          >
            免下载 · 在线体验工作台
          </button>
          <button
            @click="modalType = 'download'"
            class="hidden sm:inline-block text-xs px-4 py-2 rounded-xl bg-[#1f6f54] text-white font-semibold hover:bg-[#175741] shadow-xs cursor-pointer whitespace-nowrap"
          >
            下载 Windows 客户端
          </button>
        </div>
      </div>
    </header>

    <!-- 首屏 Hero：定稿粗宋体 + 绛红超大毛笔「刷」+ 墨绿斜宋「拆解/填补」+ 右侧真实工作台窗口 -->
    <section class="grid-bg border-b border-[#e4e8e3]">
      <div class="max-w-6xl mx-auto px-4 md:px-6 pt-8 pb-10 sm:pt-12 sm:pb-14 md:pt-16 md:pb-16 space-y-8 sm:space-y-12">
        <div class="hero-split">
          <!-- 左 -->
          <div class="space-y-5 sm:space-y-6 min-w-0">
            <div class="eyebrow text-xs sm:text-sm md:text-base text-[#1f6f54]">Learn, practice, master — offline.</div>

            <h1 class="song-bold text-[32px] sm:text-[46px] xl:text-[52px] tracking-tight leading-[1.24] text-[#141f1a] m-0">
              不<span class="brush-char text-[54px] sm:text-[78px] xl:text-[84px] text-[#a61c3c] mx-1 -rotate-3 align-[-0.07em]">刷<svg class="brush-slash-svg" viewBox="0 0 100 84" preserveAspectRatio="none"><path d="M5,74 C18,62 44,41 88,12 C94,8 97,9 95,12 C80,26 48,49 16,74 C10,79 3,77 5,74 Z" fill="#141f1a" opacity="0.82"/><path d="M18,67 C42,49 66,31 86,18" fill="none" stroke="#a61c3c" stroke-width="1.6" stroke-dasharray="14 6 8 5" opacity="0.45"/></svg></span>题海。<br />
              <span class="song-italic text-[#1f6f54] mr-1">拆解</span>一道真题，<br />
              <span class="song-italic text-[#1f6f54] mr-1">填补</span>一个盲点。
            </h1>

            <p class="text-sm md:text-[15px] text-[#5a6b62] leading-relaxed m-0 max-w-lg">
              覆盖上海新教材<b class="text-[#1f6f54] font-bold">八上五科（数 · 物 · 化 · 英 · 语）</b>：从 <b class="text-[#a61c3c] font-bold">144 套上海历年期末真题</b>提炼 115 个高频考点与 64 个互动专题，像剥洋葱一样<b class="text-[#a61c3c] font-bold">定位解题断层</b>，配 A4 空白重做卷验真懂，全程零超纲、一次买断。
            </p>

            <div class="flex flex-col sm:flex-row sm:flex-wrap items-stretch sm:items-center gap-2.5 sm:gap-3 pt-1">
              <button
                @click="enterDemo('overview')"
                class="w-full sm:w-auto text-center px-6 py-3.5 rounded-2xl bg-[#1f6f54] text-white text-sm font-bold hover:bg-[#175741] shadow-md transition cursor-pointer"
              >
                免下载，在线体验工作台 →
              </button>
              <a
                href="#play-mistake"
                class="w-full sm:w-auto text-center px-6 py-3.5 rounded-2xl bg-white border border-[#dce2dd] hover:border-[#1f6f54] text-sm font-semibold text-[#141f1a] transition"
              >
                先看 A4 空白重做卷演示 ↓
              </a>
            </div>

            <div class="text-xs text-[#5a6b62] leading-relaxed">
              免注册 · 免折腾任何复杂配置 · 网页直接在线体验 A4 空白重做卷与 0 超纲拆题，满意再决定
            </div>
          </div>

          <!-- 右：真实学径工作台窗口 -->
          <div class="min-w-0">
            <div class="rounded-2xl border border-[#d6ddd8] bg-white shadow-[0_24px_60px_-24px_rgba(20,31,26,0.22)] overflow-hidden">
              <div class="h-9 px-3 sm:px-3.5 bg-[#f4f6f3] border-b border-[#e4e8e3] flex items-center justify-between text-[11px] text-[#5a6b62]">
                <div class="flex items-center gap-1.5 min-w-0">
                  <span class="w-2.5 h-2.5 rounded-full bg-[#e58b84] shrink-0"></span>
                  <span class="w-2.5 h-2.5 rounded-full bg-[#e8c474] shrink-0"></span>
                  <span class="w-2.5 h-2.5 rounded-full bg-[#7ec495] shrink-0"></span>
                  <span class="ml-1.5 sm:ml-2 font-semibold text-[#141f1a] truncate">学径 LearnBox</span>
                  <span class="hidden sm:inline text-[#7a8b82] truncate">· 上海八年级上 · 五科全覆盖（数/物/化/英/语）</span>
                </div>
                <button
                  @click="enterDemo('overview')"
                  class="text-[10px] px-2.5 py-0.5 rounded-full bg-[#1f6f54] text-white font-semibold hover:bg-[#175741] cursor-pointer shrink-0"
                >
                  点此在线体验 ↗
                </button>
              </div>

              <!-- 手机端紧凑模拟导航条 -->
              <div class="flex sm:hidden items-center gap-1.5 px-3 py-2 bg-white border-b border-[#e4e8e3] overflow-x-auto no-scrollbar text-[11px]">
                <button @click="enterDemo('overview')" class="shrink-0 px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">复习总览</button>
                <button @click="enterDemo('print')" class="shrink-0 px-2.5 py-1 rounded-lg bg-emerald-50 text-[#1f6f54] font-semibold cursor-pointer">A4 空白卷</button>
                <button @click="enterDemo('mistakes')" class="shrink-0 px-2.5 py-1 rounded-lg bg-red-50 text-red-700 font-semibold cursor-pointer">错题攻克 11待通</button>
                <button @click="enterDemo('handbook')" class="shrink-0 px-2.5 py-1 rounded-lg bg-[#f4f7f4] text-[#3a4a42] cursor-pointer">考点精讲 35</button>
              </div>

              <div class="grid grid-cols-1 sm:grid-cols-[142px_minmax(0,1fr)] bg-[#fafaf7] sm:min-h-[346px]">
                <div class="hidden sm:flex bg-white border-r border-[#e4e8e3] p-2.5 flex-col gap-1.5">
                  <div class="flex items-center gap-2 px-2 py-1.5 rounded-xl bg-[#fafaf7] border border-[#edf0ec] mb-1">
                    <span class="w-5 h-5 rounded-full bg-emerald-100 text-[10px] font-bold text-[#1f6f54] flex items-center justify-center shrink-0">八</span>
                    <div class="leading-tight min-w-0">
                      <div class="text-[11px] font-bold text-[#141f1a] truncate">八年级上</div>
                      <div class="text-[9px] text-[#5a6b62] truncate">上海沪教版</div>
                    </div>
                  </div>
                  <button @click="enterDemo('overview')" class="text-left px-2.5 py-1.5 rounded-lg bg-[#1f6f54] text-white text-[11px] font-semibold cursor-pointer">复习总览</button>
                  <button @click="enterDemo('handbook')" class="text-left px-2.5 py-1.5 rounded-lg text-[11px] text-[#3a4a42] hover:bg-[#f4f7f4] flex items-center justify-between cursor-pointer">
                    <span>考点精讲</span><span class="text-[9px] px-1.5 py-0.5 rounded bg-[#f1f4f1] text-[#5a6b62]">35</span>
                  </button>
                  <button @click="enterDemo('onion')" class="text-left px-2.5 py-1.5 rounded-lg text-[11px] text-[#3a4a42] hover:bg-[#f4f7f4] flex items-center justify-between cursor-pointer">
                    <span>压轴剥洋葱</span><span class="text-[9px] px-1.5 py-0.5 rounded bg-[#f1f4f1] text-[#5a6b62]">16</span>
                  </button>
                  <button @click="enterDemo('mistakes')" class="text-left px-2.5 py-1.5 rounded-lg text-[11px] text-[#3a4a42] hover:bg-[#f4f7f4] flex items-center justify-between cursor-pointer">
                    <span>错题攻克</span><span class="text-[9px] px-1.5 py-0.5 rounded bg-red-50 text-red-700 font-bold">11待通</span>
                  </button>
                  <button @click="enterDemo('print')" class="mt-auto pt-2 border-t border-[#edf0ec] px-2 text-[10px] text-[#5a6b62] flex items-center justify-between cursor-pointer hover:text-[#1f6f54]">
                    <span>A4 重做卷</span><span class="text-[#1f6f54] font-semibold">打印</span>
                  </button>
                </div>

                <div class="p-3 sm:p-3.5 space-y-2.5 sm:space-y-3 min-w-0">
                  <div class="rounded-xl bg-gradient-to-r from-[#174e3c] via-[#1f6f54] to-[#26608a] text-white p-3 sm:p-3.5 space-y-1.5">
                    <div class="inline-flex items-center gap-1 text-[9.5px] px-2 py-0.5 rounded-full bg-white/15 text-emerald-100">
                      上海沪教版八年级上 · 68 套期末题型统计驱动
                    </div>
                    <div class="text-[13px] font-bold leading-snug">先补高频薄弱考点，再做真题题型模拟验真懂</div>
                    <div class="text-[10px] text-white/80">已开启「同步零超纲护栏」：严守当前学期已学定理，绝不超纲炫技</div>
                  </div>

                  <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-left">
                    <div class="bg-white rounded-lg border border-[#e4e8e3] p-2"><div class="text-[9px] text-[#5a6b62]">新教材考点</div><div class="text-sm font-extrabold text-[#1f6f54]">35 <span class="text-[10px] font-normal">个</span></div></div>
                    <div class="bg-white rounded-lg border border-[#e4e8e3] p-2"><div class="text-[9px] text-[#5a6b62]">压轴模型</div><div class="text-sm font-extrabold text-[#1d4ed8]">16 <span class="text-[10px] font-normal">个</span></div></div>
                    <div class="bg-white rounded-lg border border-[#e4e8e3] p-2"><div class="text-[9px] text-[#5a6b62]">题型样本</div><div class="text-sm font-extrabold text-[#b45309]">68 <span class="text-[10px] font-normal">套</span></div></div>
                    <div class="bg-white rounded-lg border border-[#e4e8e3] p-2"><div class="text-[9px] text-[#5a6b62]">错题攻克</div><div class="text-sm font-extrabold text-[#b91c1c]">11 <span class="text-[10px] font-normal">待通</span></div></div>
                  </div>

                  <div class="bg-white rounded-xl border border-[#e4e8e3] p-3 space-y-2.5">
                    <div class="flex items-center justify-between gap-2">
                      <div class="text-[11px] font-bold text-[#141f1a]">本学期知识复习地图 · 按红标优先补漏洞</div>
                      <button @click="enterDemo('handbook')" class="text-[10px] text-[#1f6f54] font-semibold hover:underline cursor-pointer shrink-0">进去体验 →</button>
                    </div>
                    <div class="space-y-1.5">
                      <div class="text-[10px] font-semibold text-[#5a6b62]">第22章 直角三角形（期末第一高频章）</div>
                      <div class="flex flex-wrap gap-1.5 text-[10px]">
                        <span class="px-2 py-1 rounded-md bg-red-50/80 border border-red-200 text-[#141f1a] font-medium">22.3 勾股定理 <b class="text-red-600 ml-0.5">1错</b></span>
                        <button @click="enterDemo('handbook', 1)" class="px-2 py-1 rounded-md bg-[#fafaf7] border border-[#e4e8e3] text-[#3a4a42] cursor-pointer hover:border-[#1f6f54]">22.1 斜边中线</button>
                        <button @click="enterDemo('handbook', 3)" class="px-2 py-1 rounded-md bg-[#fafaf7] border border-[#e4e8e3] text-[#3a4a42] cursor-pointer hover:border-[#1f6f54]">22.8 等腰·等边</button>
                      </div>
                    </div>
                    <div class="space-y-1.5 pt-1 border-t border-[#f1f3f0]">
                      <div class="text-[10px] font-semibold text-[#5a6b62]">第21章 一元二次方程 · 第20章 二次根式</div>
                      <div class="flex flex-wrap gap-1.5 text-[10px]">
                        <button @click="enterDemo('handbook', 0)" class="px-2 py-1 rounded-md bg-[#fafaf7] border border-[#e4e8e3] text-[#3a4a42] cursor-pointer hover:border-[#1f6f54]">21.5 根的判别式</button>
                        <button @click="enterDemo('mistakes')" class="px-2 py-1 rounded-md bg-red-50/80 border border-red-200 text-[#141f1a] font-medium cursor-pointer hover:border-red-400">21.6 韦达定理 <b class="text-red-600 ml-0.5">2错</b></button>
                        <button @click="enterDemo('handbook', 2)" class="px-2 py-1 rounded-md bg-[#fafaf7] border border-[#e4e8e3] text-[#3a4a42] cursor-pointer hover:border-[#1f6f54]">20.7 根式化简求值</button>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 4 张核心指标卡 -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-3.5 text-left pt-1 sm:pt-2">
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-3.5 sm:p-5 shadow-[0_6px_20px_-14px_rgba(20,31,26,0.12)]">
            <div class="text-xl sm:text-2xl font-extrabold text-[#1f6f54]">五科 · 115 考点</div>
            <div class="text-xs font-bold mt-1 text-[#141f1a]">上海新教材八上全齐备</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">数/物/化/英/语独立护眼主题与护栏</div>
          </div>
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-3.5 sm:p-5 shadow-[0_6px_20px_-14px_rgba(20,31,26,0.12)]">
            <div class="text-xl sm:text-2xl font-extrabold text-[#141f1a]">64 互动工坊</div>
            <div class="text-xs font-bold mt-1 text-[#141f1a]">动图 · 实验 · 精听 · 双栏阅读</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">484 道零超纲原创母题 + 21 页真卷地图</div>
          </div>
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-3.5 sm:p-5 shadow-[0_6px_20px_-14px_rgba(20,31,26,0.12)]">
            <div class="text-xl sm:text-2xl font-extrabold text-[#141f1a]">30 天离线</div>
            <div class="text-xs font-bold mt-1 text-[#141f1a]">纯本地稳定运行零打扰</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">照片与错题只存自家电脑，一键备份</div>
          </div>
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-3.5 sm:p-5 shadow-[0_6px_20px_-14px_rgba(20,31,26,0.12)]">
            <div class="text-xl sm:text-2xl font-extrabold text-[#1f6f54]">按年级买断</div>
            <div class="text-xs font-bold mt-1 text-[#141f1a]">一次买断，五科全解锁</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">八上五科已就绪，后续年级陆续开放</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 01 五科全覆盖矩阵：数 / 物 / 化 / 英 / 语（桌面端一码全解锁） -->
    <section id="five-subjects" class="max-w-6xl mx-auto px-4 md:px-6 pt-12 sm:pt-14 pb-4 space-y-5 w-full">
      <div class="max-w-4xl space-y-2">
        <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Five Core Subjects · Tailored to Shanghai 8A New Textbooks.</div>
        <h2 class="song-bold text-[24px] sm:text-3xl md:text-[36px] leading-[1.3] tracking-tight text-[#141f1a] m-0">
          不止数学——上海八上<span class="text-[#a61c3c] mx-1">数 · 物 · 化 · 英 · 语</span>五科齐备，每科都有<span class="song-italic text-[#1f6f54] ml-1">专属破题利器</span>。
        </h2>
        <p class="text-sm text-[#5a6b62] leading-relaxed m-0">
          拒绝把五门课塞进同一个呆板模板：五科各自配有独立护眼主题色、上海 2024–2025 新教材零超纲护栏、仿真手绘期末真卷 X 光地图与原生互动工坊。
        </p>
      </div>

      <div class="grid sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
        <div class="bg-white border border-[#cde3d7] rounded-2xl p-4 space-y-2.5 flex flex-col">
          <div class="flex items-center justify-between">
            <span class="text-xs font-extrabold px-2.5 py-0.5 rounded-lg bg-[#e8f3ee] text-[#1f6f54]">📐 数学</span>
            <span class="text-[11px] text-[#5a6b62]">35 考点 · 138 题</span>
          </div>
          <div class="text-sm font-bold text-[#141f1a]">沪教新教材 · 五步剥洋葱</div>
          <p class="text-xs text-[#5a6b62] leading-relaxed m-0 flex-1">68 套真题考频分层、16 大压轴模型（含将军饮马/旋转翻折可拖动动图），严锁 0 相似 / 0 建系。</p>
          <div class="text-[11px] font-semibold text-[#1f6f54] pt-1 border-t border-[#edf0ec]">5 页手绘期末 X 光真卷</div>
        </div>

        <div class="bg-white border border-[#bdd7ec] rounded-2xl p-4 space-y-2.5 flex flex-col">
          <div class="flex items-center justify-between">
            <span class="text-xs font-extrabold px-2.5 py-0.5 rounded-lg bg-[#edf5fc] text-[#1e5b88]">⚡ 物理</span>
            <span class="text-[11px] text-[#5a6b62]">22 考点 · 90 题</span>
          </div>
          <div class="text-sm font-bold text-[#141f1a]">沪科五四新教材 · 互动实验室</div>
          <p class="text-xs text-[#5a6b62] leading-relaxed m-0 flex-1">12 大实验与作图专项（凸透镜/水透镜/平面镜/s-t 图像可拖动仿真），概念题三步秒杀、实验题五步拆解。</p>
          <div class="text-[11px] font-semibold text-[#1e5b88] pt-1 border-t border-[#edf0ec]">支持「密度」校本一键放行</div>
        </div>

        <div class="bg-white border border-[#e4bfd3] rounded-2xl p-4 space-y-2.5 flex flex-col">
          <div class="flex items-center justify-between">
            <span class="text-xs font-extrabold px-2.5 py-0.5 rounded-lg bg-[#faf0f5] text-[#883662]">🧪 化学</span>
            <span class="text-[11px] text-[#5a6b62]">18 考点 · 88 题</span>
          </div>
          <div class="text-sm font-bold text-[#141f1a]">沪教专题 1–3 · 装置仿真台</div>
          <p class="text-xs text-[#5a6b62] leading-relaxed m-0 flex-1">12 个原生可交互 SVG 化学实验（粗盐提纯、红磷测氧压强曲线、CO₂ 四花、万能瓶 6 玩法与便携供氧器）。</p>
          <div class="text-[11px] font-semibold text-[#883662] pt-1 border-t border-[#edf0ec]">支持「专题 4 水」校本放行</div>
        </div>

        <div class="bg-white border border-[#cfc9e8] rounded-2xl p-4 space-y-2.5 flex flex-col">
          <div class="flex items-center justify-between">
            <span class="text-xs font-extrabold px-2.5 py-0.5 rounded-lg bg-[#f2f0fa] text-[#574b90]">🔤 英语</span>
            <span class="text-[11px] text-[#5a6b62]">20 考点 · 84 题</span>
          </div>
          <div class="text-sm font-bold text-[#141f1a]">双栏语篇台 · 离线精听与写作</div>
          <p class="text-xs text-[#5a6b62] leading-relaxed m-0 flex-1">适配新卷语篇化趋势：左文右题 + 语法雷达 + 证据句高亮，内置纯离线英/美音三档精听与 6 大作文金句模板。</p>
          <div class="text-[11px] font-semibold text-[#574b90] pt-1 border-t border-[#edf0ec]">句型/情景/翻译薄弱项专攻</div>
        </div>

        <div class="bg-white border border-[#e4cdb7] rounded-2xl p-4 space-y-2.5 flex flex-col">
          <div class="flex items-center justify-between">
            <span class="text-xs font-extrabold px-2.5 py-0.5 rounded-lg bg-[#faf3ec] text-[#8b4c28]">📖 语文</span>
            <span class="text-[11px] text-[#5a6b62]">20 考点 · 84 题</span>
          </div>
          <div class="text-sm font-bold text-[#141f1a]">统编五四新教材 · 双栏阅读与写作</div>
          <p class="text-xs text-[#5a6b62] leading-relaxed m-0 flex-1">严锁 18 首必背古诗词默写、9 篇文言对比、100% 必考名著《红岩》、实词采分雷达与 600 字全命题作文升格台。</p>
          <div class="text-[11px] font-semibold text-[#8b4c28] pt-1 border-t border-[#edf0ec]">默认拦截旧教材《昆虫记》</div>
        </div>
      </div>
    </section>

    <!-- 04 真实错题闭环（M001 真实实拍原卷 + 一键打印 A4 空白重做卷） -->
    <section id="play-mistake" class="max-w-6xl mx-auto px-4 md:px-6 pt-12 sm:pt-16 pb-10 sm:pb-12 space-y-5 sm:space-y-6 w-full">
      <div class="max-w-4xl space-y-2.5">
        <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Real Mistake · A4 Blank Redo Sheet &amp; 3-Check Mastery.</div>
        <h2 class="song-bold text-[24px] sm:text-3xl md:text-[38px] leading-[1.3] tracking-tight text-[#141f1a] m-0">告别<span class="line-through decoration-[#a61c3c]/60 decoration-2 text-[#8a9991] mx-1 font-normal">抄完就忘</span>，把满篇红叉卷一键变成<span class="text-[#a61c3c] mx-1">「A4 空白重做卷」</span>、做对 3 题才<span class="song-italic text-[#1f6f54] ml-1">真正过关</span>。</h2>
        <p class="text-sm text-[#5a6b62] leading-relaxed m-0">
          下方为<b class="text-[#141f1a]">真实纸质练习卷实拍裁剪（已脱敏，可点击放大）</b>：自动拆出四色零超纲错因、配 3 道同考法检验题，周末一键藏掉红叉与答案，直接打成干干净净的 A4 白纸让孩子拿笔真重做：
        </p>
      </div>

      <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-4 sm:p-5 md:p-7 shadow-[0_12px_40px_-24px_rgba(20,31,26,0.18)] space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-[#edf0ec]">
          <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap gap-2 text-xs w-full sm:w-auto pb-1 sm:pb-0">
            <button @click="mistakePhase = 2" class="shrink-0 whitespace-nowrap px-3.5 py-1.5 rounded-xl font-semibold border cursor-pointer transition" :class="mistakePhase === 2 ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3] text-[#141f1a]'">① 真实错题诊断 + A4 空白卷闭环</button>
            <button @click="mistakePhase = 3" class="shrink-0 whitespace-nowrap px-3.5 py-1.5 rounded-xl font-semibold border cursor-pointer transition" :class="mistakePhase === 3 ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3] text-[#141f1a]'">② 护眼 A4 空白重做卷大图预览</button>
            <button @click="mistakePhase = 1" class="shrink-0 whitespace-nowrap px-3.5 py-1.5 rounded-xl font-semibold border cursor-pointer transition" :class="mistakePhase === 1 ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3] text-[#141f1a]'">③ 手机同 Wi-Fi 一扫传卷</button>
          </div>
          <span class="text-xs text-[#5a6b62]">所有照片与记录只存自家电脑</span>
        </div>

        <!-- 阶段 2：真实实拍错题卡 M001 -->
        <div v-if="mistakePhase === 2" class="space-y-5">
          <div class="flex flex-wrap items-center gap-2 sm:gap-2.5 pb-3 border-b border-[#edf0ec]">
            <span class="px-2.5 py-0.5 rounded-lg bg-[#1d4ed8] text-white font-mono text-xs font-bold">{{ mistakes[0].id }}</span>
            <b class="text-sm text-[#141f1a]">{{ mistakes[0].qno }}</b>
            <span class="text-xs px-2.5 py-0.5 rounded-full bg-sky-50 text-sky-700 font-semibold">{{ mistakes[0].kp }}</span>
            <span class="text-xs px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 font-medium">真实原卷实拍 · 已脱敏</span>
            <span class="sm:ml-auto text-xs font-bold px-2.5 py-1 rounded-full" :class="isCleared(mistakes[0]) ? 'bg-emerald-600 text-white' : 'bg-[#e8f3ee] text-[#1f6f54]'">
              {{ isCleared(mistakes[0]) ? '🏆 已通关 3/3！' : `同考法检验 ${mistakes[0].checks.filter(c => c.res === 'ok').length}/3` }}
            </span>
          </div>

          <div class="mistake-split">
            <div class="space-y-2 min-w-0">
              <button @click="openZoom(mistakes[0])" class="group block w-full text-left rounded-2xl overflow-hidden border border-[#dfd6bd] bg-[#fbf8f1] p-2 hover:border-[#1f6f54] transition cursor-zoom-in shadow-xs">
                <img :src="mistakes[0].photo" :alt="mistakes[0].caption" class="w-full h-auto block rounded-xl" />
                <div class="mt-2 flex items-center justify-between px-1 text-[11px] text-[#5a6b62]">
                  <span>真实手写原卷裁剪（不含姓名与学校）</span>
                  <span class="text-[#1f6f54] font-bold group-hover:underline">🔍 点击查看大图</span>
                </div>
              </button>
            </div>
            <div class="space-y-3 min-w-0 text-xs leading-relaxed">
              <div class="flex flex-wrap items-center gap-3">
                <span><span class="px-2 py-0.5 rounded bg-red-50 text-red-700 font-bold">孩子作答</span> {{ mistakes[0].studentAns }}</span>
                <span><span class="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-bold">正确答案</span> {{ mistakes[0].correctAns }}</span>
              </div>
              <div class="pl-3 border-l-[3px] border-red-500 space-y-0.5"><div class="font-bold text-red-700">错在哪</div><div class="text-[#2b3831]">{{ mistakes[0].wrong }}</div></div>
              <div class="pl-3 border-l-[3px] border-amber-500 space-y-0.5"><div class="font-bold text-amber-800">为什么错</div><div class="text-[#2b3831]">{{ mistakes[0].why }}</div></div>
              <div class="pl-3 border-l-[3px] border-emerald-600 space-y-0.5"><div class="font-bold text-emerald-800">怎么改</div><div class="text-[#2b3831]">{{ mistakes[0].fix }}</div></div>
              <div class="pl-3 border-l-[3px] border-blue-600 space-y-0.5"><div class="font-bold text-blue-800">解题步骤</div><div class="text-[#2b3831]">{{ mistakes[0].steps }}</div></div>
            </div>
          </div>

          <div class="pt-4 border-t border-[#edf0ec] space-y-3">
            <div class="text-xs font-bold text-[#141f1a]">检验 · 同考法 3 题（点下方按钮亲自体验通关）：</div>
            <div class="grid md:grid-cols-3 gap-3.5">
              <div v-for="c in mistakes[0].checks" :key="c.id" class="p-4 rounded-2xl border border-[#e4e8e3] bg-[#fafaf7] flex flex-col gap-2.5">
                <div class="text-[11px] font-bold text-[#1f6f54]">{{ c.tag }}</div>
                <div class="text-xs leading-relaxed text-[#141f1a] font-serif">{{ c.stem }}</div>
                <div v-if="c.opts" class="text-[11px] text-[#5a6b62] font-serif" v-html="c.opts"></div>
                <details class="text-xs"><summary class="cursor-pointer text-[#5a6b62] hover:text-[#1f6f54]">核对答案</summary><div class="mt-1 font-bold text-emerald-700">{{ c.ans }}</div></details>
                <div class="flex gap-1.5 pt-1 mt-auto">
                  <button @click="toggleMistakeCheck(c, 'ok')" class="flex-1 py-1.5 rounded-lg text-xs border cursor-pointer transition" :class="c.res === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-emerald-500'">做对了</button>
                  <button @click="toggleMistakeCheck(c, 'no')" class="flex-1 py-1.5 rounded-lg text-xs border cursor-pointer transition" :class="c.res === 'no' ? 'bg-red-600 text-white border-red-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-red-500'">又错了</button>
                </div>
              </div>
            </div>
          </div>

          <!-- 默认首屏直出：周末一键生成 A4 空白重做卷对比预览条 -->
          <div class="rounded-2xl bg-[#eef6f2]/85 border border-[#cde3d7] p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div class="space-y-1 text-xs">
              <div class="font-bold text-[#14533c] text-sm">🖨️ 周末拿笔真重做：一键自动隐藏原卷红叉，生成「A4 空白护眼重做卷」</div>
              <div class="text-[#3a4a42]">自动按本周未通关错题排版、留足画辅助线的草稿区，并另附一页「家长自留答案与步骤核对页」。</div>
            </div>
            <div class="flex flex-wrap gap-2 shrink-0">
              <button @click="mistakePhase = 3" class="px-3.5 py-2 rounded-xl bg-white border border-[#1f6f54] text-[#1f6f54] text-xs font-bold hover:bg-[#eef6f2] cursor-pointer">看本页 A4 卷样张</button>
              <button @click="enterDemo('print')" class="px-3.5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-bold hover:bg-[#175741] cursor-pointer">去工作台直接试打印 →</button>
            </div>
          </div>
        </div>

        <!-- 阶段 1：手机扫码直拍 -->
        <div v-else-if="mistakePhase === 1" class="grid md:grid-cols-2 gap-4 sm:gap-5 items-center">
          <div class="p-4 sm:p-5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] space-y-3">
            <div class="text-xs font-bold text-[#1f6f54]">告别“导照片 → 拖文件夹 → 手动拼文档”</div>
            <h4 class="text-base font-bold m-0">电脑打开工作台，手机同 Wi-Fi 扫一下就能直接拍整页试卷</h4>
            <p class="text-xs text-[#5a6b62] leading-relaxed m-0">手机拍完 3 秒自动同步到电脑大屏，智能拆出「错在哪 / 为什么错 / 怎么改 / 零超纲解题步骤」四色诊断卡，并自动匹配 3 道同考法题型检验。</p>
            <button @click="mistakePhase = 2" class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:bg-[#175741] cursor-pointer">返回查看真实生成的错题卡</button>
          </div>
          <div class="p-4 sm:p-5 rounded-2xl border border-[#e4e8e3] bg-[#f7f9f7] flex flex-col sm:flex-row items-start sm:items-center gap-4 sm:gap-5">
            <div class="w-24 h-24 rounded-xl bg-white border border-[#e4e8e3] p-2 grid grid-cols-6 gap-0.5 shrink-0">
              <div v-for="i in 36" :key="i" :style="{ background: (i * 7 + 2) % 3 ? '#141f1a' : 'transparent' }" />
            </div>
            <div class="text-xs space-y-1.5">
              <div class="font-bold">局域网直传 · 不经任何第三方云</div>
              <div class="text-[#5a6b62]">· 手机/iPad 连同一 Wi-Fi 即扫即用</div>
              <div class="text-[#5a6b62]">· 不占用 2 台授权电脑名额</div>
              <div class="text-[#5a6b62]">· 支持手动点选微调</div>
            </div>
          </div>
        </div>

        <!-- 阶段 3：A4 打印预览 -->
        <div v-else class="grid md:grid-cols-[1fr_320px] gap-4 sm:gap-5 items-center">
          <div class="p-4 sm:p-6 rounded-2xl border border-[#d6ddd8] bg-white shadow-inner space-y-4">
            <div class="flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#141f1a] pb-2">
              <div><div class="font-bold text-sm">八年级上数学 · 本周未通关错题重做卷（A4 空白护眼版）</div><div class="text-[11px] text-[#5a6b62]">日期：________ · 已自动隐藏原卷红笔与解析</div></div>
              <span class="text-[11px] px-2 py-0.5 rounded bg-[#fafaf7] border border-[#e4e8e3] shrink-0">第 1 页</span>
            </div>
            <div class="space-y-4 text-xs font-serif">
              <div><b>1. [19.7 科学记数法 · 单位换算]</b> 已知光在真空中速度约 3×10⁸ m/s，太阳光到达地球约 500 s，则地日距离约为 ________ km。<div class="h-8 border-b border-dashed border-[#e4e8e3]"></div></div>
              <div><b>2. [21.6 韦达定理 · Δ≥0 最值]</b> 方程 x² − 2px + p² − 2p + 4 = 0 两实根为 m、n，求 (m+5)(n+5) 的最小值。<div class="h-16 border-b border-dashed border-[#e4e8e3]"></div></div>
            </div>
          </div>
          <div class="space-y-3 text-xs">
            <div class="font-bold text-sm">少盯屏幕，拿笔在纸上画辅助线</div>
            <p class="text-[#5a6b62] leading-relaxed m-0">周末一键把本周「未通关错题 + 同考法检验题」打成干净空白卷，做完再回工作台打卡。</p>
            <div class="p-3 rounded-xl bg-[#eef6f2] text-[#1f6f54] font-semibold">✓ 自动隐藏原卷红笔与解析<br />✓ 自动留出草稿与解题空白区</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 02 唯一核心亮点区：五步剥洋葱解题思维流（融合步进辅助线动图 + 知识点直达 + 2道同题型模拟） -->
    <section id="play-onion" class="max-w-6xl mx-auto px-4 md:px-6 pt-12 sm:pt-16 pb-10 sm:pb-12 space-y-5 sm:space-y-6 w-full">
      <div class="max-w-3xl space-y-2.5 sm:space-y-3">
        <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Signature Method · Five-Step Onion Breakdown.</div>
        <h2 class="song-bold text-[24px] sm:text-3xl md:text-[38px] leading-[1.3] tracking-tight text-[#141f1a] m-0">
          搜题软件只甩<span class="line-through decoration-[#a61c3c]/60 decoration-2 text-[#8a9991] mx-1 font-normal">标准答案</span>，<br class="hidden sm:inline" />
          学径用<span class="text-[#a61c3c] mx-1">「五步剥洋葱」</span>教孩子<span class="song-italic text-[#1f6f54] ml-1">怎么想出来</span>。
        </h2>
        <p class="text-sm md:text-[15px] text-[#5a6b62] leading-relaxed m-0 max-w-2xl">
          从读题标条件、条件生条件联动动态辅助线，到卡在哪一步就点进去学哪一个知识点，最后用学霸大白话讲透思路并配 2 道同题型模拟验真懂：
        </p>
      </div>

      <!-- 五步思维流全景路线条 -->
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        <div class="step-pill-card p-3.5 rounded-2xl bg-white border border-[#e4e8e3] space-y-1">
          <div class="flex items-center justify-between"><span class="text-[10.5px] font-mono font-extrabold px-2 py-0.5 rounded bg-[#1f6f54] text-white">STEP 01</span><span class="text-[#1f6f54] text-xs font-bold hidden lg:inline">→</span></div>
          <div class="font-bold text-xs md:text-sm text-[#141f1a] pt-0.5">看题目 · 找条件</div>
          <div class="text-[11px] text-[#5a6b62] leading-relaxed">题干分色打圆角标 ①②③，对应图上颜色</div>
        </div>
        <div class="step-pill-card p-3.5 rounded-2xl bg-white border border-[#e4e8e3] space-y-1">
          <div class="flex items-center justify-between"><span class="text-[10.5px] font-mono font-extrabold px-2 py-0.5 rounded bg-[#2563eb] text-white">STEP 02</span><span class="text-[#94a3b8] text-xs font-bold hidden lg:inline">→</span></div>
          <div class="font-bold text-xs md:text-sm text-[#141f1a] pt-0.5">条件生条件</div>
          <div class="text-[11px] text-[#5a6b62] leading-relaxed">点任意一层，左侧动态画辅助线层层推演</div>
        </div>
        <div class="step-pill-card p-3.5 rounded-2xl bg-white border border-[#e4e8e3] space-y-1">
          <div class="flex items-center justify-between"><span class="text-[10.5px] font-mono font-extrabold px-2 py-0.5 rounded bg-purple-700 text-white">STEP 03</span><span class="text-[#94a3b8] text-xs font-bold hidden lg:inline">→</span></div>
          <div class="font-bold text-xs md:text-sm text-[#141f1a] pt-0.5">知识点直达</div>
          <div class="text-[11px] text-[#5a6b62] leading-relaxed">卡在哪一步，点击知识点徽章当场补盲点</div>
        </div>
        <div class="step-pill-card p-3.5 rounded-2xl bg-white border border-[#e4e8e3] space-y-1">
          <div class="flex items-center justify-between"><span class="text-[10.5px] font-mono font-extrabold px-2 py-0.5 rounded bg-[#a61c3c] text-white">STEP 04</span><span class="text-[#94a3b8] text-xs font-bold hidden lg:inline">→</span></div>
          <div class="font-bold text-xs md:text-sm text-[#141f1a] pt-0.5">关键点 &amp; 易错点</div>
          <div class="text-[11px] text-[#5a6b62] leading-relaxed">点破破题开关与 90% 丢分坑，不再踩雷</div>
        </div>
        <div class="step-pill-card col-span-2 sm:col-span-1 p-3.5 rounded-2xl bg-white border border-[#e4e8e3] space-y-1">
          <div class="flex items-center justify-between"><span class="text-[10.5px] font-mono font-extrabold px-2 py-0.5 rounded bg-amber-500 text-white">STEP 05</span><span class="text-amber-600 text-xs font-bold">✦</span></div>
          <div class="font-bold text-xs md:text-sm text-[#141f1a] pt-0.5">学霸 Tips</div>
          <div class="text-[11px] text-[#5a6b62] leading-relaxed">同桌大白话讲第一眼直觉与考场口诀</div>
        </div>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-2.5 sm:gap-3 pt-1">
        <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap items-center gap-2 w-full sm:w-auto pb-1 sm:pb-0">
          <button
            v-for="(m, i) in MODELS"
            :key="m.id"
            @click="landingModelIdx = i; landingStep = 0"
            class="shrink-0 text-xs px-3.5 sm:px-4 py-2 rounded-xl border cursor-pointer transition whitespace-nowrap"
            :class="i === landingModelIdx ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold shadow-xs' : 'bg-white border-[#e4e8e3] text-[#141f1a] hover:border-[#1f6f54] font-medium'"
          >
            {{ m.name }}
          </button>
        </div>
        <div class="text-xs text-[#5a6b62]">点击下方任意推演层，图示辅助线同步步进</div>
      </div>

      <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-4 sm:p-5 md:p-7 shadow-[0_18px_48px_-26px_rgba(20,31,26,0.2)] space-y-5 sm:space-y-6">
        <div class="flex flex-col sm:flex-row sm:items-start gap-2 pb-4 border-b border-[#edf0ec]">
          <span class="text-xs px-2.5 py-0.5 rounded-full bg-[#eef6f2] text-[#1f6f54] font-bold shrink-0 self-start">{{ curLandingModel.tag }}</span>
          <div class="text-sm text-[#141f1a] leading-loose flex-1 min-w-0" v-html="curLandingModel.problemHtml"></div>
        </div>

        <div class="onion-grid">
          <div class="space-y-4 min-w-0">
            <div class="space-y-3">
              <div class="rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] p-2.5 sm:p-4" v-html="curLandingSvg"></div>
              <div class="flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 text-xs">
                <button
                  @click="landingStep = Math.max(0, landingStep - 1)"
                  class="flex-1 sm:flex-none px-3.5 py-2 rounded-xl border border-[#e4e8e3] bg-white hover:border-[#1f6f54] cursor-pointer shrink-0 font-medium"
                  :class="landingStep <= 0 ? 'opacity-40' : ''"
                >
                  ← 上一层
                </button>
                <span class="order-first w-full sm:order-none sm:w-auto text-[#5a6b62] text-center py-1 sm:py-0 rounded-lg bg-[#fafaf7] sm:bg-transparent border border-[#edf0ec] sm:border-0">正在拆解：<b class="text-[#1f6f54]">{{ curLandingModel.layers[landingStep].lv }}</b></span>
                <button
                  @click="landingStep = Math.min(3, landingStep + 1)"
                  class="flex-1 sm:flex-none px-4 py-2 rounded-xl bg-[#1f6f54] hover:bg-[#175741] text-white font-bold cursor-pointer shrink-0"
                  :class="landingStep >= 3 ? 'opacity-40' : ''"
                >
                  剥开下一层 →
                </button>
              </div>
            </div>

            <!-- STEP 01 条件清单 -->
            <div class="p-4 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] space-y-2">
              <div class="text-xs font-extrabold text-[#141f1a] flex items-center gap-1.5">
                <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white text-[10px]">STEP 01</span>
                <span>看题目 · 找条件（对照题干圆角标）</span>
              </div>
              <div class="space-y-1.5">
                <div
                  v-for="cond in curLandingModel.conditions"
                  :key="cond.id"
                  class="flex items-start gap-2 p-2.5 rounded-xl border text-xs"
                  :class="cond.cls"
                >
                  <span class="w-4.5 h-4.5 rounded-full text-white text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5 px-1.5" :class="cond.dot">{{ cond.id }}</span>
                  <div class="leading-relaxed"><b>条件 {{ cond.id }}：</b>{{ cond.text }}</div>
                </div>
              </div>
            </div>
          </div>

          <div class="space-y-4 min-w-0">
            <!-- STEP 02 条件生条件 -->
            <div class="space-y-2">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="text-xs font-extrabold text-[#141f1a] flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-[#2563eb] text-white text-[10px]">STEP 02</span>
                  <span>条件生条件 · 点击任意一层联动左侧动态图</span>
                </div>
                <span class="text-[11px] text-[#1f6f54] font-semibold">👆 卡住可点右侧知识点</span>
              </div>
              <div class="space-y-2">
                <div
                  v-for="(ly, idx) in curLandingModel.layers"
                  :key="idx"
                  @click="landingStep = idx"
                  class="w-full text-left p-3.5 rounded-2xl border cursor-pointer transition space-y-1.5"
                  :class="idx === landingStep ? 'border-[#1f6f54] bg-[#eef6f2] shadow-xs' : 'border-[#e4e8e3] bg-[#fafaf7] hover:bg-white'"
                >
                  <div class="flex flex-wrap items-center justify-between gap-1.5">
                    <div class="flex flex-wrap items-center gap-1.5">
                      <span class="text-xs font-bold" :class="idx === landingStep ? 'text-[#1f6f54]' : 'text-[#141f1a]'">{{ ly.lv }}</span>
                      <span
                        v-for="f in ly.from"
                        :key="f"
                        class="px-1.5 py-0.5 rounded bg-white border border-[#d6e2dc] text-[#1f6f54] text-[10px] font-semibold"
                      >
                        {{ f }}
                      </span>
                    </div>
                    <button
                      v-if="ly.kp"
                      type="button"
                      @click.stop="openKpQuick(ly.kp)"
                      class="inline-flex items-center gap-1 px-2 py-0.5 rounded-lg bg-[#e6f6ee] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] font-bold text-[10.5px] transition cursor-pointer shrink-0"
                    >
                      <svg class="w-3.5 h-3.5 inline-block shrink-0" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 3.5A1.5 1.5 0 0 1 4 2h3.5v11.5H4a1.5 1.5 0 0 0-1.5 1V3.5Z"/><path d="M13.5 3.5A1.5 1.5 0 0 0 12 2H8.5v11.5H12a1.5 1.5 0 0 1 1.5 1V3.5Z"/></svg>
                      <span>{{ ly.kpLabel }} ↗</span>
                    </button>
                  </div>
                  <template v-if="idx === landingStep">
                    <div class="text-xs text-[#b91c1c] font-medium">{{ ly.stuck }}</div>
                    <div class="text-xs text-[#141f1a] leading-relaxed math-rich" v-html="ly.solve"></div>
                  </template>
                  <div v-else class="text-xs text-[#5a6b62] leading-relaxed math-rich" v-html="ly.solve"></div>
                </div>
              </div>
            </div>

            <!-- STEP 03 知识点直达 -->
            <div class="p-3.5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] space-y-2">
              <div class="text-xs font-extrabold text-[#141f1a] flex items-center gap-1.5">
                <span class="px-2 py-0.5 rounded bg-purple-700 text-white text-[10px]">STEP 03</span>
                <span>本题串联知识点（点击当场弹出图文精讲速查）</span>
              </div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="k in curLandingModel.kps"
                  :key="k.code"
                  type="button"
                  @click="openKpQuick(k.code)"
                  class="px-3 py-1.5 rounded-xl border border-[#1f6f54]/35 bg-[#eef6f2] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] text-xs font-bold transition cursor-pointer inline-flex items-center gap-1.5"
                >
                  <svg class="w-3.5 h-3.5 inline-block shrink-0" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 3.5A1.5 1.5 0 0 1 4 2h3.5v11.5H4a1.5 1.5 0 0 0-1.5 1V3.5Z"/><path d="M13.5 3.5A1.5 1.5 0 0 0 12 2H8.5v11.5H12a1.5 1.5 0 0 1 1.5 1V3.5Z"/></svg>
                  <span class="font-mono">{{ k.code }}</span>
                  <span>{{ k.name }}</span>
                  <span class="opacity-75">→ 点我学</span>
                </button>
              </div>
            </div>

            <!-- STEP 04 破题关键点 & 高频易错点 -->
            <div class="grid sm:grid-cols-2 gap-3">
              <div class="p-3.5 rounded-2xl bg-blue-50/55 border border-blue-200 text-xs leading-relaxed">
                <div class="font-bold text-blue-900 mb-1 flex items-center gap-1.5">
                  <span class="px-1.5 py-0.5 rounded bg-[#a61c3c] text-white text-[10px]">STEP 04</span>
                  <span>🔑 破题关键点</span>
                </div>
                <div class="text-[#1e293b]">{{ curLandingModel.keyPoint }}</div>
              </div>
              <div class="p-3.5 rounded-2xl bg-red-50/55 border border-red-200 text-xs leading-relaxed">
                <div class="font-bold text-[#a61c3c] mb-1">⚠️ 高频易错点（90% 丢分坑）</div>
                <div class="text-[#451a03]">{{ curLandingModel.pitfall }}</div>
              </div>
            </div>

            <!-- STEP 05 学霸 Tips -->
            <div class="p-3.5 rounded-2xl tips-paper space-y-1">
              <div class="text-xs font-extrabold text-amber-900 flex items-center gap-1.5">
                <span class="px-2 py-0.5 rounded bg-amber-500 text-white text-[10px]">STEP 05</span>
                <span>💬 学霸 Tips（同桌大白话讲这题怎么想）</span>
              </div>
              <div class="text-xs text-amber-950 leading-relaxed font-medium">{{ curLandingModel.tips }}</div>
            </div>
          </div>
        </div>

        <div class="pt-5 border-t border-[#edf0ec] space-y-3">
          <div class="text-xs font-bold text-[#141f1a]">听懂这道题后，马上用 2 道上海某区期末同题型模拟检验是否真掌握：</div>
          <div class="grid lg:grid-cols-2 gap-3.5 sm:gap-4">
            <div
              v-for="(c, ci) in curLandingModel.checks"
              :key="ci"
              class="p-3.5 sm:p-4 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] flex flex-col gap-3"
            >
              <div class="flex flex-wrap items-center justify-between gap-1.5">
                <span class="text-xs font-bold text-[#1f6f54]">同题型模拟检验 {{ ci + 1 }} / 2</span>
                <span class="text-[11px] px-2 py-0.5 rounded bg-white border border-[#e4e8e3] text-[#5a6b62]">{{ c.src }}</span>
              </div>
              <div class="exam-paper text-xs">
                <div v-if="c.svg" class="grid sm:grid-cols-[164px_minmax(0,1fr)] gap-3 items-center">
                  <div v-html="c.svg"></div>
                  <div class="leading-relaxed math-rich" v-html="c.q"></div>
                </div>
                <div v-else class="leading-relaxed math-rich" v-html="c.q"></div>
              </div>
              <details class="text-xs">
                <summary class="cursor-pointer text-[#1f6f54] font-bold">展开【答案 / 分析 / 零超纲详解】</summary>
                <div class="exam-sol space-y-1 text-xs math-rich">
                  <div><span class="sol-tag">【答案】</span><b v-html="c.ans"></b></div>
                  <div><span class="sol-tag">【分析】</span><span v-html="c.analysis"></span></div>
                  <div><span class="sol-tag">【详解】</span><span v-html="c.detail"></span></div>
                </div>
              </details>
              <div class="flex gap-2 pt-1 mt-auto">
                <button
                  @click="toggleMark(landingMarks, curLandingModel.id + '-' + ci, 'ok')"
                  class="flex-1 py-1.5 rounded-lg border text-xs cursor-pointer transition"
                  :class="landingMarks[curLandingModel.id + '-' + ci] === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-emerald-500'"
                >
                  ✓ 掌握了
                </button>
                <button
                  @click="toggleMark(landingMarks, curLandingModel.id + '-' + ci, 'no')"
                  class="flex-1 py-1.5 rounded-lg border text-xs cursor-pointer transition"
                  :class="landingMarks[curLandingModel.id + '-' + ci] === 'no' ? 'bg-red-600 text-white border-red-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-red-500'"
                >
                  ✗ 再看一遍
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 03 考点精讲卡（22.3 勾股定理） -->
    <section id="play-handbook" class="max-w-6xl mx-auto px-4 md:px-6 py-10 sm:py-12 space-y-5 sm:space-y-6 w-full">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div class="max-w-4xl space-y-2.5">
          <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">No out-of-syllabus shortcuts.</div>
          <h2 class="song-bold text-[24px] sm:text-3xl md:text-[36px] leading-[1.3] tracking-tight text-[#141f1a] m-0">拒绝<span class="line-through decoration-[#a61c3c]/60 decoration-2 text-[#8a9991] mx-1 font-normal">超纲炫技</span>，每个考点严守<span class="text-[#a61c3c] mx-1">「同步进度」</span><span class="song-italic text-[#1f6f54] ml-1">讲透再练</span>。</h2>
          <p class="text-sm text-[#5a6b62] leading-relaxed m-0">
            以全册第一大考点 <b class="text-[#141f1a]">22.3 勾股定理</b> 为例——左标右文讲清考法、踩坑、答题顺序，下面紧跟上海某区期末同题型模拟演练与折叠详解：
          </p>
        </div>
        <button
          @click="enterDemo('handbook')"
          class="w-full sm:w-auto text-center text-xs px-4 py-2.5 sm:py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] bg-white hover:bg-[#eef6f2] font-semibold cursor-pointer"
        >
          进入工作台体验另外 4 个全新必考考点 →
        </button>
      </div>

      <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl overflow-hidden shadow-[0_12px_40px_-24px_rgba(20,31,26,0.16)]">
        <div class="px-4 py-3.5 sm:px-6 sm:py-4 bg-[#fafaf7] border-b border-[#e4e8e3] flex flex-wrap items-center gap-2 sm:gap-3">
          <span class="text-xs px-2.5 py-0.5 rounded-full bg-red-50 text-red-700 font-bold">{{ LANDING_KP.level }}</span>
          <b class="text-base text-[#141f1a]">{{ LANDING_KP.code }} {{ LANDING_KP.name }}</b>
          <span class="text-xs text-[#5a6b62]">{{ LANDING_KP.freq }}</span>
          <span class="sm:ml-auto text-xs px-2.5 py-0.5 rounded-full bg-[#eef6f2] text-[#1f6f54] font-semibold">严守当前学期进度 · 0 超纲</span>
        </div>
        <div class="divide-y divide-[#edf0ec] text-sm">
          <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold text-[#1f6f54] pt-0.5">一句话讲透</div><div v-html="LANDING_KP.oneLiner"></div></div>
          <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold pt-0.5">核心高频考法</div><div class="space-y-1.5"><div v-for="(x, i) in LANDING_KP.methods" :key="i" v-html="x"></div></div></div>
          <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold text-[#1d4ed8] pt-0.5">公式速记</div><div class="text-xs leading-relaxed text-[#2b3831]" v-html="LANDING_KP.formulas"></div></div>
          <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold text-[#b91c1c] pt-0.5">孩子最常踩的坑</div><div class="space-y-1.5 text-[#5a6b62]"><div v-for="(x, i) in LANDING_KP.pitfalls" :key="i">· <span v-html="x"></span></div></div></div>
          <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4 bg-emerald-50/60"><div class="text-xs font-bold text-emerald-800 pt-0.5">答题逻辑顺序</div><div class="text-emerald-950 font-medium">{{ LANDING_KP.order }}</div></div>
          <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4 bg-amber-50/60"><div class="text-xs font-bold text-amber-800 pt-0.5">学霸小抄</div><div class="text-amber-950">{{ LANDING_KP.cheat }}</div></div>
          <div class="kp-row px-4 py-4 sm:px-6 sm:py-5 bg-white">
            <div class="text-xs font-bold text-[#1f6f54] pt-0.5">真题题型演练</div>
            <div class="space-y-4">
              <div v-for="(ex, i) in LANDING_KP.exams" :key="i" class="rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] p-3.5 sm:p-4 space-y-3">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="text-[11px] px-2 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54] font-bold">题型模拟 {{ i + 1 }}</span>
                  <span class="text-xs font-semibold text-[#5a6b62]">{{ ex.src }}</span>
                </div>
                <div class="exam-paper text-[13.5px]">
                  <div v-if="ex.svg" class="grid sm:grid-cols-[180px_minmax(0,1fr)] gap-4 items-center">
                    <div v-html="ex.svg"></div>
                    <div v-html="ex.stem"></div>
                  </div>
                  <div v-else v-html="ex.stem"></div>
                </div>
                <details class="text-xs">
                  <summary class="cursor-pointer inline-flex items-center gap-1.5 text-[#1f6f54] font-bold hover:underline select-none">展开【答案 / 分析 / 零超纲详解】</summary>
                  <div class="exam-sol space-y-1.5 text-xs">
                    <div><span class="sol-tag">【答案】</span><b v-html="ex.ans"></b></div>
                    <div><span class="sol-tag">【分析】</span><span v-html="ex.analysis"></span></div>
                    <div><span class="sol-tag">【详解】</span><span v-html="ex.detail"></span></div>
                  </div>
                </details>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 02.5 附赠互动彩蛋：100% 紧贴上海新教材八上第 22 章可拖动 SVG 实验 -->
    <section id="play-drag" class="max-w-6xl mx-auto px-4 md:px-6 py-10 sm:py-12 space-y-5 sm:space-y-6 w-full">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div class="max-w-3xl space-y-2.5">
          <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Bonus Interactive Lab · Drag to Understand.</div>
          <h2 class="song-bold text-[24px] sm:text-3xl md:text-[36px] leading-[1.3] tracking-tight text-[#141f1a] m-0">
            附赠加分彩蛋：讲十遍都讲不通的<span class="text-[#a61c3c] mx-1">几何动点</span>，让娃亲手<span class="song-italic text-[#1f6f54] ml-1">拖着看明白</span>。
          </h2>
          <p class="text-sm text-[#5a6b62] leading-relaxed m-0">
            等基础错题过关、准备冲高分压轴题时，无需装任何几何画板插件——按住图中红点直接拖动（电脑鼠标与手机触屏通用），3 秒看懂上海新八上第 22 章动点与旋转不变量：
          </p>
        </div>
        <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap gap-2 w-full sm:w-auto pb-1 sm:pb-0">
          <button
            @click="landingDragCode = 'M14'"
            class="shrink-0 whitespace-nowrap text-xs px-3.5 py-2 rounded-xl border cursor-pointer transition"
            :class="landingDragCode === 'M14' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold shadow-xs' : 'bg-white border-[#e4e8e3] text-[#141f1a] hover:border-[#1f6f54] font-medium'"
          >
            ① 将军饮马（拖点 P 找最短路）
          </button>
          <button
            @click="landingDragCode = 'M15_rotate'"
            class="shrink-0 whitespace-nowrap text-xs px-3.5 py-2 rounded-xl border cursor-pointer transition"
            :class="landingDragCode === 'M15_rotate' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold shadow-xs' : 'bg-white border-[#e4e8e3] text-[#141f1a] hover:border-[#1f6f54] font-medium'"
          >
            ② 旋转 90°（拖点 E 看 F 轨迹）
          </button>
          <button
            @click="landingDragCode = 'M15_fold'"
            class="shrink-0 whitespace-nowrap text-xs px-3.5 py-2 rounded-xl border cursor-pointer transition"
            :class="landingDragCode === 'M15_fold' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold shadow-xs' : 'bg-white border-[#e4e8e3] text-[#141f1a] hover:border-[#1f6f54] font-medium'"
          >
            ③ 矩形折叠（0°→180° 翻折）
          </button>
        </div>
      </div>

      <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-3.5 sm:p-5 md:p-7 shadow-[0_18px_48px_-26px_rgba(20,31,26,0.2)] space-y-4">
        <InteractiveModelLab :model-code="landingDragCode" />
        <div class="pt-3 border-t border-[#edf0ec] flex flex-wrap items-center justify-between gap-3 text-xs text-[#5a6b62]">
          <span>✨ 桌面离线完整版将可拖动图解<b class="text-[#141f1a]">直接内嵌到对应压轴例题中</b>（共 16 大压轴模型 48 道全对板带图题），纯离线丝滑拖动。</span>
          <button
            @click="modalType = 'download'"
            class="text-[#1f6f54] font-bold hover:underline cursor-pointer shrink-0"
          >
            下载 Windows 绿色版 →
          </button>
        </div>
      </div>
    </section>

    <!-- 方案对比 -->
    <section id="compare" class="bg-white border-y border-[#e4e8e3] py-12 sm:py-16 mt-4">
      <div class="max-w-6xl mx-auto px-4 md:px-6 space-y-5 sm:space-y-6">
        <div class="max-w-4xl space-y-2.5">
          <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Why LearnBox.</div>
          <h2 class="song-bold text-[24px] sm:text-3xl md:text-[36px] leading-[1.3] tracking-tight text-[#141f1a] m-0">不编造<span class="line-through decoration-[#a61c3c]/60 decoration-2 text-[#8a9991] mx-1 font-normal">假好评</span>，看清这套工具和<span class="text-[#a61c3c] mx-1">传统方式</span>的<span class="song-italic text-[#1f6f54] ml-1">核心区别</span>。</h2>
          <p class="text-sm text-[#5a6b62] m-0">不贴虚构的“某妈妈提分 30 分”聊天截图。你可以直接在网页里操作精选体验工作台，确认方法真管用再决定是否下载安装。</p>
        </div>

        <div class="md:hidden text-[11px] text-[#5a6b62] flex items-center justify-between">
          <span>← 左右滑动查看 4 种方案完整对比 →</span>
        </div>

        <div class="overflow-x-auto rounded-2xl border border-[#e4e8e3]">
          <table class="w-full min-w-[620px] text-xs md:text-sm text-left border-collapse">
            <thead>
              <tr class="bg-[#fafaf7] border-b border-[#e4e8e3] text-[#5a6b62]">
                <th class="sticky left-0 z-10 bg-[#fafaf7] py-3.5 px-3.5 sm:px-4 font-semibold shadow-[2px_0_6px_-4px_rgba(0,0,0,0.12)] md:shadow-none">对比维度</th>
                <th class="py-3.5 px-3.5 sm:px-4 font-bold text-[#1f6f54] bg-[#eef6f2]">学径工作台（本产品）</th>
                <th class="py-3.5 px-3.5 sm:px-4 font-semibold">大牌学习机</th>
                <th class="py-3.5 px-3.5 sm:px-4 font-semibold">搜题 App 会员</th>
                <th class="py-3.5 px-3.5 sm:px-4 font-semibold">线下 1 对 1 补课</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#edf0ec]">
              <tr v-for="(r, ri) in COMPARE_ROWS" :key="ri">
                <td class="sticky left-0 z-10 bg-white py-3.5 px-3.5 sm:px-4 font-semibold whitespace-nowrap shadow-[2px_0_6px_-4px_rgba(0,0,0,0.12)] md:shadow-none">{{ r[0] }}</td>
                <td class="py-3.5 px-3.5 sm:px-4 font-semibold text-[#141f1a] bg-[#f6fbf8]">{{ r[1] }}</td>
                <td class="py-3.5 px-3.5 sm:px-4 text-[#5a6b62]">{{ r[2] }}</td>
                <td class="py-3.5 px-3.5 sm:px-4 text-[#5a6b62]">{{ r[3] }}</td>
                <td class="py-3.5 px-3.5 sm:px-4 text-[#5a6b62]">{{ r[4] }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- 体验与版本 -->
    <section id="pricing" class="max-w-6xl mx-auto px-4 md:px-6 py-12 sm:py-16 space-y-6 sm:space-y-8 w-full">
      <div class="max-w-3xl space-y-2.5">
        <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Try first · Buy once.</div>
        <h2 class="song-bold text-[24px] sm:text-3xl md:text-[36px] leading-[1.3] tracking-tight text-[#141f1a] m-0">先<span class="text-[#a61c3c] mx-1">在线体验</span>，觉得真管用再<span class="song-italic text-[#1f6f54] ml-1">下载买断</span>。</h2>
        <p class="text-sm text-[#5a6b62] m-0">无需注册账号 · 无订阅续费 · 1 码支持 2 台电脑 + 家里手机/iPad 局域网免费连</p>
      </div>

      <div class="grid md:grid-cols-2 gap-5 sm:gap-6 items-stretch">
        <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-5 sm:p-7 flex flex-col justify-between space-y-6">
          <div class="space-y-4">
            <div class="text-xs font-bold text-[#5a6b62]">在线体验版 + Windows 免费体验版</div>
            <div class="flex items-baseline gap-2">
              <span class="text-4xl font-extrabold text-[#141f1a]">¥0</span>
              <span class="text-xs text-[#5a6b62]">不限时 · 免注册 · 免复杂配置</span>
            </div>
            <ul class="space-y-2.5 text-xs md:text-sm text-[#3a4a42] list-none pl-0 m-0">
              <li>✓ 网页免下载直接体验「A4 空白重做卷」与真实脱敏错题 3 题通关</li>
              <li>✓ 体验上海新八上 0 超纲必考考点精讲与同题型模拟</li>
              <li>✓ 体验五步剥洋葱分步拆题与可拖动几何彩蛋</li>
              <li>✓ 桌面免费版开箱即可体验 4 大必考考点、互动模型与 A4 空白卷打印</li>
              <li>✓ 所有学习数据支持随时一键导出备份，绝不绑定账号</li>
            </ul>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <button @click="enterDemo('print')" class="py-3 rounded-2xl bg-[#eef6f2] text-[#1f6f54] hover:bg-[#dceee6] text-xs font-bold text-center transition cursor-pointer">网页在线体验 →</button>
            <button @click="modalType = 'download'" class="py-3 rounded-2xl border border-[#141f1a] hover:bg-[#141f1a] hover:text-white text-xs font-bold transition cursor-pointer">下载 Windows 版</button>
          </div>
        </div>

        <div class="bg-[#141f1a] text-white rounded-2xl sm:rounded-3xl p-5 sm:p-7 flex flex-col justify-between space-y-6 shadow-xl relative overflow-hidden">
          <div class="absolute top-4 right-4 sm:top-5 sm:right-5 text-[11px] px-2.5 py-1 rounded-full bg-amber-400 text-[#141f1a] font-bold">内测早鸟通道</div>
          <div class="space-y-4">
            <div class="text-xs font-bold text-emerald-300 pr-24">上海新教材八年级上 · 五科完整离线版</div>
            <div class="flex flex-wrap items-baseline gap-2.5">
              <span class="text-2xl sm:text-3xl font-extrabold">按年级买断</span>
              <span class="text-xs text-white/75">五科全解锁 · 无订阅续费 · 支持 7 天无理由退款</span>
            </div>
            <ul class="space-y-2.5 text-xs md:text-sm text-white/90 list-none pl-0 m-0">
              <li>✓ <b>解锁八上五科完整图谱</b>：数/物/化/英/语共 115 个新教材考点 + 64 大互动专题与作文工坊 + 484 道零超纲原创母题</li>
              <li>✓ <b>21 页仿真手绘期末 X 光地图</b>：五科全卷固定题位拆解，传卷后自动点亮红圈薄弱点与绿钩通关热力</li>
              <li>✓ <b>完整错题重做闭环</b>：每日 20 分钟补漏清单 + 无限次 A4 空白重做卷打印 + 推广期免配置拍卷通道 + 家长周报复盘长图</li>
              <li>✓ 1 枚激活码绑 2 台电脑（同 Wi-Fi 手机/iPad 免费连），数据全存本地并支持一键导出备份换机</li>
            </ul>
            <div class="p-3 rounded-2xl bg-white/8 border border-white/15 text-[11px] text-white/80 space-y-1">
              <div class="font-semibold text-emerald-300">安心保障与年级开放规划：</div>
              <div>🛡 先免费体验 · 正式版 7 天无理由退款 · 作者一对一售后</div>
              <div>✅ 八年级上五科（已齐备） · 🔜 八年级下（开发中） · 🗓 六/七/九年级（后续陆续上线）</div>
            </div>
          </div>
          <button @click="openWaitlistModal()" class="w-full py-3 rounded-2xl bg-[#27936e] hover:bg-[#1f7c5c] text-white text-sm font-bold transition cursor-pointer">
            登记早鸟优先通知 &amp; 反馈需求 →
          </button>
        </div>
      </div>
    </section>

    <!-- FAQ -->
    <section id="faq" class="max-w-6xl mx-auto px-4 md:px-6 pb-12 sm:pb-16 space-y-4 sm:space-y-5 w-full">
      <div class="max-w-3xl space-y-2.5">
        <div class="eyebrow text-xs sm:text-sm text-[#1f6f54]">Questions &amp; Answers.</div>
        <h2 class="song-bold text-[24px] sm:text-3xl md:text-[36px] leading-[1.3] tracking-tight text-[#141f1a] m-0">家长最关心的 <span class="text-[#a61c3c] mx-0.5">5 个</span><span class="song-italic text-[#1f6f54] ml-1">关键问题</span>。</h2>
      </div>
      <div v-for="(f, i) in FAQS" :key="i" class="bg-white border border-[#e4e8e3] rounded-2xl overflow-hidden">
        <button @click="openFaq = openFaq === i ? -1 : i" class="w-full px-4 py-3.5 sm:px-5 sm:py-4 text-left flex items-center justify-between gap-3 cursor-pointer">
          <span class="text-sm font-bold text-[#141f1a]">{{ f.q }}</span>
          <span class="text-[#1f6f54] font-bold text-base shrink-0">{{ openFaq === i ? '−' : '+' }}</span>
        </button>
        <div v-if="openFaq === i" class="px-4 sm:px-5 pb-4 text-xs md:text-sm text-[#5a6b62] leading-relaxed border-t border-[#f1f3f0] pt-3">{{ f.a }}</div>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="mt-auto border-t border-[#e4e8e3] bg-white py-10 px-4 md:px-6 text-xs text-[#5a6b62]">
      <div class="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-4">
        <div class="space-y-1">
          <div class="font-bold text-[#141f1a]">学径 LearnBox · 家庭自主学习整理工具</div>
          <div>主站：<a href="https://learnbox.cc" class="hover:underline text-[#1f6f54]">learnbox.cc</a> · 本站：k12.learnbox.cc</div>
        </div>
        <div class="flex flex-wrap gap-5">
          <button @click="enterDemo('overview')" class="hover:text-[#141f1a] font-semibold text-[#1f6f54] cursor-pointer">打开在线体验工作台</button>
          <button @click="modalType = 'guide'" class="hover:text-[#141f1a] cursor-pointer">进阶技术配置说明</button>
          <button @click="modalType = 'privacy'" class="hover:text-[#141f1a] cursor-pointer">隐私与本地数据声明</button>
        </div>
      </div>
    </footer>
  </div>

  <!-- ========================================================= -->
  <!-- 视图 2：免下载在线体验工作台（4 个全新必考考点，与首页 0 重复） -->
  <!-- ========================================================= -->
  <div v-else class="min-h-screen">
    <div class="app-shell">
      <aside class="bg-white border-b md:border-b-0 md:border-r border-[#e4e8e3] flex flex-col min-w-0 w-full">
        <div class="px-3.5 py-2.5 md:p-4 border-b border-[#edf0ec] flex items-center justify-between gap-2">
          <div class="flex items-center gap-2.5 min-w-0">
            <span class="w-8 h-8 rounded-xl bg-[#1f6f54] text-white flex items-center justify-center font-bold text-sm shrink-0">学</span>
            <div class="leading-tight min-w-0">
              <div class="font-bold text-sm text-[#141f1a] truncate">学径 LearnBox</div>
              <div class="text-[11px] text-[#5a6b62] truncate">在线体验工作台 · 免安装</div>
            </div>
          </div>
          <button @click="exitDemo()" class="text-[11px] px-2.5 py-1.5 rounded-lg border border-[#e4e8e3] text-[#5a6b62] hover:text-[#141f1a] md:hidden cursor-pointer shrink-0">← 官网</button>
        </div>

        <div class="p-3 hidden md:block">
          <div class="p-3 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] flex items-center gap-2.5">
            <span class="w-8 h-8 rounded-full bg-emerald-100 text-[#1f6f54] font-bold text-xs flex items-center justify-center shrink-0">八上</span>
            <div class="min-w-0 leading-tight">
              <div class="text-xs font-bold text-[#141f1a] truncate">上海沪教版 · 八年级上</div>
              <div class="text-[10px] text-[#5a6b62]">在线体验 · 精选 4 大全新必考</div>
            </div>
          </div>
        </div>

        <nav class="px-3 py-2 md:py-0 md:pb-3 flex overflow-x-auto no-scrollbar md:flex-col md:overflow-visible gap-1.5">
          <button
            v-for="it in [
              ['overview', '复习总览', '在线体验'],
              ['mistakes', '真实错题本', remainingMistakes > 0 ? remainingMistakes + '待通' : '已全通'],
              ['print', 'A4 空白卷', '护眼打印'],
              ['handbook', '0超纲精讲', '精选 4 必考'],
              ['onion', '五步剥洋葱', '精选 3 题'],
              ['draglab', '几何动图', '3 个彩蛋'],
            ]"
            :key="it[0]"
            @click="demoTab = it[0]"
            class="shrink-0 whitespace-nowrap px-3 py-2 rounded-xl text-xs font-semibold flex items-center justify-between gap-2 cursor-pointer transition md:w-full"
            :class="demoTab === it[0] ? 'bg-[#1f6f54] text-white shadow-xs' : 'text-[#3a4a42] hover:bg-[#f4f7f4] border border-[#edf0ec] md:border-0'"
          >
            <span>{{ it[1] }}</span>
            <span
              class="text-[10px] px-1.5 py-0.5 rounded-md"
              :class="demoTab === it[0] ? 'bg-white/20 text-white' : (it[0] === 'mistakes' && remainingMistakes > 0 ? 'bg-red-50 text-red-700 font-bold' : 'bg-[#f1f4f1] text-[#5a6b62]')"
            >
              {{ it[2] }}
            </span>
          </button>
        </nav>

        <div class="mt-auto p-3.5 border-t border-[#edf0ec] space-y-2 hidden md:block">
          <div class="p-3 rounded-2xl bg-[#eef6f2] border border-[#cde6da] text-[11px] text-[#141f1a] space-y-1.5">
            <div class="font-bold text-[#1f6f54]">体验完觉得顺手？</div>
            <div class="text-[#3a4a42] leading-relaxed">桌面版离线解锁上海八上五科（数/物/化/英/语）共 115 个新教材考点、64 套互动专题与手机扫码拍卷。</div>
            <button @click="exitDemo('pricing')" class="w-full py-2 rounded-xl bg-[#1f6f54] hover:bg-[#175741] text-white font-bold text-xs mt-1 cursor-pointer">了解桌面完整版 →</button>
          </div>
          <button @click="exitDemo()" class="w-full text-center text-xs text-[#5a6b62] hover:text-[#141f1a] py-1 cursor-pointer">← 返回产品介绍页</button>
        </div>
      </aside>

      <div class="flex flex-col min-w-0 bg-[#fafaf7]">
        <header class="sticky top-0 z-20 bg-white/92 backdrop-blur-md border-b border-[#e4e8e3] px-3.5 md:px-6 py-2 md:py-0 md:h-14 flex flex-wrap items-center justify-between gap-2">
          <span class="text-[11px] sm:text-xs px-2 sm:px-2.5 py-1 rounded-lg bg-[#eef6f2] text-[#1f6f54] font-bold whitespace-nowrap shrink-0">
            <span class="sm:hidden">沪教版 · 八上数学</span>
            <span class="hidden sm:inline">上海 · 沪教版 · 八年级上数学</span>
          </span>
          <span class="hidden xl:inline text-xs text-[#5a6b62] whitespace-nowrap">全程开启「同步零超纲护栏」</span>
          <div class="ml-auto flex items-center gap-2 shrink-0">
            <span class="text-[11px] sm:text-xs px-2 sm:px-2.5 py-1 rounded-full bg-[#fafaf7] border border-[#e4e8e3] text-[#3a4a42] font-medium whitespace-nowrap">
              <span class="hidden sm:inline">体验进度：</span>考点 <b class="text-[#1f6f54]">{{ masteredCount }}/4</b> · 错题 <b class="text-[#1f6f54]">{{ clearedCount }}/2</b>
            </span>
            <button @click="exitDemo()" class="hidden md:inline-flex text-xs px-3 py-1.5 rounded-xl border border-[#e4e8e3] bg-white hover:border-[#1f6f54] text-[#141f1a] font-medium cursor-pointer whitespace-nowrap">← 返回官网</button>
          </div>
        </header>

        <main class="p-3.5 sm:p-4 md:p-6 max-w-[1120px] w-full mx-auto space-y-5 sm:space-y-6">
          <!-- Tab 1: 复习总览 -->
          <div v-if="demoTab === 'overview'" class="fade-up space-y-5 sm:space-y-6">
            <div class="rounded-2xl sm:rounded-3xl bg-gradient-to-r from-[#174e3c] via-[#1f6f54] to-[#26608a] text-white p-4 sm:p-6 flex flex-wrap items-center justify-between gap-4">
              <div class="space-y-2 max-w-xl">
                <div class="inline-block text-[11px] px-2.5 py-0.5 rounded-full bg-white/15 text-emerald-100">免下载 · 在线体验工作台</div>
                <h1 class="text-lg sm:text-xl md:text-2xl font-extrabold m-0 leading-snug">先在这里亲手操作 2 分钟，看懂这套复习闭环</h1>
                <p class="text-xs text-white/85 leading-relaxed m-0">精选与首页完全不重复的 4 个高频必考考点（横跨二次根式、一元二次方程、直角三角形），外加真实手写错题卡与 A4 空白重做卷，所有勾选实时联动。</p>
              </div>
              <div class="flex flex-col sm:flex-row flex-wrap gap-2 w-full sm:w-auto">
                <button @click="demoTab = 'print'" class="w-full sm:w-auto text-center px-4 py-2.5 rounded-xl bg-white text-[#141f1a] text-xs font-bold hover:bg-emerald-50 cursor-pointer">🖨️ 先看 A4 空白重做卷 →</button>
                <button @click="demoTab = 'mistakes'" class="w-full sm:w-auto text-center px-4 py-2.5 rounded-xl bg-white/15 border border-white/25 text-white text-xs font-semibold hover:bg-white/25 cursor-pointer">看韦达定理实拍错题卡</button>
                <button @click="demoTab = 'handbook'" class="w-full sm:w-auto text-center px-4 py-2.5 rounded-xl bg-white/15 border border-white/25 text-white text-xs font-semibold hover:bg-white/25 cursor-pointer">体验 0 超纲必考精讲</button>
              </div>
            </div>

            <div class="grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-3.5">
              <div class="bg-white rounded-2xl border border-[#e4e8e3] p-3.5 sm:p-4"><div class="text-xs text-[#5a6b62]">精选必考体验</div><div class="text-xl sm:text-2xl font-extrabold text-[#1f6f54] mt-1">{{ masteredCount }} / 4 <span class="text-xs font-normal text-[#5a6b62]">已掌握</span></div><div class="text-[11px] text-[#5a6b62] mt-0.5">完整离线版含 35 个新教材考点</div></div>
              <div class="bg-white rounded-2xl border border-[#e4e8e3] p-3.5 sm:p-4"><div class="text-xs text-[#5a6b62]">五步剥洋葱模型</div><div class="text-xl sm:text-2xl font-extrabold text-[#1d4ed8] mt-1">3 <span class="text-xs font-normal text-[#5a6b62]">个可操作</span></div><div class="text-[11px] text-[#5a6b62] mt-0.5">完整离线版含 16 模型 48 题</div></div>
              <div class="bg-white rounded-2xl border border-[#e4e8e3] p-3.5 sm:p-4"><div class="text-xs text-[#5a6b62]">真实实拍错题通关</div><div class="text-xl sm:text-2xl font-extrabold mt-1" :class="remainingMistakes === 0 ? 'text-emerald-600' : 'text-red-600'">{{ clearedCount }} / 2 <span class="text-xs font-normal text-[#5a6b62]">已通关</span></div><div class="text-[11px] text-[#5a6b62] mt-0.5">3 题全对即自动通关</div></div>
              <div class="bg-white rounded-2xl border border-[#e4e8e3] p-3.5 sm:p-4"><div class="text-xs text-[#5a6b62]">课内零超纲护栏</div><div class="text-xl sm:text-2xl font-extrabold text-[#141f1a] mt-1">100%</div><div class="text-[11px] text-[#5a6b62] mt-0.5">0 相似 / 0 三角比 / 0 建系</div></div>
            </div>

            <div class="bg-white rounded-2xl sm:rounded-3xl border border-[#e4e8e3] p-4 sm:p-5 md:p-6 space-y-5">
              <div>
                <h2 class="text-base font-extrabold m-0">本学期知识复习地图（精选 4 个与首页不重复的必考考点）</h2>
                <div class="text-xs text-[#5a6b62] mt-0.5">点击下方 4 张卡片直达「精讲 + 上海某区期末题型模拟」；灰色带锁为完整桌面版目录</div>
              </div>
              <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
                <button
                  v-for="(k, idx) in DEMO_KPS"
                  :key="k.code"
                  @click="demoKpIdx = idx; demoTab = 'handbook'"
                  class="text-left p-4 rounded-2xl border transition cursor-pointer"
                  :class="masteredKp[k.code] ? 'bg-emerald-50/70 border-emerald-300' : 'bg-[#fafaf7] border-[#cde6da] hover:border-[#1f6f54] hover:bg-white'"
                >
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-[11px] px-2 py-0.5 rounded-full font-bold" :class="masteredKp[k.code] ? 'bg-emerald-600 text-white' : 'bg-red-50 text-red-700'">{{ masteredKp[k.code] ? '✓ 已掌握' : k.level }}</span>
                    <span class="text-[10px] text-[#5a6b62]">{{ k.chapter.split(' ')[0] }}</span>
                  </div>
                  <div class="text-sm font-extrabold text-[#141f1a] mt-2 leading-snug">{{ k.code }} {{ k.name }}</div>
                  <div class="text-[11px] text-[#5a6b62] mt-1 leading-snug">{{ k.freq.split('·')[0] }}</div>
                </button>
              </div>

              <div class="space-y-3 pt-4 border-t border-[#edf0ec]">
                <div class="text-xs font-bold text-[#5a6b62]">完整桌面版其余考点目录（离线全解锁）</div>
                <div v-for="(g, gi) in LOCKED_KPS" :key="gi" class="space-y-1.5">
                  <div class="text-[11px] font-semibold text-[#5a6b62]">{{ g[0] }}</div>
                  <div class="flex flex-wrap gap-2">
                    <button
                      v-for="n in g[1]"
                      :key="n"
                      @click="openLock(`考点「${n}」位于完整离线工作台（共 35 个上海新教材八上考点精讲 + 68 套期末题型统计驱动）。`)"
                      class="px-2.5 py-1 rounded-lg bg-[#f4f6f4] border border-[#e4e8e3] text-[11px] text-[#7a8b82] hover:border-[#94a3b8] cursor-pointer"
                    >
                      🔒 {{ n }}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Tab 2: 考点精讲（4 个全新必考） -->
          <div v-else-if="demoTab === 'handbook'" class="space-y-4 sm:space-y-5">
            <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap gap-2 pb-1 sm:pb-0">
              <button
                v-for="(k, i) in DEMO_KPS"
                :key="k.code"
                @click="demoKpIdx = i"
                class="shrink-0 whitespace-nowrap px-3.5 py-2 rounded-xl text-xs border cursor-pointer transition"
                :class="i === demoKpIdx ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold' : 'bg-white border-[#e4e8e3] hover:border-[#1f6f54]'"
              >
                {{ masteredKp[k.code] ? '✓ ' : '' }}{{ k.code }} {{ k.name }}
              </button>
            </div>

            <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl overflow-hidden shadow-xs">
              <div class="px-4 py-3.5 sm:px-6 sm:py-4 bg-[#fafaf7] border-b border-[#e4e8e3] flex flex-wrap items-center gap-2 sm:gap-3">
                <span class="text-xs px-2.5 py-0.5 rounded-full bg-red-50 text-red-700 font-bold">{{ curDemoKp.level }}</span>
                <b class="text-base text-[#141f1a]">{{ curDemoKp.code }} {{ curDemoKp.name }}</b>
                <span class="text-xs text-[#5a6b62]">{{ curDemoKp.freq }}</span>
                <button
                  @click="masteredKp[curDemoKp.code] = !masteredKp[curDemoKp.code]"
                  class="sm:ml-auto px-3.5 py-1.5 rounded-xl text-xs font-bold border cursor-pointer transition"
                  :class="masteredKp[curDemoKp.code] ? 'bg-emerald-600 text-white border-emerald-600' : 'bg-white border-[#1f6f54] text-[#1f6f54] hover:bg-[#eef6f2]'"
                >
                  {{ masteredKp[curDemoKp.code] ? '✓ 已掌握（点击取消）' : '标记已掌握' }}
                </button>
              </div>
              <div class="divide-y divide-[#edf0ec] text-sm">
                <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold text-[#1f6f54] pt-0.5">一句话讲透</div><div v-html="curDemoKp.oneLiner"></div></div>
                <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold pt-0.5">核心高频考法</div><div class="space-y-1.5"><div v-for="(x, i) in curDemoKp.methods" :key="i" v-html="x"></div></div></div>
                <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold text-[#1d4ed8] pt-0.5">公式速记</div><div class="text-xs leading-relaxed text-[#2b3831]" v-html="curDemoKp.formulas"></div></div>
                <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4"><div class="text-xs font-bold text-[#b91c1c] pt-0.5">孩子最常踩的坑</div><div class="space-y-1.5 text-[#5a6b62]"><div v-for="(x, i) in curDemoKp.pitfalls" :key="i">· <span v-html="x"></span></div></div></div>
                <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4 bg-emerald-50/60"><div class="text-xs font-bold text-emerald-800 pt-0.5">答题逻辑顺序</div><div class="text-emerald-950 font-medium">{{ curDemoKp.order }}</div></div>
                <div class="kp-row px-4 py-3.5 sm:px-6 sm:py-4 bg-amber-50/60"><div class="text-xs font-bold text-amber-800 pt-0.5">学霸小抄</div><div class="text-amber-950">{{ curDemoKp.cheat }}</div></div>
                <div class="kp-row px-4 py-4 sm:px-6 sm:py-5 bg-white">
                  <div class="text-xs font-bold text-[#1f6f54] pt-0.5">真题题型演练</div>
                  <div class="space-y-4">
                    <div v-for="(ex, i) in curDemoKp.exams" :key="i" class="rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] p-3.5 sm:p-4 space-y-3">
                      <div class="flex flex-wrap items-center gap-2">
                        <span class="text-[11px] px-2 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54] font-bold">题型模拟 {{ i + 1 }}</span>
                        <span class="text-xs font-semibold text-[#5a6b62]">{{ ex.src }}</span>
                      </div>
                      <div class="exam-paper text-[13.5px]">
                        <div v-if="ex.svg" class="grid sm:grid-cols-[180px_minmax(0,1fr)] gap-4 items-center">
                          <div v-html="ex.svg"></div>
                          <div v-html="ex.stem"></div>
                        </div>
                        <div v-else v-html="ex.stem"></div>
                      </div>
                      <details class="text-xs">
                        <summary class="cursor-pointer inline-flex items-center gap-1.5 text-[#1f6f54] font-bold hover:underline select-none">展开【答案 / 分析 / 零超纲详解】</summary>
                        <div class="exam-sol space-y-1.5 text-xs">
                          <div><span class="sol-tag">【答案】</span><b v-html="ex.ans"></b></div>
                          <div><span class="sol-tag">【分析】</span><span v-html="ex.analysis"></span></div>
                          <div><span class="sol-tag">【详解】</span><span v-html="ex.detail"></span></div>
                        </div>
                      </details>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Tab 3: 五步剥洋葱 -->
          <div v-else-if="demoTab === 'onion'" class="space-y-4 sm:space-y-5">
            <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap gap-2 pb-1 sm:pb-0">
              <button
                v-for="(m, i) in MODELS"
                :key="m.id"
                @click="demoModelIdx = i; demoStep = 0"
                class="shrink-0 whitespace-nowrap px-3.5 sm:px-4 py-2 rounded-xl text-xs border cursor-pointer transition"
                :class="i === demoModelIdx ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold' : 'bg-white border-[#e4e8e3] hover:border-[#1f6f54]'"
              >
                {{ m.name }}
              </button>
              <button
                @click="openLock('完整离线工作台内置全部 16 个高频压轴模型（含手拉手旋转全等、一线三垂直 K 字全等、斜边中线造等腰、倍长中线等），每模型均配精确分步动图与零超纲精解。')"
                class="shrink-0 whitespace-nowrap px-3.5 py-2 rounded-xl text-xs border border-dashed border-[#cbd5d1] text-[#64748b] bg-white cursor-pointer"
              >
                🔒 其余 13 个压轴模型
              </button>
            </div>

            <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-4 sm:p-5 md:p-6 space-y-5 sm:space-y-6">
              <div class="flex flex-col sm:flex-row sm:items-start gap-2 pb-4 border-b border-[#edf0ec]">
                <span class="text-xs px-2.5 py-0.5 rounded-full bg-[#eef6f2] text-[#1f6f54] font-bold shrink-0 self-start">{{ curDemoModel.tag }}</span>
                <div class="text-sm text-[#141f1a] leading-loose flex-1 min-w-0" v-html="curDemoModel.problemHtml"></div>
              </div>
              <div class="onion-grid">
                <div class="space-y-4 min-w-0">
                  <div class="space-y-3">
                    <div class="rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] p-2.5 sm:p-4" v-html="curDemoSvg"></div>
                    <div class="flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 text-xs">
                      <button @click="demoStep = Math.max(0, demoStep - 1)" class="flex-1 sm:flex-none px-3.5 py-2 rounded-xl border border-[#e4e8e3] bg-white cursor-pointer shrink-0" :class="demoStep <= 0 ? 'opacity-40' : ''">← 上一层</button>
                      <span class="order-first w-full sm:order-none sm:w-auto text-center text-[#5a6b62] py-1 sm:py-0 rounded-lg bg-[#fafaf7] sm:bg-transparent border border-[#edf0ec] sm:border-0">正在拆解：<b class="text-[#1f6f54]">{{ curDemoModel.layers[demoStep].lv }}</b></span>
                      <button @click="demoStep = Math.min(3, demoStep + 1)" class="flex-1 sm:flex-none px-4 py-2 rounded-xl bg-[#1f6f54] text-white font-bold cursor-pointer shrink-0" :class="demoStep >= 3 ? 'opacity-40' : ''">剥开下一层 →</button>
                    </div>
                  </div>
                  <div class="p-4 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] space-y-2">
                    <div class="text-xs font-extrabold text-[#141f1a] flex items-center gap-1.5">
                      <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white text-[10px]">STEP 01</span>
                      <span>看题目 · 找条件</span>
                    </div>
                    <div class="space-y-1.5">
                      <div v-for="cond in curDemoModel.conditions" :key="cond.id" class="flex items-start gap-2 p-2.5 rounded-xl border text-xs" :class="cond.cls">
                        <span class="w-4.5 h-4.5 rounded-full text-white text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5 px-1.5" :class="cond.dot">{{ cond.id }}</span>
                        <div class="leading-relaxed"><b>条件 {{ cond.id }}：</b>{{ cond.text }}</div>
                      </div>
                    </div>
                  </div>
                </div>
                <div class="space-y-4 min-w-0">
                  <div class="space-y-2">
                    <div class="text-xs font-extrabold text-[#141f1a] flex items-center gap-1.5">
                      <span class="px-2 py-0.5 rounded bg-[#2563eb] text-white text-[10px]">STEP 02</span>
                      <span>条件生条件 · 点击任意一层联动动图</span>
                    </div>
                    <div
                      v-for="(ly, idx) in curDemoModel.layers"
                      :key="idx"
                      @click="demoStep = idx"
                      class="w-full text-left p-3.5 rounded-2xl border cursor-pointer transition space-y-1.5"
                      :class="idx === demoStep ? 'border-[#1f6f54] bg-[#eef6f2]' : 'border-[#e4e8e3] bg-[#fafaf7] hover:bg-white'"
                    >
                      <div class="flex flex-wrap items-center justify-between gap-1.5">
                        <div class="flex flex-wrap items-center gap-1.5">
                          <span class="text-xs font-bold" :class="idx === demoStep ? 'text-[#1f6f54]' : ''">{{ ly.lv }}</span>
                          <span v-for="f in ly.from" :key="f" class="px-1.5 py-0.5 rounded bg-white border border-[#d6e2dc] text-[#1f6f54] text-[10px] font-semibold">{{ f }}</span>
                        </div>
                        <button
                          v-if="ly.kp"
                          type="button"
                          @click.stop="openKpQuick(ly.kp)"
                          class="inline-flex items-center gap-1 px-2 py-0.5 rounded-lg bg-[#e6f6ee] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] font-bold text-[10.5px] transition cursor-pointer shrink-0"
                        >
                          <svg class="w-3.5 h-3.5 inline-block shrink-0" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 3.5A1.5 1.5 0 0 1 4 2h3.5v11.5H4a1.5 1.5 0 0 0-1.5 1V3.5Z"/><path d="M13.5 3.5A1.5 1.5 0 0 0 12 2H8.5v11.5H12a1.5 1.5 0 0 1 1.5 1V3.5Z"/></svg>
                          <span>{{ ly.kpLabel }} ↗</span>
                        </button>
                      </div>
                      <template v-if="idx === demoStep">
                        <div class="text-xs text-[#b91c1c] font-medium">{{ ly.stuck }}</div>
                        <div class="text-xs leading-relaxed math-rich" v-html="ly.solve"></div>
                      </template>
                      <div v-else class="text-xs text-[#5a6b62] leading-relaxed math-rich" v-html="ly.solve"></div>
                    </div>
                  </div>
                  <div class="p-3.5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] space-y-2">
                    <div class="text-xs font-extrabold text-[#141f1a] flex items-center gap-1.5">
                      <span class="px-2 py-0.5 rounded bg-purple-700 text-white text-[10px]">STEP 03</span>
                      <span>本题串联知识点（点击弹出图文精讲）</span>
                    </div>
                    <div class="flex flex-wrap gap-2">
                      <button
                        v-for="k in curDemoModel.kps"
                        :key="k.code"
                        type="button"
                        @click="openKpQuick(k.code)"
                        class="px-3 py-1.5 rounded-xl border border-[#1f6f54]/35 bg-[#eef6f2] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] text-xs font-bold transition cursor-pointer inline-flex items-center gap-1.5"
                      >
                        <svg class="w-3.5 h-3.5 inline-block shrink-0" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 3.5A1.5 1.5 0 0 1 4 2h3.5v11.5H4a1.5 1.5 0 0 0-1.5 1V3.5Z"/><path d="M13.5 3.5A1.5 1.5 0 0 0 12 2H8.5v11.5H12a1.5 1.5 0 0 1 1.5 1V3.5Z"/></svg>
                        <span class="font-mono">{{ k.code }}</span><span>{{ k.name }}</span><span class="opacity-75">→ 点我学</span>
                      </button>
                    </div>
                  </div>
                  <div class="grid sm:grid-cols-2 gap-3">
                    <div class="p-3.5 rounded-2xl bg-blue-50/55 border border-blue-200 text-xs leading-relaxed">
                      <div class="font-bold text-blue-900 mb-1 flex items-center gap-1.5"><span class="px-1.5 py-0.5 rounded bg-[#a61c3c] text-white text-[10px]">STEP 04</span><span>🔑 破题关键点</span></div>
                      <div class="text-[#1e293b]">{{ curDemoModel.keyPoint }}</div>
                    </div>
                    <div class="p-3.5 rounded-2xl bg-red-50/55 border border-red-200 text-xs leading-relaxed">
                      <div class="font-bold text-[#a61c3c] mb-1">⚠️ 高频易错点</div>
                      <div class="text-[#451a03]">{{ curDemoModel.pitfall }}</div>
                    </div>
                  </div>
                  <div class="p-3.5 rounded-2xl tips-paper space-y-1">
                    <div class="text-xs font-extrabold text-amber-900 flex items-center gap-1.5"><span class="px-2 py-0.5 rounded bg-amber-500 text-white text-[10px]">STEP 05</span><span>💬 学霸 Tips</span></div>
                    <div class="text-xs text-amber-950 leading-relaxed font-medium">{{ curDemoModel.tips }}</div>
                  </div>
                </div>
              </div>
              <div class="pt-4 border-t border-[#edf0ec] space-y-3">
                <div class="text-xs font-bold">听懂这道题后，马上用 2 道上海某区期末同题型模拟检验是否真掌握：</div>
                <div class="grid lg:grid-cols-2 gap-4">
                  <div v-for="(c, ci) in curDemoModel.checks" :key="ci" class="p-4 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] flex flex-col gap-3">
                    <div class="flex items-center justify-between gap-2"><span class="text-xs font-bold text-[#1f6f54]">同题型模拟检验 {{ ci + 1 }} / 2</span><span class="text-[11px] px-2 py-0.5 rounded bg-white border border-[#e4e8e3] text-[#5a6b62]">{{ c.src }}</span></div>
                    <div class="exam-paper text-xs">
                      <div v-if="c.svg" class="grid sm:grid-cols-[164px_minmax(0,1fr)] gap-3 items-center"><div v-html="c.svg"></div><div class="leading-relaxed math-rich" v-html="c.q"></div></div>
                      <div v-else class="leading-relaxed math-rich" v-html="c.q"></div>
                    </div>
                    <details class="text-xs"><summary class="cursor-pointer text-[#1f6f54] font-bold">展开【答案 / 分析 / 零超纲详解】</summary><div class="exam-sol space-y-1 text-xs math-rich"><div><span class="sol-tag">【答案】</span><b v-html="c.ans"></b></div><div><span class="sol-tag">【分析】</span><span v-html="c.analysis"></span></div><div><span class="sol-tag">【详解】</span><span v-html="c.detail"></span></div></div></details>
                    <div class="flex gap-2 mt-auto">
                      <button @click="toggleMark(demoMarks, curDemoModel.id + '-' + ci, 'ok')" class="flex-1 py-1.5 rounded-lg border text-xs cursor-pointer" :class="demoMarks[curDemoModel.id + '-' + ci] === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-bold' : 'bg-white border-[#e4e8e3]'">✓ 掌握了</button>
                      <button @click="toggleMark(demoMarks, curDemoModel.id + '-' + ci, 'no')" class="flex-1 py-1.5 rounded-lg border text-xs cursor-pointer" :class="demoMarks[curDemoModel.id + '-' + ci] === 'no' ? 'bg-red-600 text-white border-red-600 font-bold' : 'bg-white border-[#e4e8e3]'">✗ 再看一遍</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Tab 3.5: 可拖动动点实验室 -->
          <div v-else-if="demoTab === 'draglab'" class="space-y-4 sm:space-y-5">
            <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap gap-2 pb-1 sm:pb-0">
              <button
                @click="demoDragCode = 'M14'"
                class="shrink-0 whitespace-nowrap px-3.5 py-2 rounded-xl text-xs border cursor-pointer transition"
                :class="demoDragCode === 'M14' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold' : 'bg-white border-[#e4e8e3] hover:border-[#1f6f54]'"
              >
                ① 将军饮马（拖动河岸动点 P）
              </button>
              <button
                @click="demoDragCode = 'M15_rotate'"
                class="shrink-0 whitespace-nowrap px-3.5 py-2 rounded-xl text-xs border cursor-pointer transition"
                :class="demoDragCode === 'M15_rotate' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold' : 'bg-white border-[#e4e8e3] hover:border-[#1f6f54]'"
              >
                ② 旋转 90°（沿斜边拖点 E 看 F）
              </button>
              <button
                @click="demoDragCode = 'M15_fold'"
                class="shrink-0 whitespace-nowrap px-3.5 py-2 rounded-xl text-xs border cursor-pointer transition"
                :class="demoDragCode === 'M15_fold' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold' : 'bg-white border-[#e4e8e3] hover:border-[#1f6f54]'"
              >
                ③ 矩形翻折（0°→180° 演示）
              </button>
            </div>
            <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-3.5 sm:p-5 md:p-6">
              <InteractiveModelLab :model-code="demoDragCode" />
            </div>
          </div>

          <!-- Tab 4: 真实错题本（默认 M009 韦达实拍卡） -->
          <div v-else-if="demoTab === 'mistakes'" class="space-y-4 sm:space-y-5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex overflow-x-auto no-scrollbar sm:flex-wrap gap-2 w-full sm:w-auto pb-1 sm:pb-0">
                <button
                  v-for="(item, i) in mistakes"
                  :key="item.id"
                  @click="activeMistakeIdx = i"
                  class="shrink-0 whitespace-nowrap px-3.5 py-2 rounded-xl text-xs border cursor-pointer transition"
                  :class="i === activeMistakeIdx ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-bold' : 'bg-white border-[#e4e8e3] hover:border-[#1f6f54]'"
                >
                  {{ isCleared(item) ? '🏆 ' : '' }}{{ item.id }} · {{ item.kp }}
                </button>
              </div>
              <button @click="demoTab = 'print'" class="w-full sm:w-auto text-center px-3.5 py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] bg-white hover:bg-[#eef6f2] text-xs font-bold cursor-pointer">生成 A4 空白重做卷 →</button>
            </div>

            <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl p-4 sm:p-5 md:p-6 space-y-5">
              <div class="flex flex-wrap items-center gap-2 sm:gap-2.5 pb-3 border-b border-[#edf0ec]">
                <span class="px-2.5 py-0.5 rounded-lg bg-[#1d4ed8] text-white font-mono text-xs font-bold">{{ curDemoMistake.id }}</span>
                <b class="text-sm text-[#141f1a]">{{ curDemoMistake.qno }}</b>
                <span class="text-xs px-2.5 py-0.5 rounded-full bg-sky-50 text-sky-700 font-semibold">{{ curDemoMistake.kp }}</span>
                <span class="text-xs px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 font-medium">真实原卷实拍 · 已脱敏</span>
                <span class="sm:ml-auto text-xs font-bold px-2.5 py-1 rounded-full" :class="isCleared(curDemoMistake) ? 'bg-emerald-600 text-white' : 'bg-[#e8f3ee] text-[#1f6f54]'">
                  {{ isCleared(curDemoMistake) ? '🏆 已通关 3/3！' : `同考法检验 ${curDemoMistake.checks.filter(c => c.res === 'ok').length}/3` }}
                </span>
              </div>

              <div class="mistake-split">
                <div class="space-y-2 min-w-0">
                  <button @click="openZoom(curDemoMistake)" class="group block w-full text-left rounded-2xl overflow-hidden border border-[#dfd6bd] bg-[#fbf8f1] p-2 hover:border-[#1f6f54] transition cursor-zoom-in shadow-xs">
                    <img :src="curDemoMistake.photo" :alt="curDemoMistake.caption" class="w-full h-auto block rounded-xl" />
                    <div class="mt-2 flex items-center justify-between px-1 text-[11px] text-[#5a6b62]">
                      <span>真实手写原卷裁剪（不含姓名与学校）</span>
                      <span class="text-[#1f6f54] font-bold group-hover:underline">🔍 点击查看大图</span>
                    </div>
                  </button>
                </div>
                <div class="space-y-3 min-w-0 text-xs leading-relaxed">
                  <div class="flex flex-wrap items-center gap-3">
                    <span><span class="px-2 py-0.5 rounded bg-red-50 text-red-700 font-bold">孩子作答</span> {{ curDemoMistake.studentAns }}</span>
                    <span><span class="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-bold">正确答案</span> {{ curDemoMistake.correctAns }}</span>
                  </div>
                  <div class="pl-3 border-l-[3px] border-red-500 space-y-0.5"><div class="font-bold text-red-700">错在哪</div><div class="text-[#2b3831]">{{ curDemoMistake.wrong }}</div></div>
                  <div class="pl-3 border-l-[3px] border-amber-500 space-y-0.5"><div class="font-bold text-amber-800">为什么错</div><div class="text-[#2b3831]">{{ curDemoMistake.why }}</div></div>
                  <div class="pl-3 border-l-[3px] border-emerald-600 space-y-0.5"><div class="font-bold text-emerald-800">怎么改</div><div class="text-[#2b3831]">{{ curDemoMistake.fix }}</div></div>
                  <div class="pl-3 border-l-[3px] border-blue-600 space-y-0.5"><div class="font-bold text-blue-800">解题步骤</div><div class="text-[#2b3831]">{{ curDemoMistake.steps }}</div></div>
                </div>
              </div>

              <div class="pt-4 border-t border-[#edf0ec] space-y-3">
                <div class="text-xs font-bold text-[#141f1a]">检验 · 同考法 3 题（3 题全部点「做对了」，即自动通关并同步总览）：</div>
                <div class="grid md:grid-cols-3 gap-3.5">
                  <div v-for="c in curDemoMistake.checks" :key="c.id" class="p-4 rounded-2xl border border-[#e4e8e3] bg-[#fafaf7] flex flex-col gap-2.5">
                    <div class="text-[11px] font-bold text-[#1f6f54]">{{ c.tag }}</div>
                    <div class="text-xs leading-relaxed text-[#141f1a] font-serif">{{ c.stem }}</div>
                    <div v-if="c.opts" class="text-[11px] text-[#5a6b62] font-serif" v-html="c.opts"></div>
                    <details class="text-xs"><summary class="cursor-pointer text-[#5a6b62] hover:text-[#1f6f54]">核对答案</summary><div class="mt-1 font-bold text-emerald-700">{{ c.ans }}</div></details>
                    <div class="flex gap-1.5 pt-1 mt-auto">
                      <button @click="toggleMistakeCheck(c, 'ok')" class="flex-1 py-1.5 rounded-lg text-xs border cursor-pointer transition" :class="c.res === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-emerald-500'">做对了</button>
                      <button @click="toggleMistakeCheck(c, 'no')" class="flex-1 py-1.5 rounded-lg text-xs border cursor-pointer transition" :class="c.res === 'no' ? 'bg-red-600 text-white border-red-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-red-500'">又错了</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Tab 5: A4 重做卷 -->
          <div v-else class="fade-up space-y-4 sm:space-y-5">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 class="text-base font-extrabold m-0">护眼 A4 空白错题重做卷预览</h2>
                <div class="text-xs text-[#5a6b62] mt-0.5">{{ remainingMistakes > 0 ? `当前自动筛出 ${remainingMistakes} 张未通关错题的同考法检验题` : '🎉 所有体验错题均已通关！以下展示全部巩固复测卷样式' }}</div>
              </div>
              <button @click="printPage" class="w-full sm:w-auto text-center px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-bold cursor-pointer">浏览器直接打印体验</button>
            </div>
            <div class="bg-white border border-[#d6ddd8] rounded-2xl sm:rounded-3xl p-4 sm:p-6 md:p-8 shadow-sm space-y-5 sm:space-y-6 max-w-3xl mx-auto">
              <div class="flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#141f1a] pb-3">
                <div><div class="font-extrabold text-sm sm:text-base">上海八年级上数学 · 周末错题重做卷（A4 空白护眼版）</div><div class="text-xs text-[#5a6b62] mt-0.5">日期：__________ · 已自动隐藏原卷红笔、答案与解析，留足草稿区</div></div>
                <span class="text-xs px-2.5 py-1 rounded bg-[#fafaf7] border border-[#e4e8e3] shrink-0">第 1 页</span>
              </div>
              <div class="space-y-5 text-sm font-serif">
                <div v-for="(m, idx) in printMistakeList" :key="m.id" class="space-y-2">
                  <div><b>{{ idx + 1 }}. [{{ m.kp }}]</b> {{ m.checks[0].stem }}</div>
                  <div v-if="m.checks[0].opts" class="text-xs text-[#5a6b62]" v-html="m.checks[0].opts"></div>
                  <div class="h-16 border-b border-dashed border-[#cbd5d1]"></div>
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  </div>

  <!-- 通用弹窗（彻底锁定背景不穿透滚动） -->
  <div v-if="modalType" @click.self="modalType = ''" @wheel="onBackdropWheel" class="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-3 sm:p-4 modal-backdrop-lock">
    <div class="bg-white border border-[#e4e8e3] rounded-2xl sm:rounded-3xl max-w-lg w-full p-4 sm:p-6 shadow-2xl space-y-4 max-h-[88vh] overflow-y-auto modal-scroll-body fade-up">
      <div class="flex items-center justify-between border-b border-[#edf0ec] pb-3">
        <b class="text-sm sm:text-base">
          {{ modalType === 'download' ? (isMobileDevice ? '请使用 Windows 电脑下载客户端' : isMacDevice ? 'macOS 版本筹备中 · 预约优先通知' : '下载 Windows 客户端（免费体验版）') : modalType === 'buy' ? '登记内测与早鸟优先通知' : modalType === 'guide' ? '2 分钟配好 AI 拍照识题指南（BYOK）' : modalType === 'lock' ? '完整离线工作台专属内容' : '隐私与本地数据声明' }}
        </b>
        <button @click="modalType = ''" class="w-8 h-8 rounded-lg hover:bg-[#f2f6f3] text-lg cursor-pointer shrink-0">×</button>
      </div>

      <div v-if="modalType === 'lock'" class="space-y-3.5 text-xs leading-relaxed">
        <p class="text-[#5a6b62] m-0">{{ lockText }}</p>
        <div class="p-3.5 rounded-2xl bg-[#eef6f2] text-[#141f1a] space-y-1">
          <div class="font-bold text-[#1f6f54]">在线体验版已开放精选核心必考：</div>
          <div>· 4 大全新必考精讲（21.5 判别式 / 22.1 斜边中线 / 20.7 根式化简 / 22.8 等腰等边）</div>
          <div>· 3 道五步剥洋葱精讲 + 2 张真实实拍错题卡</div>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          <button @click="modalType = ''" class="py-2.5 rounded-xl border border-[#e4e8e3] font-semibold cursor-pointer">继续在线体验</button>
          <button @click="exitDemo('pricing')" class="py-2.5 rounded-xl bg-[#1f6f54] text-white font-bold cursor-pointer">了解桌面完整版 →</button>
        </div>
      </div>

      <div v-else-if="modalType === 'download'" class="space-y-3.5 text-xs leading-relaxed">
        <!-- 手机 / 平板设备自动识别：拦截无意义的手机端 .zip 下载，明确引导回 Windows 电脑打开 -->
        <template v-if="isMobileDevice">
          <div class="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-amber-950 space-y-1.5">
            <div class="font-bold text-sm text-amber-900">📱 检测到您正在手机 / 平板端浏览</div>
            <div>学径离线客户端为 <b>Windows 电脑端程序（LearnBox.exe）</b>，手机端无法直接安装运行，因此已为您拦截下载以免白耗流量。</div>
          </div>
          <div class="p-3.5 rounded-2xl bg-[#eef6f2] text-[#141f1a] space-y-1.5">
            <div class="font-bold text-[#1f6f54]">如何获取电脑版（2 步搞定）：</div>
            <div>1. 点下方按钮复制官网网址 <code class="px-1.5 py-0.5 rounded bg-white text-[#1f6f54] font-mono">k12.learnbox.cc</code>，发到电脑微信（如「文件传输助手」）。</div>
            <div>2. 回到 <b>Windows 10/11 电脑</b>打开该网址，即可一键下载约 36.6 MB 绿色便携版（含八上五科资料包），解压双击即用。</div>
          </div>
          <div class="grid grid-cols-1 gap-2.5 pt-1">
            <button
              @click="copySiteLinkForPc"
              class="py-3 rounded-xl bg-[#1f6f54] text-white font-bold text-center hover:bg-[#175741] shadow-sm transition cursor-pointer"
            >
              {{ copiedDownloadUrl ? '✓ 已复制 https://k12.learnbox.cc，发到电脑打开即可' : '📋 复制网址发到电脑下载（k12.learnbox.cc）' }}
            </button>
            <button
              @click="enterDemo('overview')"
              class="py-2.5 rounded-xl border border-[#1f6f54] text-[#1f6f54] font-semibold cursor-pointer hover:bg-[#eef6f2] transition"
            >
              先在手机在线体验工作台 →
            </button>
          </div>
        </template>

        <!-- macOS 电脑自动识别：友好提示 macOS 版开发中 + 一键预约，保留 Windows 下载兜底 -->
        <template v-else-if="isMacDevice">
          <div class="p-3.5 rounded-2xl bg-sky-50 border border-sky-200 text-sky-950 space-y-1.5">
            <div class="font-bold text-sm text-sky-900">💻 检测到您正在使用 macOS（Mac 电脑）</div>
            <div>当前免费体验安装包为 <b>Windows 64 位绿色便携版（LearnBox.exe）</b>，暂无法在 Mac 上直接双击运行。</div>
          </div>
          <div class="p-3.5 rounded-2xl bg-[#eef6f2] text-[#141f1a] space-y-1.5">
            <div class="font-bold text-[#1f6f54]">两个立刻可用的选择：</div>
            <div>1. <b>马上在 Mac 浏览器里在线体验</b>：无需安装任何软件，直接完整操作考点精讲、剥洋葱动图与可拖动几何实验。</div>
            <div>2. <b>登记 macOS 原生版预约</b>：支持 Apple Silicon（M1~M4）与 Intel Mac，留下邮箱或微信号，上线第一时间发给您！</div>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-1">
            <button
              @click="enterDemo('overview')"
              class="py-2.5 rounded-xl border border-[#1f6f54] text-[#1f6f54] font-semibold cursor-pointer hover:bg-[#eef6f2] transition"
            >
              先在线体验工作台
            </button>
            <button
              @click="openWaitlistModal('macos')"
              class="py-2.5 rounded-xl bg-[#1f6f54] text-white font-bold text-center hover:bg-[#175741] shadow-sm transition cursor-pointer"
            >
              🔔 预约 macOS 版优先通知 →
            </button>
          </div>
          <div class="text-center pt-1">
            <a :href="DOWNLOAD_URL" download class="text-[11px] text-[#5a6b62] hover:text-[#1f6f54] underline underline-offset-2">
              家里另有一台 Windows 电脑？点此仍可下载 Windows 绿色版
            </a>
          </div>
        </template>

        <!-- Windows 电脑端正常下载 + SmartScreen 蓝框放行红圈指引图 -->
        <template v-else>
          <div class="p-3.5 rounded-2xl bg-[#eef6f2] text-[#1f6f54] font-semibold space-y-1">
            <div>Windows 10/11 64 位绿色便携版（解压双击 LearnBox.exe，免安装免配环境）</div>
            <div class="text-[11px] font-normal text-[#2b4d3f]">免费版即开放五科各 4 大必考考点与 A4 空白重做卷打印；激活完整版一码解锁上海八上五科（数/物/化/英/语）共 115 考点与 64 套互动工坊。</div>
          </div>
          <div class="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-amber-950 space-y-2.5">
            <div>
              <b>首次运行放行指引：</b>独立开发者早期版本未购买商业签名，首次双击如遇 Windows 蓝色保护框，按图 <b>① 点「更多信息」→ ② 点「仍要运行」</b> 即可放心打开；所有错题与进度仅存解压目录 <code class="px-1 rounded bg-white">user_data/</code>。
            </div>
            <!-- 高保真 SmartScreen 放行 2 步示意图 -->
            <div class="grid grid-cols-2 gap-2">
              <div class="rounded-xl bg-[#0067b8] text-white p-2.5 space-y-1.5 text-[10px] shadow-xs">
                <div class="font-bold text-[10.5px]">Windows 已保护你的电脑</div>
                <div class="text-white/80 leading-tight">Microsoft Defender SmartScreen 阻止了未知应用启动。</div>
                <div class="pt-0.5">
                  <span class="inline-block underline underline-offset-2 font-bold px-1.5 py-0.5 rounded ring-2 ring-amber-300 bg-white/15">① 点击「更多信息」</span>
                </div>
                <div class="flex justify-end pt-1">
                  <span class="px-2 py-0.5 bg-white/20 rounded text-[9.5px]">不运行</span>
                </div>
              </div>
              <div class="rounded-xl bg-[#0067b8] text-white p-2.5 space-y-1.5 text-[10px] shadow-xs">
                <div class="font-bold text-[10.5px]">应用：LearnBox.exe</div>
                <div class="text-white/80 leading-tight">发布者：未知发布者（独立开发者绿色免安装版）</div>
                <div class="flex items-center justify-end gap-1.5 pt-2">
                  <span class="px-2 py-0.5 bg-white text-[#005a9e] font-bold rounded ring-2 ring-amber-300">② 点「仍要运行」</span>
                  <span class="px-1.5 py-0.5 bg-white/20 rounded text-[9.5px]">不运行</span>
                </div>
              </div>
            </div>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-1">
            <button
              @click="enterDemo('overview')"
              class="py-2.5 rounded-xl border border-[#1f6f54] text-[#1f6f54] font-semibold cursor-pointer hover:bg-[#eef6f2] transition"
            >
              先在线体验工作台
            </button>
            <a
              :href="DOWNLOAD_URL"
              download
              class="py-2.5 rounded-xl bg-[#1f6f54] text-white font-bold text-center hover:bg-[#175741] shadow-sm transition"
            >
              ⬇ 直接下载绿色版
            </a>
          </div>
        </template>
      </div>

      <div v-else-if="modalType === 'buy'" class="space-y-3.5 text-xs leading-relaxed">
        <p class="text-[#5a6b62] m-0">
          当前处于首批内测阶段，留下您的<b>微信号或常用邮箱</b>，我们将按您的需求优先发送内测激活码或上线通知：
        </p>
        <div v-if="!buySubmitted" class="space-y-3">
          <div>
            <label class="block text-[11px] font-bold text-[#141f1a] mb-1.5">您现在最需要哪一项？</label>
            <div class="space-y-1.5">
              <label class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer transition" :class="buyIntent === 'beta_8a' ? 'border-[#1f6f54] bg-[#eef6f2]' : 'border-[#dce2dd] bg-[#fafaf7]'">
                <input type="radio" v-model="buyIntent" value="beta_8a" @change="selectBuyIntent('beta_8a')" class="mt-0.5 accent-[#1f6f54]" />
                <span><b class="text-[#141f1a]">申请「上海八上五科」首批内测激活码</b>：解锁数/物/化/英/语共 115 考点与 64 套互动专题，Windows 电脑立即可用</span>
              </label>
              <label class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer transition" :class="buyIntent === 'other_grade' ? 'border-[#1f6f54] bg-[#eef6f2]' : 'border-[#dce2dd] bg-[#fafaf7]'">
                <input type="radio" v-model="buyIntent" value="other_grade" @change="selectBuyIntent('other_grade')" class="mt-0.5 accent-[#1f6f54]" />
                <span><b class="text-[#141f1a]">预约其他年级上线通知</b>：家里是八下 / 六七 / 九年级，上线时第一时间通知我</span>
              </label>
              <label class="flex items-start gap-2 p-2.5 rounded-xl border cursor-pointer transition" :class="buyIntent === 'wait_mac' ? 'border-[#1f6f54] bg-[#eef6f2]' : 'border-[#dce2dd] bg-[#fafaf7]'">
                <input type="radio" v-model="buyIntent" value="wait_mac" @change="selectBuyIntent('wait_mac')" class="mt-0.5 accent-[#1f6f54]" />
                <span><b class="text-[#141f1a]">预约 Mac 电脑版上线通知</b>：家里主要用 Mac，macOS 版本就绪后第一时间通知我</span>
              </label>
            </div>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-[#141f1a] mb-1">微信号或邮箱（用于发送内测激活码 / 上线通知）*</label>
            <input
              v-model="buyEmail"
              type="text"
              placeholder="例如 wxid / 微信号 或 name@example.com"
              class="w-full px-3 py-2.5 rounded-xl border border-[#dce2dd] bg-[#fafaf7] focus:outline-none focus:border-[#1f6f54]"
            />
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div>
              <label class="block text-[11px] font-bold text-[#141f1a] mb-1">孩子所在年级</label>
              <select v-model="buyGrade" class="w-full px-3 py-2.5 rounded-xl border border-[#dce2dd] bg-[#fafaf7]">
                <option value="8a">上海八年级上（已上线）</option>
                <option value="8b">上海八年级下（开发中）</option>
                <option value="6-7">上海六 / 七年级</option>
                <option value="9">上海九年级中考冲刺</option>
                <option value="primary">小学阶段（三~五年级）</option>
              </select>
            </div>
            <div>
              <label class="block text-[11px] font-bold text-[#141f1a] mb-1">家里主要电脑系统</label>
              <select v-model="buyPlatform" class="w-full px-3 py-2.5 rounded-xl border border-[#dce2dd] bg-[#fafaf7]">
                <option value="windows">Windows 电脑（可立即用）</option>
                <option value="macos">Mac 电脑（预约 macOS 版）</option>
                <option value="mobile">手机 / iPad（家里有电脑）</option>
              </select>
            </div>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-[#141f1a] mb-1">最希望优先上的学科或功能（选填）</label>
            <input
              v-model="buyNote"
              type="text"
              placeholder="例如：八下一次函数、八上物理光路图解…"
              class="w-full px-3 py-2 rounded-xl border border-[#dce2dd] bg-[#fafaf7] focus:outline-none focus:border-[#1f6f54]"
            />
          </div>
          <div v-if="buyError" class="p-2.5 rounded-xl bg-red-50 border border-red-200 text-red-700">{{ buyError }}</div>
          <button
            @click="submitBuy"
            :disabled="buySubmitting"
            class="w-full py-2.5 rounded-xl bg-[#1f6f54] hover:bg-[#175741] text-white font-bold cursor-pointer disabled:opacity-60 transition"
          >
            {{ buySubmitting ? '正在安全登记…' : buyIntent === 'beta_8a' ? '确认申请八上首批内测名额 →' : buyIntent === 'wait_mac' ? '确认预约 Mac 版上线通知 →' : '确认预约新年级上线通知 →' }}
          </button>
          <div class="text-[11px] text-[#7a8b82] text-center">仅用于发放内测体验码与版本上新通知，绝不外泄或发送垃圾广告</div>
        </div>
        <div v-else class="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-950 space-y-2">
          <div class="font-bold text-sm text-emerald-800">
            {{ buyAlreadyExists ? '✅ 已为您更新登记信息！' : '✅ 登记成功，已加入首批优先名单！' }}
          </div>
          <div>登记联系方式：<b>{{ buyEmail }}</b></div>
          <div class="text-[#3a4a42]">
            {{ buyIntent === 'wait_mac' ? '我们已记录您的 macOS 需求，Mac 原生公证版上线后将第一时间通知您。' : buyIntent === 'beta_8a' ? '我们已收到您的「上海八上」内测申请，将尽快通过微信或邮箱发送首批内测体验码与上手指引。' : '我们已记录您关注的年级需求，对应年级上线时将第一时间发送直链与早鸟权益。' }}
          </div>
        </div>
      </div>

      <div v-else-if="modalType === 'guide'" class="space-y-3.5 text-xs leading-relaxed text-[#3a4a42]">
        <div class="p-3 rounded-xl bg-[#eef6f2] text-[#1f6f54] font-semibold">
          💡 复习 35 个考点、16 个压轴模型、刷真题与打 A4 卷 <b>100% 离线免 API Key</b>；只有「手机拍照自动识卷」才需要配一次 AI 接口（拍一页试卷约几分钱，一学期不到 ¥5，软件零抽成）。
        </div>

        <!-- 厂商保姆步骤切换 -->
        <div class="flex flex-wrap gap-1.5">
          <button
            @click="guideProvider = 'dashscope'"
            class="px-3 py-1.5 rounded-lg border font-semibold cursor-pointer transition"
            :class="guideProvider === 'dashscope' ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dce2dd]'"
          >
            推荐① 阿里云百炼（通义千问 VL）
          </button>
          <button
            @click="guideProvider = 'siliconflow'"
            class="px-3 py-1.5 rounded-lg border font-semibold cursor-pointer transition"
            :class="guideProvider === 'siliconflow' ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dce2dd]'"
          >
            推荐② 硅基流动
          </button>
          <button
            @click="guideProvider = 'local'"
            class="px-3 py-1.5 rounded-lg border font-semibold cursor-pointer transition"
            :class="guideProvider === 'local' ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dce2dd]'"
          >
            进阶③ 自建本地模型
          </button>
        </div>

        <div v-if="guideProvider === 'dashscope'" class="space-y-2.5 p-3.5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3]">
          <div class="font-bold text-[#141f1a]">阿里云百炼 3 步配置（新账号自带免费额度，识数学公式最稳）：</div>
          <div class="space-y-2">
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 1 步</span>浏览器打开 <b>bailian.console.aliyun.com</b>（支付宝/淘宝扫码登录）→ 右上角「API-KEY 管理」→ 点「创建新的 API-KEY」并复制（以 <code class="px-1 bg-white rounded">sk-</code> 开头）。</div>
            <div class="space-y-1">
              <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 2 步</span>打开 LearnBox 桌面端 → 左侧「⚙ 家长与 API」→ 直接点快捷模板「<b>阿里云百炼（通义）</b>」，自动填入：</div>
              <div class="flex items-center justify-between gap-2 px-2.5 py-1.5 rounded-lg bg-white border border-[#dfe6e1] font-mono text-[11px]">
                <span class="truncate">https://dashscope.aliyuncs.com/compatible-mode/v1</span>
                <button @click="copyApiBaseUrl('https://dashscope.aliyuncs.com/compatible-mode/v1')" class="shrink-0 text-[#1f6f54] font-sans font-bold cursor-pointer">
                  {{ copiedApiUrl === 'https://dashscope.aliyuncs.com/compatible-mode/v1' ? '✓ 已复制' : '复制' }}
                </button>
              </div>
              <div class="text-[11px] text-[#5a6b62]">识图模型推荐：<code class="px-1 bg-white rounded">qwen-vl-max</code> · 文本模型：<code class="px-1 bg-white rounded">qwen-max</code></div>
            </div>
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 3 步</span>粘贴您的 API Key → 点「保存配置」→ 点「测试识图模型连通性」，变绿即可开始手机扫码拍卷！</div>
          </div>
        </div>

        <div v-else-if="guideProvider === 'siliconflow'" class="space-y-2.5 p-3.5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3]">
          <div class="font-bold text-[#141f1a]">硅基流动 3 步配置（支持微信注册，多家开源视觉模型可选）：</div>
          <div class="space-y-2">
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 1 步</span>访问 <b>cloud.siliconflow.cn</b> 注册登录 → 左侧「API 密钥」→「新建 API 密钥」并复制。</div>
            <div class="space-y-1">
              <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 2 步</span>在 LearnBox「⚙ 家长与 API」中填入 Base URL：</div>
              <div class="flex items-center justify-between gap-2 px-2.5 py-1.5 rounded-lg bg-white border border-[#dfe6e1] font-mono text-[11px]">
                <span class="truncate">https://api.siliconflow.cn/v1</span>
                <button @click="copyApiBaseUrl('https://api.siliconflow.cn/v1')" class="shrink-0 text-[#1f6f54] font-sans font-bold cursor-pointer">
                  {{ copiedApiUrl === 'https://api.siliconflow.cn/v1' ? '✓ 已复制' : '复制' }}
                </button>
              </div>
              <div class="text-[11px] text-[#5a6b62]">识图模型推荐：<code class="px-1 bg-white rounded">Qwen/Qwen2.5-VL-72B-Instruct</code></div>
            </div>
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 3 步</span>粘贴密钥后点「🔍 拉取模型」一键点选 →「保存配置」→「测试识图模型连通性」。</div>
          </div>
        </div>

        <div v-else class="space-y-2.5 p-3.5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3]">
          <div class="font-bold text-[#141f1a]">自建 Ollama / vLLM / 局域网视觉模型（0 费用纯内网）：</div>
          <div class="space-y-2">
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 1 步</span>确认您的本地推理服务已开启 OpenAI 兼容接口（如 <code class="px-1 bg-white rounded">http://127.0.0.1:8000/v1</code>）。</div>
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 2 步</span>在 LearnBox「⚙ 家长与 API」点「本地 Qwen / vLLM」模板，填入地址与密钥（无鉴权填 <code class="px-1 bg-white rounded">sk-local</code>），点「🔍 拉取模型」自动识别模型名。</div>
            <div><span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold mr-1">第 3 步</span>点击「保存配置」→「测试识图模型连通性」即可完全零费用内网识卷。</div>
          </div>
        </div>
      </div>

      <div v-else class="space-y-2.5 text-xs leading-relaxed text-[#3a4a42]">
        <p>1. <b>本地数据主权</b>：所有试卷照片与错题记录只存自家电脑 <code class="px-1 bg-[#f4f6f4] rounded">user_data/</code> 目录，绝不上传至学径服务器。</p>
        <p>2. <b>BYOK 密钥安全</b>：第三方模型 API Key 本机 AES-256-GCM 加密存储。</p>
        <p>3. <b>实拍错题脱敏</b>：本站展示的实拍错题裁剪图已彻底隐去姓名与学校信息。</p>
      </div>
    </div>
  </div>

  <!-- 原卷实拍图全屏放大 Lightbox -->
  <div v-if="lightbox.open" @click="lightbox.open = false" @wheel="onBackdropWheel" class="fixed inset-0 z-50 bg-black/82 flex flex-col items-center justify-center p-4 cursor-zoom-out modal-backdrop-lock">
    <div class="max-w-5xl w-full bg-white rounded-2xl p-3 shadow-2xl space-y-2 cursor-default" @click.stop>
      <div class="flex items-center justify-between px-2">
        <span class="text-xs font-bold text-[#141f1a]">{{ lightbox.caption }}</span>
        <button @click="lightbox.open = false" class="px-2.5 py-1 rounded-lg bg-[#f2f6f3] hover:bg-[#e2eae5] text-xs font-bold cursor-pointer">关闭 ×</button>
      </div>
      <div class="overflow-auto max-h-[78vh] rounded-xl border border-[#e4e8e3] bg-[#fbf8f1] p-2 modal-scroll-body">
        <img :src="lightbox.src" alt="真实原卷裁剪放大图" class="w-full h-auto block rounded-lg" />
      </div>
    </div>
  </div>

  <!-- 五步剥洋葱 · 知识点图文作图痕迹速查弹层（顶底固定 + 独立滚动不穿透） -->
  <div
    v-if="activeKpQuick"
    @click.self="closeKpQuick"
    @wheel="onBackdropWheel"
    class="fixed inset-0 z-50 bg-black/55 backdrop-blur-xs flex items-center justify-center p-3 sm:p-4 modal-backdrop-lock"
  >
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl max-w-2xl w-full max-h-[88vh] flex flex-col overflow-hidden fade-up">
      <div class="px-4 py-3 sm:px-5 sm:py-3.5 border-b border-[#edf0ec] flex items-center justify-between gap-2 sm:gap-3 bg-white shrink-0">
        <div class="flex items-center gap-2 min-w-0">
          <span class="px-2 py-0.5 rounded-md bg-[#1f6f54] text-white font-mono text-xs font-bold shrink-0">{{ activeKpQuick.code }}</span>
          <b class="text-sm sm:text-base text-[#141f1a] truncate">{{ activeKpQuick.name }}</b>
          <span v-if="activeKpQuick.chapter" class="hidden sm:inline text-xs text-[#5a6b62] shrink-0">· {{ activeKpQuick.chapter }}</span>
        </div>
        <button @click="closeKpQuick" aria-label="关闭" class="w-8 h-8 rounded-lg hover:bg-[#eef6f2] text-lg text-[#5a6b62] hover:text-[#141f1a] cursor-pointer shrink-0">×</button>
      </div>

      <div ref="kpScrollBody" class="p-4 sm:p-5 space-y-3.5 overflow-y-auto modal-scroll-body flex-1">
        <div class="p-3.5 rounded-xl bg-[#eef6f2] border border-[#cde3d7] text-xs space-y-1">
          <div class="font-bold text-[#1f6f54]">💡 一句话讲透（学径考点精讲直达）</div>
          <div class="text-[#141f1a] math-rich" v-html="activeKpQuick.one"></div>
        </div>

        <div v-if="activeKpQuick.svg" class="p-3 sm:p-3.5 rounded-xl bg-white border border-[#dfe6e1] space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-1.5 text-xs">
            <span class="font-bold text-[#141f1a]">📐 图形与作图痕迹精讲（图文对照看懂）</span>
            <span class="text-[10.5px] px-2 py-0.5 rounded-full bg-[#eef6f2] text-[#1f6f54] font-semibold">含辅助线 / 尺规痕迹</span>
          </div>
          <div v-html="activeKpQuick.svg"></div>
          <div v-if="activeKpQuick.caption" class="text-[11.5px] text-[#3a4a42] leading-relaxed bg-[#fafaf7] border border-[#edf0ec] rounded-lg px-3 py-2 math-rich" v-html="activeKpQuick.caption"></div>
        </div>

        <div class="p-3.5 rounded-xl bg-[#fafaf7] border border-[#e4e8e3] text-xs space-y-1">
          <div class="font-bold text-[#141f1a]">📚 核心定理与要点</div>
          <div class="text-[#3a4a42] math-rich" v-html="activeKpQuick.rule"></div>
        </div>

        <div class="p-3 rounded-xl bg-red-50/70 border border-red-200 text-xs text-red-900">
          <div class="font-bold text-red-800 mb-0.5">⚠️ 本考点高频易错坑</div>
          <div class="math-rich" v-html="activeKpQuick.pit"></div>
        </div>
      </div>

      <div class="px-4 sm:px-5 py-3 border-t border-[#edf0ec] bg-[#fafaf7] text-[11px] text-[#5a6b62] flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 sm:gap-3 shrink-0">
        <span>点击工作台任意知识点可直达 8 块精讲 + 同类真题演练</span>
        <button @click="closeKpQuick" class="w-full sm:w-auto text-center px-3.5 py-2 sm:py-1.5 rounded-lg bg-[#1f6f54] hover:bg-[#175741] text-white font-semibold cursor-pointer shrink-0">懂了，继续剥洋葱</button>
      </div>
    </div>
  </div>
</template>
