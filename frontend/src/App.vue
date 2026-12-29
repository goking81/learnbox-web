<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { api } from './api'
import OverviewView from './components/OverviewView.vue'
import HandbookView from './components/HandbookView.vue'
import ModelsView from './components/ModelsView.vue'
import PracticeView from './components/PracticeView.vue'
import MistakesView from './components/MistakesView.vue'
import SettingsView from './components/SettingsView.vue'
import UploadModal from './components/UploadModal.vue'
import LicenseModal from './components/LicenseModal.vue'
import UpdateModal from './components/UpdateModal.vue'
import WeeklyReportModal from './components/WeeklyReportModal.vue'
import TabletConnectModal from './components/TabletConnectModal.vue'
import CloudLoginView from './components/CloudLoginView.vue'

const cloudReady = ref(false)
const cloudMode = ref(false)
const cloudAuthenticated = ref(true)
const cloudSpace = ref(null)

const boot = ref(null)
const bootLoading = ref(false)
const bootError = ref('')
let bootSeq = 0
const studentId = ref(null)
const subject = ref('数学')
try {
  const savedSub = localStorage.getItem('lb_subject')
  if (savedSub === '物理' || savedSub === '数学' || savedSub === '化学' || savedSub === '英语' || savedSub === '语文') subject.value = savedSub
} catch {}
const page = ref('overview')
const targetKp = ref('')
const targetMistakeKp = ref('')
const targetMistakeId = ref('')
const practiceKp = ref('')
const globalSearch = ref('')
const practiceQuery = ref('')
const zoomUrl = ref('')
const uploadOpen = ref(false)
const licenseOpen = ref(false)
const updateOpen = ref(false)
const reportOpen = ref(false)
const tabletOpen = ref(false)
const updateInfo = ref(null)
const updateBannerDismissed = ref(false)
const licenseVersion = ref(0)
const mistakesRef = ref(null)
const navCollapsed = ref(false)
try {
  const savedCol = localStorage.getItem('lb_nav_collapsed')
  if (savedCol === '1' || savedCol === '0') {
    navCollapsed.value = savedCol === '1'
  } else if (typeof window !== 'undefined' && window.innerWidth >= 768 && window.innerWidth <= 1120) {
    // iPad 竖屏（768px）与横屏（1024px）首次打开自动收起侧栏，把最大视野留给题目与真卷
    navCollapsed.value = true
  }
} catch {}

function toggleNavCollapsed() {
  navCollapsed.value = !navCollapsed.value
  try {
    localStorage.setItem('lb_nav_collapsed', navCollapsed.value ? '1' : '0')
  } catch {}
  // 通知手绘真卷等需要测量宽度的组件重算箭头位置
  setTimeout(() => window.dispatchEvent(new Event('resize')), 220)
}

const hasPendingUpdate = computed(() => {
  const u = updateInfo.value
  if (!u || !u.online) return false
  return !!(u.app_update_available || (u.pack_updates && u.pack_updates.length))
})

const curStudent = computed(() => boot.value?.current_student || { id: 1, name: '大宝', avatar: '👧', region: '上海', textbook: '沪教版', grade_term: '八年级上', curriculum_key: 'sh-hujiao-8a' })

const navItems = computed(() => {
  const s = boot.value?.stats || {}
  const isPhy = subject.value === '物理'
  const isChem = subject.value === '化学'
  const isEng = subject.value === '英语'
  const isCn = subject.value === '语文'
  const modIc = isCn ? '📜' : (isEng ? '✍️' : (isChem ? '🧪' : (isPhy ? '🔬' : '📐')))
  const modName = isCn ? '专题与写作' : (isEng ? '专项与作文' : (isChem ? '实验与装置' : (isPhy ? '实验与压轴' : '压轴模型图解')))
  const modUnit = (isCn || isEng) ? '工坊' : ((isPhy || isChem) ? '专项' : '模型')
  return [
    { id: 'overview', ic: '🧭', name: '复习总览', badge: '' },
    { id: 'handbook', ic: '📖', name: '知识点精讲', badge: s.kp_total ? `${s.kp_total}考点` : '' },
    { id: 'models',   ic: modIc, name: modName, badge: s.model_total ? `${s.model_total}${modUnit}` : '' },
    { id: 'practice', ic: '📝', name: '历年真题库', badge: s.question_total ? `${s.question_total}题` : '' },
    { id: 'mistakes', ic: '🎯', name: '错题攻克', badge: s.mistake_pending ? `${s.mistake_pending}待通` : '' },
    { id: 'settings', ic: '⚙', name: '家长与 API', badge: boot.value?.ai_status?.configured ? '已配' : '待配' },
  ]
})

