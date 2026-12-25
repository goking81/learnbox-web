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

const boot = ref(null)
const studentId = ref(null)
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
const updateInfo = ref(null)
const updateBannerDismissed = ref(false)
const licenseVersion = ref(0)
const mistakesRef = ref(null)
const navCollapsed = ref(false)
try {
  navCollapsed.value = localStorage.getItem('lb_nav_collapsed') === '1'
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
  return [
    { id: 'overview', ic: '🧭', name: '复习总览', badge: '' },
    { id: 'handbook', ic: '📖', name: '知识点精讲', badge: s.kp_total ? `${s.kp_total}考点` : '' },
    { id: 'models',   ic: '📐', name: '压轴模型图解', badge: s.model_total ? `${s.model_total}模型` : '' },
    { id: 'practice', ic: '📝', name: '历年真题库', badge: s.question_total ? `${s.question_total}题` : '' },
    { id: 'mistakes', ic: '🎯', name: '错题攻克', badge: s.mistake_pending ? `${s.mistake_pending}待通` : '' },
    { id: 'settings', ic: '⚙', name: '家长与 API', badge: boot.value?.ai_status?.configured ? '已配' : '待配' },
  ]
})

async function loadBoot(sid = studentId.value) {
  const res = await api.bootstrap(sid)
  boot.value = res
  studentId.value = res.current_student.id
}

function toggleStudent() {
  if (!boot.value?.students?.length) return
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

onMounted(async () => {
  window.addEventListener('keydown', onGlobalKeydown)
  const sp = new URLSearchParams(window.location.search)
  const qStu = parseInt(sp.get('student') || '', 10)
  await loadBoot(Number.isFinite(qStu) ? qStu : null)
  if (sp.get('snap') === '1') {
    page.value = 'mistakes'
    uploadOpen.value = true
  } else {
    // 启动 2.5 秒后后台静默检测新版（离线静默跳过）
    setTimeout(silentCheckUpdateOnStartup, 2500)
  }
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onGlobalKeydown)
})
</script>