const SUBJECT_ORDER = ['语文', '数学', '英语', '物理', '化学']
function nextSubjectInCycle() {
  const idx = SUBJECT_ORDER.indexOf(subject.value)
  return SUBJECT_ORDER[(idx + 1) % SUBJECT_ORDER.length]
}

async function loadBoot(sid = studentId.value, sub = subject.value) {
  const seq = ++bootSeq
  bootLoading.value = true
  bootError.value = ''
  try {
    const res = await api.bootstrap(sid, sub)
    if (seq !== bootSeq) return
    boot.value = res
    studentId.value = res.current_student.id
  } catch (err) {
    if (seq !== bootSeq) return
    bootError.value = err?.message || `加载${sub}学习总览失败，请点击重试`
  } finally {
    if (seq === bootSeq) bootLoading.value = false
  }
}

async function switchSubject(nextSub) {
  if (!SUBJECT_ORDER.includes(nextSub)) return
  if (subject.value === nextSub && boot.value?.current_subject === nextSub && !bootError.value) return
  subject.value = nextSub
  try {
    localStorage.setItem('lb_subject', nextSub)
  } catch {}
  targetKp.value = ''
  targetMistakeKp.value = ''
  targetMistakeId.value = ''
  practiceKp.value = ''
  practiceQuery.value = ''
  await loadBoot(studentId.value, nextSub)
}

function toggleStudent() {
  if ((boot.value?.students?.length || 0) <= 1) return
  const list = boot.value.students
  const idx = list.findIndex((s) => s.id === studentId.value)
  const next = list[(idx + 1) % list.length]
  loadBoot(next.id)
  page.value = 'overview'
}

function switchStudent(id) {
  loadBoot(id)
  page.value = 'overview'
}

function jumpKp(kp) {
  targetKp.value = kp
  page.value = 'handbook'
}

function jumpMistake(kp = '', mistakeId = '') {
  targetMistakeKp.value = kp || ''
  targetMistakeId.value = mistakeId || ''
  page.value = 'mistakes'
}

function selectNav(id) {
  if (id === 'mistakes') {
    targetMistakeKp.value = ''
    targetMistakeId.value = ''
  }
  page.value = id
  // 若之前切科遇到弱网导致 boot 数据未同步到当前学科，切回总览或任意页时自动补拉
  if (!bootLoading.value && (!boot.value || (boot.value.current_subject && boot.value.current_subject !== subject.value))) {
    loadBoot(studentId.value, subject.value)
  }
}

function goPracticeKp(kp) {
  practiceKp.value = kp
  page.value = 'practice'
}

function onGlobalSearch() {
  const kw = globalSearch.value.trim()
  if (!kw) return
  practiceKp.value = ''
  practiceQuery.value = kw
  page.value = 'practice'
}

async function onLicenseUpdated() {
  await loadBoot()
  licenseVersion.value += 1
}

function onUploadDone() {
  loadBoot()
  page.value = 'mistakes'
  mistakesRef.value?.reload?.()
}

function openUpdateFromLicense(info) {
  licenseOpen.value = false
  updateInfo.value = info
  updateOpen.value = true
}

function dismissUpdate(ver) {
  updateOpen.value = false
  updateBannerDismissed.value = true
  try {
    if (ver) sessionStorage.setItem('lbx_dismiss_ver', String(ver))
  } catch {}
}

async function silentCheckUpdateOnStartup() {
  try {
    const res = await api.checkUpdate()
    if (res?.online && (res.app_update_available || (res.pack_updates || []).length)) {
      const dismissed = sessionStorage.getItem('lbx_dismiss_ver') || ''
      updateInfo.value = res
      if (dismissed && dismissed === String(res.latest_app_version || '')) {
        updateBannerDismissed.value = true
      }
    }
  } catch {
    // 离线或弱网静默忽略，绝不打扰学习
  }
}

function onGlobalKeydown(e) {
  if (e.key === 'Escape' && zoomUrl.value) {
    zoomUrl.value = ''
  }
}

async function onCloudLoggedIn(space) {
  cloudSpace.value = space
  cloudAuthenticated.value = true
  await loadBoot(null, subject.value)
}

async function doCloudLogout() {
  if (!window.confirm('确认退出当前家庭专属空间？（退出后重新输入口令即可回来，所有错题与记录 100% 保留）')) {
    return
  }
  try {
    await api.cloudLogout()
  } catch {}
  boot.value = null
  cloudSpace.value = null
  cloudAuthenticated.value = false
}

function onCloudAuthRequired() {
  if (cloudMode.value) {
    cloudAuthenticated.value = false
    boot.value = null
  }
}

onMounted(async () => {
  window.addEventListener('keydown', onGlobalKeydown)
  window.addEventListener('lbx-cloud-auth-required', onCloudAuthRequired)
  const sp = new URLSearchParams(window.location.search)
  const qStu = parseInt(sp.get('student') || '', 10)
  const qSub = sp.get('subject')
  const qQrToken = (sp.get('qt') || '').trim()
  if (qSub === '物理' || qSub === '数学' || qSub === '化学' || qSub === '英语' || qSub === '语文') {
    subject.value = qSub
    try { localStorage.setItem('lb_subject', qSub) } catch {}
  }
  try {
    const cs = await api.cloudStatus()
    cloudMode.value = !!cs.cloud_mode
    cloudAuthenticated.value = !!cs.authenticated
    cloudSpace.value = cs.space || null
    if (cloudMode.value && !cloudAuthenticated.value && qQrToken) {
      try {
        const qrRes = await api.cloudQrLogin(qQrToken)
        if (qrRes?.ok) {
          cloudAuthenticated.value = true
          cloudSpace.value = qrRes.space || null
        }
      } catch {}
    }
    if (qQrToken && typeof window !== 'undefined' && window.history?.replaceState) {
      const cleanSp = new URLSearchParams(window.location.search)
      cleanSp.delete('qt')
      const qs = cleanSp.toString()
      const cleanUrl = window.location.pathname + (qs ? `?${qs}` : '') + window.location.hash
      window.history.replaceState({}, '', cleanUrl)
    }
  } catch {
    cloudMode.value = false
    cloudAuthenticated.value = true
  } finally {
    cloudReady.value = true
  }
  if (cloudMode.value && !cloudAuthenticated.value) {
    return
  }
  await loadBoot(Number.isFinite(qStu) ? qStu : null, subject.value)
  if (sp.get('snap') === '1') {
    page.value = 'mistakes'
    uploadOpen.value = true
  } else if (!cloudMode.value) {
    // 桌面单机模式：启动 2.5 秒后后台静默检测新版（离线静默跳过）
    setTimeout(silentCheckUpdateOnStartup, 2500)
  }
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onGlobalKeydown)
  window.removeEventListener('lbx-cloud-auth-required', onCloudAuthRequired)
})
</script>