<template>
  <div class="flex min-h-screen w-full bg-[#f4f6f4] text-[#17261f]">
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
          <div class="text-[11px] text-[#607268] truncate">知识点 · 真题 · 错题闭环</div>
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

      <!-- 双孩档案切换器 -->
      <div class="border-b border-[#e6ece8] shrink-0" :class="navCollapsed ? 'p-2' : 'p-3'">
        <button
          @click="toggleStudent"
          class="w-full flex items-center rounded-xl border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] transition cursor-pointer"
          :class="navCollapsed ? 'justify-center p-1.5' : 'gap-2.5 p-2 text-left'"
          :title="`当前：${curStudent.name}·${curStudent.grade_term}（点击切换孩子档案）`"
        >
          <span class="w-8 h-8 rounded-full bg-[#e8f3ee] flex items-center justify-center text-base shrink-0">{{ curStudent.avatar }}</span>
          <template v-if="!navCollapsed">
            <div class="min-w-0 flex-1">
              <div class="text-xs font-bold truncate">{{ curStudent.name }} · {{ curStudent.grade_term }}</div>
              <div class="text-[11px] text-[#607268] truncate">{{ curStudent.region }}{{ curStudent.textbook }}</div>
            </div>
            <span class="text-xs text-[#607268]">⇄</span>
          </template>
        </button>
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

      <!-- 紧贴「家长与 API」下方的快捷操作与授权状态区 -->
      <div class="border-t border-[#e6ece8] space-y-2 shrink-0" :class="navCollapsed ? 'px-2 pt-2.5 pb-3' : 'px-3 pt-3 pb-4'">
        <button
          @click="uploadOpen = true"
          :title="navCollapsed ? '拍照 / 传卷录错题' : ''"
          class="w-full rounded-xl bg-[#1f6f54] text-white text-xs font-semibold flex items-center justify-center hover:opacity-95 shadow-sm cursor-pointer"
          :class="navCollapsed ? 'py-2.5 px-0' : 'py-2.5 px-3 gap-1.5'"
        >
          <span>📷</span><span v-if="!navCollapsed">拍照 / 传卷录错题</span>
        </button>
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
      </div>
    </aside>

    <!-- 右侧主区域 -->
    <div class="flex-1 min-w-0 flex flex-col">
      <!-- 顶部条 -->
      <header class="no-print h-14 shrink-0 px-4 md:px-6 border-b border-[#dfe6e1] bg-white flex items-center gap-3 sticky top-0 z-20">
        <div class="md:hidden font-bold text-sm flex items-center gap-1.5">
          <span class="w-6 h-6 rounded-lg bg-[#1f6f54] text-white flex items-center justify-center text-xs font-serif">L</span>
          <span>LearnBox</span>
          <span
            v-if="boot?.license?.app_version"
            class="text-[10px] font-mono font-semibold px-1.5 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54]"
          >
            v{{ boot.license.app_version }}
          </span>
        </div>

        <div class="hidden sm:flex items-center gap-2 text-xs">
          <span class="px-2.5 py-1 rounded-lg bg-[#e8f3ee] text-[#1f6f54] font-semibold">
            {{ curStudent.region }} · {{ curStudent.textbook }} · {{ curStudent.grade_term }}
          </span>
          <span class="text-[#9aa8a0]">/</span>
          <select class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white font-medium text-xs">
            <option>数学（MVP 已上线）</option>
            <option disabled>物理（下一阶段接入）</option>
            <option disabled>英语（下一阶段接入）</option>
            <option disabled>语文 / 化学（规划中）</option>
          </select>
        </div>

        <div class="flex-1 max-w-md ml-auto">
          <div class="relative">
            <input
              v-model="globalSearch"
              @keyup.enter="onGlobalSearch"
              placeholder="搜历年真题关键词 / 区县 / 考点，回车直达…"
              class="w-full text-xs pl-8 pr-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
            />
            <span class="absolute left-2.5 top-2 text-xs text-[#607268]">🔍</span>
          </div>
        </div>

        <button
          @click="uploadOpen = true"
          class="inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-xl bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer shrink-0"
        >
          <span>📷</span><span class="hidden sm:inline">拍试卷</span>
        </button>
        <button
          @click="licenseOpen = true"
          class="hidden sm:inline-flex items-center gap-1 text-xs px-2.5 py-1.5 rounded-xl border font-semibold cursor-pointer shrink-0 transition"
          :class="boot?.license?.activated ? 'border-emerald-200 bg-emerald-50 text-emerald-800 hover:bg-emerald-100/70' : 'border-amber-300 bg-amber-50 text-amber-900 hover:bg-amber-100'"
        >
          <span>{{ boot?.license?.activated ? '🛡 完整版' : '🔓 激活解锁' }}</span>
        </button>
        <button
          @click="page = 'settings'"
          class="hidden sm:inline-flex text-xs px-2.5 py-1.5 rounded-xl border border-[#dfe6e1] hover:bg-[#e8f3ee] cursor-pointer shrink-0"
        >
          ⚙ API 设置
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
        <button @click="toggleStudent" class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]">
          {{ curStudent.avatar }} {{ curStudent.name }} ⇄
        </button>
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
          :key="'hb-' + licenseVersion"
          :curriculum-key="curStudent.curriculum_key"
          :student-id="curStudent.id"
          :initial-kp="targetKp"
          @zoom-img="(u) => (zoomUrl = u)"
          @go-practice-kp="goPracticeKp"
          @jump-mistake="jumpMistake"
          @open-license="licenseOpen = true"
          @changed="loadBoot()"
        />
        <ModelsView
          v-else-if="page === 'models'"
          :key="'md-' + licenseVersion"
          :curriculum-key="curStudent.curriculum_key"
          @zoom-img="(u) => (zoomUrl = u)"
          @open-license="licenseOpen = true"
        />
        <PracticeView
          v-else-if="page === 'practice'"
          :key="'pr-' + licenseVersion"
          :curriculum-key="curStudent.curriculum_key"
          :student-id="curStudent.id"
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
          :student-id="curStudent.id"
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
      :ai-configured="!!boot?.ai_status?.configured"
      :ai-mode="boot?.ai_status?.mode || 'official_promo'"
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
      @close="reportOpen = false"
    />
  </div>
</template>