<template>
  <!-- 云端多家庭模式：初始化加载态 / 专属口令登录墙 -->
  <div v-if="!cloudReady" class="min-h-screen w-full flex items-center justify-center bg-[#f6f2e9] text-xs text-[#607268]">
    正在连接学径 LearnBox 学习工作台…
  </div>
  <CloudLoginView v-else-if="cloudMode && !cloudAuthenticated" @logged-in="onCloudLoggedIn" />

  <div
    v-else
    :data-subject="subject === '语文' ? 'chinese' : (subject === '英语' ? 'english' : (subject === '化学' ? 'chemistry' : (subject === '物理' ? 'physics' : 'math')))"
    class="flex min-h-screen w-full transition-colors duration-200 text-[#17261f]"
    :class="subject === '语文' ? 'bg-[#f9f5ef]' : (subject === '英语' ? 'bg-[#f6f5fa]' : (subject === '化学' ? 'bg-[#faf6f8]' : (subject === '物理' ? 'bg-[#f3f6f9]' : 'bg-[#f4f6f4]')))"
  >
    <!-- 桌面端左侧主导航（支持一键收起为 64px 精简图标栏，把最大宽度留给看题与真卷地图） -->
    <aside
      class="no-print shrink-0 border-r border-[#dfe6e1] bg-white hidden md:flex flex-col sticky top-0 h-screen overflow-y-auto transition-all duration-200"
      :class="navCollapsed ? 'w-16' : 'w-60'"
    >
      <div
        class="border-b border-[#e6ece8] flex items-center shrink-0"
        :class="navCollapsed ? 'flex-col gap-2 py-3 px-2 justify-center' : 'px-3.5 py-4 gap-2.5'"
      >
        <div
          @click="navCollapsed && toggleNavCollapsed()"
          :title="navCollapsed ? '点击展开左侧导航栏' : ''"
          class="w-9 h-9 rounded-xl bg-[#1f6f54] text-white flex items-center justify-center font-bold text-base shadow-sm font-serif shrink-0"
          :class="navCollapsed ? 'cursor-pointer hover:opacity-90' : ''"
        >L</div>
        <div v-if="!navCollapsed" class="min-w-0 flex-1">
          <div class="flex items-center gap-1.5">
            <span class="font-bold text-sm tracking-wide">LearnBox</span>
            <button
              v-if="boot?.license?.app_version"
              @click="hasPendingUpdate ? (updateOpen = true) : (licenseOpen = true)"
              :title="hasPendingUpdate ? `发现新版本 v${updateInfo.latest_app_version}，点击升级` : '点击查看版本与检查在线更新'"
              class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded-md border transition cursor-pointer shrink-0"
              :class="hasPendingUpdate ? 'bg-amber-50 border-amber-300 text-amber-800 hover:bg-amber-100' : 'bg-[#eef6f2] border-[#cde3d7] text-[#1f6f54] hover:bg-[#dceee6]'"
            >
              v{{ boot.license.app_version }}<span v-if="hasPendingUpdate" class="ml-0.5 text-amber-600">•</span>
            </button>
          </div>
          <div class="text-[11px] text-[#607268] truncate">
            {{ subject === '语文' ? '八上语文 · 统编新教材' : (subject === '英语' ? '八上英语 · 沪教新教材' : (subject === '化学' ? '八上化学 · 沪教新教材' : (subject === '物理' ? '八上物理 · 沪科新教材' : '知识点 · 真题 · 错题闭环'))) }}
          </div>
        </div>
        <button
          type="button"
          @click="toggleNavCollapsed"
          :title="navCollapsed ? '展开左侧主导航' : '收起左侧主导航，获得更宽看题视野'"
          class="w-7 h-7 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] hover:text-[#1f6f54] text-[#607268] text-xs flex items-center justify-center cursor-pointer shrink-0 transition"
        >
          {{ navCollapsed ? '▶' : '◀' }}
        </button>
      </div>

      <!-- 学生档案卡（五科切换已统一收口到顶栏一体分段槽，侧栏不再重复） -->
      <div class="border-b border-[#e6ece8] shrink-0" :class="navCollapsed ? 'p-2' : 'p-3'">
        <div
          @click="(boot?.students?.length || 0) > 1 && toggleStudent()"
          class="w-full flex items-center rounded-xl border border-[#dfe6e1] bg-[#f9faf9] transition"
          :class="[
            navCollapsed ? 'justify-center p-1.5' : 'gap-2.5 p-2 text-left',
            (boot?.students?.length || 0) > 1 ? 'hover:border-[#1f6f54] cursor-pointer' : ''
          ]"
          :title="`当前：${curStudent.name}·${curStudent.grade_term}`"
        >
          <span class="w-8 h-8 rounded-full bg-[#e8f3ee] flex items-center justify-center text-base shrink-0">{{ curStudent.avatar }}</span>
          <template v-if="!navCollapsed">
            <div class="min-w-0 flex-1">
              <div class="text-xs font-bold truncate">{{ curStudent.name }} · {{ curStudent.grade_term }}</div>
              <div class="text-[11px] text-[#607268] truncate">
                {{ curStudent.region }}{{ subject === '语文' ? '统编五四新教材' : (subject === '物理' ? '沪科版新教材' : ((subject === '化学' || subject === '英语') ? '沪教新教材' : curStudent.textbook)) }}
              </div>
            </div>
            <span v-if="(boot?.students?.length || 0) > 1" class="text-xs text-[#607268]">⇄</span>
          </template>
        </div>
      </div>

      <!-- 导航列表 -->
      <nav class="space-y-1 shrink-0" :class="navCollapsed ? 'p-2' : 'p-2.5'">
        <button
          v-for="n in navItems"
          :key="n.id"
          @click="selectNav(n.id)"
          :title="navCollapsed ? `${n.name}${n.badge ? ' · ' + n.badge : ''}` : ''"
          class="w-full flex items-center rounded-xl text-xs transition cursor-pointer relative"
          :class="[
            navCollapsed ? 'justify-center px-0 py-2.5' : 'gap-2.5 px-3 py-2.5',
            page === n.id ? 'bg-[#1f6f54] text-white font-semibold shadow-sm' : 'text-[#17261f] hover:bg-[#e8f3ee]'
          ]"
        >
          <span class="text-base leading-none">{{ n.ic }}</span>
          <template v-if="!navCollapsed">
            <span class="flex-1 text-left">{{ n.name }}</span>
            <span
              v-if="n.badge"
              class="text-[10px] px-1.5 py-0.5 rounded-md"
              :class="page === n.id ? 'bg-white/20 text-white' : 'bg-[#f4f6f4] text-[#607268]'"
            >
              {{ n.badge }}
            </span>
          </template>
          <span
            v-else-if="n.id === 'mistakes' && boot?.stats?.mistake_pending"
            class="absolute top-1 right-1.5 w-2 h-2 rounded-full bg-red-500"
          ></span>
        </button>
      </nav>

      <!-- 紧贴「家长与 API」下方的授权与离线状态区（拍卷主按钮已统一收口到顶栏右侧） -->
      <div class="mt-auto border-t border-[#e6ece8] space-y-2 shrink-0" :class="navCollapsed ? 'px-2 pt-2.5 pb-3' : 'px-3 pt-3 pb-4'">
        <template v-if="cloudMode">
          <button
            @click="doCloudLogout"
            :title="`当前空间：${cloudSpace?.label || '家庭空间'} · 点击退出或切换口令`"
            class="w-full rounded-xl border text-[11px] font-semibold flex items-center transition cursor-pointer bg-emerald-50/70 border-emerald-200 text-emerald-900 hover:bg-emerald-100/70"
            :class="navCollapsed ? 'justify-center py-2 px-0' : 'justify-between gap-1.5 py-2 px-3'"
          >
            <span class="flex items-center gap-1.5 truncate">
              <span>🏠</span>
              <span v-if="!navCollapsed" class="truncate">{{ cloudSpace?.label || '独立家庭空间' }}</span>
            </span>
            <span v-if="!navCollapsed" class="shrink-0 text-[10px] opacity-75">退出</span>
          </button>
          <div v-if="!navCollapsed" class="flex items-center justify-between px-1 pt-0.5 text-[11px] text-[#607268]">
            <span class="flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-emerald-500"></span>家庭物理隔离
            </span>
            <button @click="page = 'settings'" class="hover:underline cursor-pointer">
              {{ boot?.ai_status?.mode === 'byok' ? '自备 API 已配' : '✨ 免配置识卷' }}
            </button>
          </div>
        </template>
        <template v-else>
          <button
            @click="licenseOpen = true"
            :title="boot?.license?.activated ? `完整版 · 永久有效（缓冲余 ${boot?.license?.offline_days_left} 天）` : '输入激活码解锁完整版'"
            class="w-full rounded-xl border text-[11px] font-semibold flex items-center transition cursor-pointer"
            :class="[
              navCollapsed ? 'justify-center py-2 px-0' : 'justify-between gap-1.5 py-2 px-3',
              boot?.license?.activated ? 'bg-emerald-50/70 border-emerald-200 text-emerald-800 hover:bg-emerald-50' : 'bg-amber-50/80 border-amber-200 text-amber-900 hover:bg-amber-100/70'
            ]"
          >
            <span class="flex items-center gap-1.5 truncate">
              <span>{{ boot?.license?.activated ? '🛡' : '🔓' }}</span>
              <span v-if="!navCollapsed" class="truncate">
                {{ boot?.license?.activated ? '完整版 · 永久有效' : '免费体验版 · 去激活解锁' }}
              </span>
            </span>
            <span v-if="!navCollapsed" class="shrink-0">→</span>
          </button>
          <div v-if="!navCollapsed" class="flex items-center justify-between px-1 pt-0.5 text-[11px] text-[#607268]">
            <span class="flex items-center gap-1.5">
              <span class="w-2 h-2 rounded-full bg-emerald-500"></span>本地数据隔离
            </span>
            <button @click="page = 'settings'" class="hover:underline cursor-pointer">
              {{ boot?.ai_status?.mode === 'byok' ? '自备 API 已配' : '✨ 免配置识卷' }}
            </button>
          </div>
        </template>
      </div>
    </aside>

    <!-- 右侧主区域 -->
    <div class="flex-1 min-w-0 flex flex-col">
      <!-- 顶部条 -->
      <header class="no-print min-h-14 shrink-0 px-3 sm:px-4 md:px-5 border-b border-[#dfe6e1] bg-white flex items-center gap-2 sm:gap-2.5 sticky top-0 z-20" style="padding-top: env(safe-area-inset-top, 0px);">
        <div class="md:hidden font-bold text-sm flex items-center gap-1.5 shrink-0">
          <span class="w-6 h-6 rounded-lg bg-[#1f6f54] text-white flex items-center justify-center text-xs font-serif">L</span>
          <span>LearnBox</span>
          <span
            v-if="boot?.license?.app_version"
            class="text-[10px] font-mono font-semibold px-1.5 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54]"
          >
            v{{ boot.license.app_version }}
          </span>
        </div>

        <div class="hidden sm:flex items-center gap-2 text-xs min-w-0 shrink-0">
          <div
            v-if="curStudent.curriculum_key === 'sh-hujiao-8a'"
            class="inline-flex items-center p-1 rounded-xl border border-[#dfe6e1] bg-[#f4f7f6] gap-0.5 overflow-x-auto max-w-full"
          >
            <button
              type="button"
              @click="switchSubject('语文')"
              class="px-2 lg:px-3 py-1.5 lg:py-1 rounded-lg font-bold transition cursor-pointer flex items-center gap-1 whitespace-nowrap"
              :class="subject === '语文' ? 'bg-white text-[#8b4c28] shadow-xs ring-1 ring-[#8b4c28]/20' : 'text-[#55675e] hover:text-[#17261f]'"
            >
              <span class="w-1.5 h-1.5 rounded-full bg-[#8b4c28]"></span><span>语文</span>
            </button>
            <button
              type="button"
              @click="switchSubject('数学')"
              class="px-2 lg:px-3 py-1.5 lg:py-1 rounded-lg font-bold transition cursor-pointer flex items-center gap-1 whitespace-nowrap"
              :class="subject === '数学' ? 'bg-white text-[#1f6f54] shadow-xs ring-1 ring-[#1f6f54]/20' : 'text-[#55675e] hover:text-[#17261f]'"
            >
              <span class="w-1.5 h-1.5 rounded-full bg-[#1f6f54]"></span><span>数学</span>
            </button>
            <button
              type="button"
              @click="switchSubject('英语')"
              class="px-2 lg:px-3 py-1.5 lg:py-1 rounded-lg font-bold transition cursor-pointer flex items-center gap-1 whitespace-nowrap"
              :class="subject === '英语' ? 'bg-white text-[#574b90] shadow-xs ring-1 ring-[#574b90]/20' : 'text-[#55675e] hover:text-[#17261f]'"
            >
              <span class="w-1.5 h-1.5 rounded-full bg-[#574b90]"></span><span>英语</span>
            </button>
            <button
              type="button"
              @click="switchSubject('物理')"
              class="px-2 lg:px-3 py-1.5 lg:py-1 rounded-lg font-bold transition cursor-pointer flex items-center gap-1 whitespace-nowrap"
              :class="subject === '物理' ? 'bg-white text-[#1e5b88] shadow-xs ring-1 ring-[#1e5b88]/20' : 'text-[#55675e] hover:text-[#17261f]'"
            >
              <span class="w-1.5 h-1.5 rounded-full bg-[#1e5b88]"></span><span>物理</span>
            </button>
            <button
              type="button"
              @click="switchSubject('化学')"
              class="px-2 lg:px-3 py-1.5 lg:py-1 rounded-lg font-bold transition cursor-pointer flex items-center gap-1 whitespace-nowrap"
              :class="subject === '化学' ? 'bg-white text-[#883662] shadow-xs ring-1 ring-[#883662]/20' : 'text-[#55675e] hover:text-[#17261f]'"
            >
              <span class="w-1.5 h-1.5 rounded-full bg-[#883662]"></span><span>化学</span>
            </button>
          </div>
          <span class="hidden xl:inline text-[11px] text-[#607268] whitespace-nowrap">
            {{ curStudent.region }} · {{ subject === '语文' ? '统编五四新教材' : (subject === '物理' ? '沪科新教材' : ((subject === '化学' || subject === '英语') ? '沪教新教材' : curStudent.textbook)) }}
          </span>
        </div>

        <div class="flex-1 min-w-[90px] max-w-md ml-auto">
          <div class="relative">
            <input
              v-model="globalSearch"
              @keyup.enter="onGlobalSearch"
              placeholder="搜真题 / 考点"
              class="w-full text-xs pl-8 pr-2.5 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
            />
            <span class="absolute left-2.5 top-2 text-xs text-[#607268]">🔍</span>
          </div>
        </div>

        <button
          type="button"
          @click="tabletOpen = true"
          title="同 Wi-Fi 平板 / iPad 大屏连屏 & 手机扫码"
          class="hidden sm:inline-flex items-center gap-1.5 text-xs px-2.5 lg:px-3 py-2 rounded-xl border border-[#dfe6e1] bg-white text-[#17261f] font-semibold hover:border-[#1f6f54] hover:text-[#1f6f54] hover:bg-[#f4faf7] transition cursor-pointer shrink-0"
        >
          <span>📱</span><span class="hidden lg:inline">平板连屏</span>
        </button>

        <button
          @click="uploadOpen = true"
          class="inline-flex items-center gap-1.5 text-xs px-3 lg:px-3.5 py-2 rounded-xl bg-[#1f6f54] text-white font-semibold hover:opacity-95 shadow-xs cursor-pointer shrink-0"
        >
          <span>📷</span><span class="hidden sm:inline">{{ subject === '语文' ? '拍语文卷录错题' : (subject === '英语' ? '拍英语卷录错题' : (subject === '化学' ? '拍化学卷录错题' : (subject === '物理' ? '拍物理卷录错题' : '拍数学卷录错题'))) }}</span>
        </button>
      </header>

      <!-- 顶部温和更新提醒条（发现新版时浮现，绝不强制打断学习） -->
      <div
        v-if="hasPendingUpdate && !updateBannerDismissed"
        class="no-print px-4 md:px-6 py-2 bg-[#e8f3ee] border-b border-[#bfe0d0] flex flex-wrap items-center justify-between gap-2 text-xs text-[#14533c]"
      >
        <div class="flex items-center gap-2 min-w-0">
          <span class="shrink-0">✨</span>
          <span class="truncate">
            <b>发现 LearnBox 新版本 v{{ updateInfo.latest_app_version }}</b>
            <span class="hidden sm:inline text-[#1f6f54] ml-1.5">· 支持原目录一键无损升级重启，孩子错题与永久激活 100% 保留</span>
          </span>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button
            @click="updateOpen = true"
            class="px-3 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer"
          >
            查看更新并升级 →
          </button>
          <button
            @click="dismissUpdate(updateInfo.latest_app_version)"
            class="px-2 py-1 rounded-lg text-[#607268] hover:text-[#17261f] cursor-pointer"
          >
            本次忽略
          </button>
        </div>
      </div>

      <!-- 手机端横向导航条 -->
      <div class="no-print md:hidden flex overflow-x-auto whitespace-nowrap gap-1.5 px-3 py-2 border-b border-[#dfe6e1] bg-white text-xs">
        <button v-if="(boot?.students?.length || 0) > 1" @click="toggleStudent" class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]">
          {{ curStudent.avatar }} {{ curStudent.name }} ⇄
        </button>
        <span v-else class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]">
          {{ curStudent.avatar }} {{ curStudent.name }}
        </span>
        <select
          v-if="curStudent.curriculum_key === 'sh-hujiao-8a'"
          :value="subject"
          @change="switchSubject($event.target.value)"
          aria-label="切换学科"
          class="px-2 py-1.5 rounded-lg border font-bold cursor-pointer shrink-0"
          :class="subject === '语文' ? 'border-[#8b4c28] bg-[#faf3ec] text-[#8b4c28]' : (subject === '英语' ? 'border-[#574b90] bg-[#f2f0fa] text-[#574b90]' : (subject === '化学' ? 'border-[#883662] bg-[#faf0f5] text-[#883662]' : (subject === '物理' ? 'border-[#1e5b88] bg-[#edf5fc] text-[#1e5b88]' : 'border-[#1f6f54] bg-[#eef6f2] text-[#1f6f54]')))"
        >
          <option value="语文">📖 语文</option>
          <option value="数学">📐 数学</option>
          <option value="英语">🔤 英语</option>
          <option value="物理">⚡ 物理</option>
          <option value="化学">🧪 化学</option>
        </select>
        <button
          v-for="n in navItems"
          :key="n.id"
          @click="selectNav(n.id)"
          class="px-3 py-1.5 rounded-lg"
          :class="page === n.id ? 'bg-[#1f6f54] text-white font-semibold' : 'bg-[#f4f6f4]'"
        >
          {{ n.ic }} {{ n.name }}
        </button>
      </div>

      <!-- 主内容视图 -->
      <main class="flex-1 p-4 md:p-6 min-w-0">
        <OverviewView
          v-if="page === 'overview'"
          :data="boot"
          :subject="subject"
          :boot-loading="bootLoading"
          :boot-error="bootError"
          @retry-boot="loadBoot(studentId, subject)"
          @navigate="selectNav"
          @jump-kp="jumpKp"
          @jump-mistake="jumpMistake"
          @jump-practice="goPracticeKp"
          @zoom-img="(u) => (zoomUrl = u)"
          @open-upload="uploadOpen = true"
          @open-license="licenseOpen = true"
          @open-report="reportOpen = true"
          @switch-student="switchStudent"
        />
        <HandbookView
          v-else-if="page === 'handbook'"
          :key="'hb-' + subject + '-' + licenseVersion"
          :curriculum-key="curStudent.curriculum_key"
          :student-id="curStudent.id"
          :subject="subject"
          :initial-kp="targetKp"
          @zoom-img="(u) => (zoomUrl = u)"
          @go-practice-kp="goPracticeKp"
          @jump-mistake="jumpMistake"
          @open-license="licenseOpen = true"
          @changed="loadBoot()"
        />
        <ModelsView
          v-else-if="page === 'models'"
          :key="'md-' + subject + '-' + licenseVersion"
          :curriculum-key="curStudent.curriculum_key"
          :subject="subject"
          @zoom-img="(u) => (zoomUrl = u)"
          @open-license="licenseOpen = true"
        />
        <PracticeView
          v-else-if="page === 'practice'"
          :key="'pr-' + subject + '-' + licenseVersion"
          :curriculum-key="curStudent.curriculum_key"
          :student-id="curStudent.id"
          :subject="subject"
          :initial-kp="practiceKp"
          :initial-query="practiceQuery"
          @zoom-img="(u) => (zoomUrl = u)"
          @jump-kp="jumpKp"
          @open-license="licenseOpen = true"
          @changed="loadBoot()"
        />
        <MistakesView
          v-else-if="page === 'mistakes'"
          ref="mistakesRef"
          :key="'ms-' + subject"
          :student-id="curStudent.id"
          :subject="subject"
          :initial-kp="targetMistakeKp"
          :initial-mistake-id="targetMistakeId"
          @zoom-img="(u) => (zoomUrl = u)"
          @jump-kp="jumpKp"
          @open-upload="uploadOpen = true"
          @clear-filter="targetMistakeKp = ''; targetMistakeId = ''"
          @changed="loadBoot()"
        />
        <SettingsView
          v-else-if="page === 'settings'"
          :students="boot?.students || []"
          :subject="subject"
          @changed="loadBoot()"
        />
      </main>
    </div>

    <!-- 全局图片灯箱（最高层级 z-[120]，确保始终浮在右侧抽屉与所有弹窗之上） -->
    <div
      v-if="zoomUrl"
      @click="zoomUrl = ''"
      class="no-print fixed inset-0 z-[120] bg-black/88 flex items-center justify-center p-5 cursor-zoom-out"
    >
      <button
        type="button"
        @click.stop="zoomUrl = ''"
        class="fixed top-4 right-5 z-[125] px-4 py-2 rounded-full bg-black/75 hover:bg-black text-white border border-white/35 text-xs font-bold shadow-lg cursor-pointer"
      >
        ✕ 关闭大图（Esc）
      </button>
      <img
        :src="zoomUrl"
        @click.stop
        class="max-w-[94vw] max-h-[90vh] rounded-xl bg-white shadow-2xl cursor-default"
        alt="高清放大"
      />
    </div>

    <!-- 拍照/传卷录错题弹窗 -->
    <UploadModal
      :open="uploadOpen"
      :student-id="curStudent.id"
      :subject="subject"
      :ai-configured="!!boot?.ai_status?.configured"
      :ai-mode="boot?.ai_status?.mode || 'official_promo'"
      :cloud-mode="cloudMode"
      @close="uploadOpen = false"
      @done="onUploadDone"
      @go-settings="page = 'settings'"
      @open-license="licenseOpen = true"
    />

    <!-- 30 天离线授权激活与学科包热更新弹窗 -->
    <LicenseModal
      :open="licenseOpen"
      :license="boot?.license"
      :installed-packs="boot?.installed_packs"
      @close="licenseOpen = false"
      @updated="onLicenseUpdated"
      @open-update="openUpdateFromLicense"
    />

    <!-- 绿色便携版双轨自动升级弹窗（带进度条 + SHA-256 校验 + 原地安全自替换） -->
    <UpdateModal
      :open="updateOpen"
      :info="updateInfo"
      @close="updateOpen = false"
      @dismiss="dismissUpdate"
      @reloaded="onLicenseUpdated(); updateOpen = false; updateBannerDismissed = true"
    />

    <!-- 家长每周学习复盘长图弹窗（一键生成 2x 超清脱敏 PNG） -->
    <WeeklyReportModal
      v-if="reportOpen"
      :student-id="curStudent.id"
      :subject="subject"
      @close="reportOpen = false"
    />

    <!-- 同 Wi-Fi 平板 / iPad 连屏与 PWA 全屏指引弹窗 -->
    <TabletConnectModal
      :open="tabletOpen"
      :student-id="curStudent.id"
      :subject="subject"
      :cloud-mode="cloudMode"
      @close="tabletOpen = false"
    />
  </div>
</template>
