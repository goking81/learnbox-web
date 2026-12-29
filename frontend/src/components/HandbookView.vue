<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import QuestionOnionCard from './QuestionOnionCard.vue'
import ExamQuestionPaper from './ExamQuestionPaper.vue'
import PhysicsInteractiveLab from './PhysicsInteractiveLab.vue'
import ChemistryInteractiveLab from './ChemistryInteractiveLab.vue'
import EnglishInteractiveLab from './EnglishInteractiveLab.vue'
import ChineseInteractiveLab from './ChineseInteractiveLab.vue'

const props = defineProps({
  curriculumKey: String,
  studentId: Number,
  subject: { type: String, default: '数学' },
  initialKp: String,
})
const emit = defineEmits(['zoom-img', 'go-practice-kp', 'jump-mistake', 'open-license', 'changed'])

const list = ref([])
const currentKp = ref(props.initialKp || '')
const detail = ref(null)
const listLoading = ref(true)
const loadError = ref('')
const loading = ref(false)
let listSeq = 0
let detailSeq = 0
const filterText = ref('')
const sortMode = ref('chapter') // 'chapter' 按教材章节(19→22) | 'freq' 按68套考频排行
const levelFilter = ref('') // '' 全部 | '必考' | '高频' | '中频' | '基础'
const addedToast = ref('')
const genItem = ref(null)
const genBusy = ref(false)
const sidebarCollapsed = ref(false)
const viewMode = ref('all') // 'all' (精讲 + 宽屏演练) | 'practice' (专注刷本节例题)

const isPhysics = computed(() => props.subject === '物理')
const isChemistry = computed(() => props.subject === '化学')
const isEnglish = computed(() => props.subject === '英语')
const isChinese = computed(() => props.subject === '语文')
const totalExamPapers = computed(() => (isChinese.value ? 11 : (isEnglish.value ? 20 : (isChemistry.value ? 15 : (isPhysics.value ? 30 : 68)))))

const LEVEL_ORDER = ['必考', '高频', '中频', '基础']
const LEVEL_GROUP_TITLES = computed(() => {
  if (isChinese.value) {
    return {
      必考: '🔥 必考核心（11 套上海新卷覆盖 ≥ 9/11 套）',
      高频: '⭐ 高频常考（11 套上海新卷覆盖 5~8/11 套）',
      中频: '📌 中频考点（11 套上海新卷覆盖 3~4/11 套）',
      基础: '📘 基础低频（11 套上海新卷覆盖 ≤ 2/11 套）',
    }
  }
  if (isEnglish.value) {
    return {
      必考: '🔥 必考核心（20 套上海新卷覆盖 ≥ 16/20 套）',
      高频: '⭐ 高频常考（20 套上海新卷覆盖 11~15/20 套）',
      中频: '📌 中频考点（20 套上海新卷覆盖 6~10/20 套）',
      基础: '📘 基础低频（20 套上海新卷覆盖 ≤ 5/20 套）',
    }
  }
  if (isChemistry.value) {
    return {
      必考: '🔥 必考核心（15 套真题覆盖 ≥ 12/15 套）',
      高频: '⭐ 高频常考（15 套真题覆盖 9~11/15 套）',
      中频: '📌 中频考点（15 套真题覆盖 5~8/15 套）',
      基础: '📘 基础低频（15 套真题覆盖 ≤ 4/15 套）',
    }
  }
  if (isPhysics.value) {
    return {
      必考: '🔥 必考核心（新教改覆盖 ≥ 24/30 套）',
      高频: '⭐ 高频常考（新教改覆盖 17~23/30 套）',
      中频: '📌 中频考点（新教改覆盖 9~16/30 套）',
      基础: '📘 基础低频（新教改覆盖 ≤ 8/30 套）',
    }
  }
  return {
    必考: '🔥 必考核心（覆盖 ≥ 35/68 套）',
    高频: '⭐ 高频常考（覆盖 21~34/68 套）',
    中频: '📌 中频考点（覆盖 10~20/68 套）',
    基础: '📘 基础低频（覆盖 ≤ 9/68 套）',
  }
})

const physicsDemoKey = computed(() => {
  if (!isPhysics.value || !detail.value || detail.value.locked) return ''
  try {
    const meta = JSON.parse(detail.value.raw_fill || '{}')
    return meta.demo || ''
  } catch {
    return ''
  }
})

const chemDemoKey = computed(() => {
  if (!isChemistry.value || !detail.value || detail.value.locked) return ''
  try {
    const meta = JSON.parse(detail.value.raw_fill || '{}')
    return meta.demo || ''
  } catch {
    return ''
  }
})

const engDemoKey = computed(() => {
  if (!isEnglish.value || !detail.value || detail.value.locked) return ''
  try {
    const meta = JSON.parse(detail.value.raw_fill || '{}')
    return meta.demo || ''
  } catch {
    return ''
  }
})

const cnDemoKey = computed(() => {
  if (!isChinese.value || !detail.value || detail.value.locked) return ''
  try {
    const meta = JSON.parse(detail.value.raw_fill || '{}')
    return meta.demo || ''
  } catch {
    return ''
  }
})

function levelBadgeText(lv) {
  if (lv === '必考') return '🔥必考'
  if (lv === '高频') return '⭐高频'
  if (lv === '中频') return '中频'
  return '基础'
}

function levelBadgeClass(lv, active = false) {
  if (active) {
    if (lv === '必考') return 'bg-rose-500/90 text-white border-rose-300/40'
    if (lv === '高频') return 'bg-amber-400/90 text-[#17261f] border-amber-200/50'
    return 'bg-white/20 text-white border-white/25'
  }
  if (lv === '必考') return 'bg-rose-50 text-rose-700 border-rose-200'
  if (lv === '高频') return 'bg-amber-50 text-amber-800 border-amber-200'
  if (lv === '中频') return 'bg-sky-50 text-sky-700 border-sky-200'
  return 'bg-[#f4f6f4] text-[#6b7b73] border-[#dfe6e1]'
}

function coverBarClass(lv, active = false) {
  if (active) return 'bg-white/80'
  if (lv === '必考') return 'bg-gradient-to-r from-rose-500 to-orange-400'
  if (lv === '高频') return 'bg-gradient-to-r from-amber-500 to-emerald-500'
  if (lv === '中频') return 'bg-sky-500'
  return 'bg-[#b5c2bc]'
}

function coverPct(covers) {
  return Math.min(100, Math.round(((Number(covers) || 0) / totalExamPapers.value) * 100))
}

const levelCounts = computed(() => {
  const cnt = { 必考: 0, 高频: 0, 中频: 0, 基础: 0 }
  for (const it of list.value) {
    if (cnt[it.level] !== undefined) cnt[it.level]++
  }
  return cnt
})

const grouped = computed(() => {
  const kw = filterText.value.trim().toLowerCase()
  const filtered = list.value.filter((item) => {
    if (levelFilter.value && item.level !== levelFilter.value) return false
    if (kw && !(`${item.kp} ${item.name} ${item.chapter} ${item.level}`.toLowerCase().includes(kw))) return false
    return true
  })

  if (sortMode.value === 'freq') {
    const sorted = [...filtered].sort((a, b) => (b.covers - a.covers) || (b.q_count - a.q_count))
    const map = new Map()
    for (const lv of LEVEL_ORDER) {
      const bucket = sorted.filter((x) => x.level === lv)
      if (bucket.length) map.set(LEVEL_GROUP_TITLES.value[lv] || lv, bucket)
    }
    return Array.from(map.entries())
  }

  const map = new Map()
  for (const item of filtered) {
    if (!map.has(item.chapter)) map.set(item.chapter, [])
    map.get(item.chapter).push(item)
  }
  return Array.from(map.entries())
})

async function loadList() {
  const seq = ++listSeq
  listLoading.value = true
  loadError.value = ''
  try {
    const res = await api.listKnowledge(props.curriculumKey, props.studentId, props.subject)
    if (seq !== listSeq) return
    list.value = res.items || []
    if (!currentKp.value || !list.value.some((x) => x.kp === currentKp.value)) {
      const firstUnlocked = list.value.find((x) => !x.locked)
      if (firstUnlocked) {
        currentKp.value = firstUnlocked.kp
      } else if (list.value.length) {
        currentKp.value = list.value[0].kp
      }
    }
    if (currentKp.value) await loadDetail(currentKp.value)
  } catch (err) {
    if (seq !== listSeq) return
    loadError.value = err?.message || '网络连接波动，暂未加载到本学科知识点列表'
  } finally {
    if (seq === listSeq) listLoading.value = false
  }
}

async function loadDetail(kp) {
  const seq = ++detailSeq
  loading.value = true
  currentKp.value = kp
  genItem.value = null
  try {
    const res = await api.getKnowledge(kp, props.curriculumKey, props.studentId, props.subject)
    if (seq !== detailSeq) return
    detail.value = res
  } catch (err) {
    if (seq !== detailSeq) return
    addedToast.value = `考点详情加载受阻（${err?.message || '网络波动'}），请点击该考点重试`
    setTimeout(() => (addedToast.value = ''), 4000)
  } finally {
    if (seq === detailSeq) loading.value = false
  }
}

async function generateMore() {
  if (!detail.value) return
  genBusy.value = true
  try {
    const res = await api.generatePractice(detail.value.kp)
    genItem.value = res.item || null
  } catch (err) {
    addedToast.value = err.message
    setTimeout(() => (addedToast.value = ''), 3000)
  } finally {
    genBusy.value = false
  }
}

async function toggleRead() {
  if (!detail.value) return
  const next = !detail.value.is_read
  await api.saveAttempt({
    student_id: props.studentId,
    target_type: 'kp_read',
    target_id: detail.value.kp,
    result: next ? 'read' : '',
  })
  detail.value.is_read = next
  const row = list.value.find((x) => x.kp === detail.value.kp)
  if (row) row.is_read = next
  emit('changed')
}

async function markQuestion(q, val) {
  const next = q.my_result === val ? '' : val
  await api.saveAttempt({
    student_id: props.studentId,
    target_type: 'question',
    target_id: q.qid,
    result: next,
  })
  q.my_result = next
  if (next === 'no') {
    const res = await api.addMistakeFromQuestion(props.studentId, q.qid)
    addedToast.value = res?.already_exists
      ? `「${q.section}第${q.num}题」已在错题本中（已自动去重）`
      : `已将「${q.section}第${q.num}题」加入错题本并自动匹配同考法题`
    setTimeout(() => (addedToast.value = ''), 3500)
    emit('changed')
  }
}

watch(() => props.initialKp, (val) => {
  if (val && val !== currentKp.value) loadDetail(val)
})
watch(() => [props.curriculumKey, props.studentId, props.subject], loadList)
onMounted(loadList)
</script>

<template>
  <div class="max-w-[1440px] mx-auto">
    <div v-if="addedToast" class="mb-3 px-4 py-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-medium">
      ✅ {{ addedToast }}
    </div>

    <div v-if="listLoading && !list.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      正在加载八上{{ subject }}知识点精讲…
    </div>

    <div v-else-if="loadError && !list.length" class="bg-white border border-amber-200 rounded-2xl p-8 text-center space-y-3">
      <div class="text-sm font-bold text-[#17261f]">网络波动，暂未加载到{{ subject }}知识点精讲</div>
      <div class="text-xs text-[#607268]">{{ loadError }}</div>
      <button
        type="button"
        @click="loadList"
        class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:opacity-95 cursor-pointer"
      >
        🔄 重新加载
      </button>
    </div>

    <div v-else-if="!list.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      当前学段（{{ curriculumKey }}）的知识点精讲尚未迁入，请切换至「八年级上」查看完整新教材{{ subject }}考点。
    </div>

    <div
      v-else
      class="grid gap-4 items-start"
      :class="sidebarCollapsed ? 'grid-cols-1' : 'lg:grid-cols-[276px_1fr]'"
    >
      <!-- 左栏：本学期考点目录树（支持「按教材章 / 按考频排行」切换 + 必考/高频直显 + 一键折叠） -->
      <div
        v-show="!sidebarCollapsed"
        class="bg-white border border-[#dfe6e1] rounded-2xl p-3 lg:sticky lg:top-[72px] max-h-[calc(100vh-92px)] flex flex-col min-w-0 max-w-full"
      >
        <div class="flex items-center justify-between gap-1 px-1 pb-2">
          <span class="text-xs font-bold text-[#17261f]">八上{{ subject }} · {{ list.length }} 考点</span>
          <button
            @click="sidebarCollapsed = true"
            class="hidden lg:inline-flex items-center text-[11px] px-1.5 py-0.5 rounded-md border border-[#dfe6e1] text-[#607268] hover:border-[#1f6f54] hover:text-[#1f6f54] cursor-pointer"
            title="收起考点目录，全宽阅读精讲与例题"
          >
            ◀ 收起
          </button>
        </div>

        <!-- 排序切换：按教材章节 vs 按 68 套真题考频排行 -->
        <div class="grid grid-cols-2 gap-1 p-0.5 mb-2 rounded-xl bg-[#f4f7f5] border border-[#e6ece8] text-[11px]">
          <button
            @click="sortMode = 'chapter'"
            class="py-1 rounded-lg font-semibold transition cursor-pointer"
            :class="sortMode === 'chapter' ? 'bg-white text-[#1f6f54] shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
          >
            📖 按教材章
          </button>
          <button
            @click="sortMode = 'freq'"
            class="py-1 rounded-lg font-semibold transition cursor-pointer"
            :class="sortMode === 'freq' ? 'bg-white text-rose-700 shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
          >
            🔥 按考频排行
          </button>
        </div>

        <!-- 考频分层快捷筛选胶囊 -->
        <div class="flex flex-wrap gap-1 mb-2 text-[10px]">
          <button
            @click="levelFilter = ''"
            class="px-2 py-0.5 rounded-full border cursor-pointer transition"
            :class="!levelFilter ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-semibold' : 'bg-[#f9faf9] text-[#607268] border-[#dfe6e1] hover:border-[#1f6f54]'"
          >
            全 {{ list.length }}
          </button>
          <button
            @click="levelFilter = levelFilter === '必考' ? '' : '必考'"
            class="px-2 py-0.5 rounded-full border cursor-pointer transition"
            :class="levelFilter === '必考' ? 'bg-rose-600 text-white border-rose-600 font-semibold' : 'bg-rose-50 text-rose-700 border-rose-200 hover:bg-rose-100'"
          >
            🔥必考 {{ levelCounts['必考'] }}
          </button>
          <button
            @click="levelFilter = levelFilter === '高频' ? '' : '高频'"
            class="px-2 py-0.5 rounded-full border cursor-pointer transition"
            :class="levelFilter === '高频' ? 'bg-amber-600 text-white border-amber-600 font-semibold' : 'bg-amber-50 text-amber-800 border-amber-200 hover:bg-amber-100'"
          >
            ⭐高频 {{ levelCounts['高频'] }}
          </button>
          <button
            @click="levelFilter = levelFilter === '中频' ? '' : '中频'"
            class="px-2 py-0.5 rounded-full border cursor-pointer transition"
            :class="levelFilter === '中频' ? 'bg-sky-600 text-white border-sky-600 font-semibold' : 'bg-sky-50 text-sky-700 border-sky-200 hover:bg-sky-100'"
          >
            中频 {{ levelCounts['中频'] }}
          </button>
        </div>

        <input
          v-model="filterText"
          placeholder="筛选考点编号或名称…"
          class="w-full text-xs px-2.5 py-1.5 mb-2.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
        />
        <div class="overflow-y-auto space-y-3 pr-0.5 flex-1">
          <div v-for="[ch, items] in grouped" :key="ch">
            <div class="text-[11px] font-bold text-[#607268] px-1.5 mb-1">{{ ch }}</div>
            <button
              v-for="it in items"
              :key="it.kp"
              @click="loadDetail(it.kp)"
              class="w-full text-left px-2.5 py-2 rounded-xl text-xs mb-1 transition cursor-pointer space-y-1"
              :class="it.kp === currentKp ? 'bg-[#1f6f54] text-white font-semibold' : 'hover:bg-[#e8f3ee]'"
            >
              <div class="flex items-center gap-1.5">
                <span
                  class="text-[10px] px-1.5 py-0.2 rounded-md border font-bold shrink-0 leading-4"
                  :class="levelBadgeClass(it.level, it.kp === currentKp)"
                >
                  {{ levelBadgeText(it.level) }}
                </span>
                <span class="font-mono opacity-85 shrink-0">{{ it.kp }}</span>
                <span class="truncate flex-1">{{ it.name }}</span>
                <span v-if="it.locked" class="text-[11px] opacity-75 shrink-0" title="完整版解锁">🔒</span>
                <span
                  v-else-if="it.mistake_pending > 0"
                  class="text-[10px] px-1.5 py-0.2 rounded font-bold shrink-0"
                  :class="it.kp === currentKp ? 'bg-red-400/40 text-white' : 'bg-red-50 text-red-600'"
                  :title="`本考点有 ${it.mistake_pending} 道未通关错题`"
                >
                  {{ it.mistake_pending }}错
                </span>
                <span v-else-if="it.is_read" class="text-[11px] shrink-0" :class="it.kp === currentKp ? 'text-emerald-200' : 'text-emerald-600'">✓</span>
              </div>
              <!-- 68 套真题覆盖率 + 迷你热度条 -->
              <div class="flex items-center gap-2 pl-0.5">
                <span
                  class="text-[10px] font-normal shrink-0"
                  :class="it.kp === currentKp ? 'text-white/80' : 'text-[#7a8a82]'"
                >
                  覆盖 {{ it.covers }}/{{ totalExamPapers }}套 · {{ it.q_count }}题
                </span>
                <div
                  class="flex-1 h-1.5 rounded-full overflow-hidden"
                  :class="it.kp === currentKp ? 'bg-white/20' : 'bg-[#edf2ef]'"
                >
                  <div
                    class="h-full rounded-full transition-all"
                    :class="coverBarClass(it.level, it.kp === currentKp)"
                    :style="{ width: coverPct(it.covers) + '%' }"
                  ></div>
                </div>
              </div>
            </button>
          </div>
          <div v-if="!grouped.length" class="text-center text-xs text-[#7a8a82] py-6">
            没有匹配的考点
          </div>
        </div>
      </div>

      <!-- 右侧宽屏主舞台：顶部模式切换 + 上方结构化 8 块精讲 + 下方宽屏双栏真题演练 -->
      <div v-if="detail" class="space-y-4 min-w-0">
        <!-- 顶栏工具条：展开/收起目录 + 视图切换 -->
        <div class="bg-white border border-[#dfe6e1] rounded-2xl px-4 py-3 flex flex-wrap items-center gap-2.5">
          <button
            v-if="sidebarCollapsed"
            @click="sidebarCollapsed = false"
            class="px-2.5 py-1.5 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] text-xs font-semibold text-[#17261f] cursor-pointer"
          >
            ▶ 展开考点目录（{{ list.length }}）
          </button>

          <span class="font-mono text-xs px-2 py-0.5 rounded-md bg-[#e8f3ee] text-[#1f6f54] font-bold">{{ detail.kp }}</span>
          <h2 class="text-base md:text-lg font-bold">{{ detail.name }}</h2>
          <span
            class="inline-flex items-center gap-1.5 text-xs px-2.5 py-0.5 rounded-full border font-semibold"
            :class="levelBadgeClass(detail.level, false)"
            :title="`上海 ${totalExamPapers} 套八上期末真题中，有 ${detail.covers} 套考查了本考点（收录 ${detail.q_count} 道母题）`"
          >
            <span>{{ levelBadgeText(detail.level) }}</span>
            <span class="opacity-45">·</span>
            <span>覆盖 {{ detail.covers }}/{{ totalExamPapers }} 套（{{ coverPct(detail.covers) }}%）· {{ detail.q_count }} 道真题</span>
          </span>

          <div class="ml-auto flex flex-wrap items-center gap-2">
            <div class="inline-flex rounded-xl border border-[#dfe6e1] bg-[#f9faf9] p-0.5 text-xs">
              <button
                @click="viewMode = 'all'"
                class="px-3 py-1 rounded-lg transition cursor-pointer"
                :class="viewMode === 'all' ? 'bg-[#1f6f54] text-white font-semibold shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
              >
                📖 精讲 + 演练
              </button>
              <button
                @click="viewMode = 'practice'"
                class="px-3 py-1 rounded-lg transition cursor-pointer"
                :class="viewMode === 'practice' ? 'bg-[#1f6f54] text-white font-semibold shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
              >
                📝 专练本节例题 ({{ detail.examples.length }})
              </button>
            </div>
            <button
              v-if="detail.mistake_total > 0"
              @click="emit('jump-mistake', detail.kp)"
              class="text-xs px-3 py-1.5 rounded-xl border font-semibold cursor-pointer transition flex items-center gap-1"
              :class="detail.mistake_pending > 0 ? 'bg-red-50 border-red-200 text-red-700 hover:bg-red-600 hover:text-white hover:border-red-600' : 'bg-emerald-50 border-emerald-200 text-emerald-700 hover:bg-emerald-600 hover:text-white'"
              :title="`查看孩子在考点 ${detail.kp} 下的全部错题`"
            >
              <span>🎯</span>
              <span>本考点错题（{{ detail.mistake_pending > 0 ? `${detail.mistake_pending} 待通` : `${detail.mistake_total} 题已通` }}）→</span>
            </button>
            <button
              @click="toggleRead"
              class="text-xs px-3 py-1.5 rounded-xl border font-semibold cursor-pointer transition"
              :class="detail.is_read ? 'bg-emerald-600 text-white border-emerald-600' : 'border-[#dfe6e1] hover:border-[#1f6f54]'"
            >
              {{ detail.is_read ? '✓ 已标记复习完' : '标记本节已复习' }}
            </button>
          </div>
        </div>

        <!-- 模块一：结构化 8 块知识点精讲（宽屏阅读区） -->
        <div v-show="viewMode === 'all'" class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-4 min-w-0">
          <div v-if="detail.one_liner" class="p-3.5 rounded-xl bg-[#e8f3ee] border border-[#cde3d7]">
            <div class="text-xs font-bold text-[#1f6f54] mb-1">💡 一句话讲透</div>
            <div class="text-sm math-rich" v-html="renderMathHtml(detail.one_liner)"></div>
          </div>

          <!-- 物理/化学/英语/语文专属：原生可交互实验室 / 精听教练 / 读写工坊 -->
          <PhysicsInteractiveLab v-if="physicsDemoKey" :demo-key="physicsDemoKey" />
          <ChemistryInteractiveLab v-if="chemDemoKey" :demo-key="chemDemoKey" />
          <EnglishInteractiveLab v-if="engDemoKey" :demo-key="engDemoKey" />
          <ChineseInteractiveLab v-if="cnDemoKey" :demo-key="cnDemoKey" />

          <!-- 免费版未解锁优雅门控卡 -->
          <div v-if="detail.locked" class="p-6 rounded-2xl border border-amber-200 bg-amber-50/50 text-center space-y-3">
            <div class="text-3xl">🔒</div>
            <div class="text-base font-bold text-[#17261f]">「{{ detail.kp }} {{ detail.name }}」为完整版考点内容</div>
            <p class="text-xs text-[#607268] max-w-md mx-auto leading-relaxed">
              免费体验版已完整开放 4 大高频必考考点（{{ isChinese ? '1.1 / 1.6 / 2.5 / 3.1' : (isEnglish ? '0.1 / 6.1 / 7.1 / 9.1' : (isChemistry ? '1.3 / 2.3 / 3.4 / 3.5' : (isPhysics ? '4.5 / 4.3 / 5.3 / 5.6' : '21.5 / 22.1 / 20.7 / 22.8'))) }}）与 2 个互动专项模型。激活完整版后即可离线解锁全部 {{ list.length || ((isChinese || isEnglish) ? 20 : (isChemistry ? 18 : (isPhysics ? 22 : 35))) }} 个新教材八上{{ subject }}考点精讲。
            </p>
            <div class="pt-1 flex flex-wrap justify-center gap-2">
              <button
                @click="emit('open-license')"
                class="px-5 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-xs hover:opacity-95 cursor-pointer"
              >
                🔑 输入激活码 / 离线凭证解锁全册 →
              </button>
            </div>
          </div>

          <template v-else>
            <div class="grid xl:grid-cols-2 gap-4 items-start">
              <div v-if="detail.theory" class="p-4 rounded-xl border border-[#e6ece8] bg-[#f9faf9] min-w-0">
                <div class="text-xs font-bold text-[#17261f] mb-1.5">📚 知识要点 · 定理 · 公式</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.theory)"></div>
              </div>

              <div v-if="detail.formulas" class="p-4 rounded-xl border border-blue-200 bg-blue-50/40 min-w-0">
                <div class="text-xs font-bold text-blue-800 mb-1.5">⚡ 公式速记与典型变形</div>
                <div class="text-xs md:text-sm text-[#1e293b] math-rich" v-html="renderMathHtml(detail.formulas)"></div>
              </div>
            </div>

            <div class="grid md:grid-cols-2 gap-4">
              <div v-if="detail.pitfalls" class="p-3.5 rounded-xl border border-red-200 bg-red-50/40 min-w-0">
                <div class="text-xs font-bold text-red-700 mb-1.5">⚠️ 高频易错坑</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.pitfalls)"></div>
              </div>
              <div v-if="detail.solve_order" class="p-3.5 rounded-xl border border-emerald-200 bg-emerald-50/40 min-w-0">
                <div class="text-xs font-bold text-emerald-800 mb-1.5">🧭 答题逻辑顺序</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.solve_order)"></div>
              </div>
            </div>

            <div class="grid md:grid-cols-2 gap-4">
              <div v-if="detail.ask_style" class="p-3.5 rounded-xl border border-purple-200 bg-purple-50/40 min-w-0">
                <div class="text-xs font-bold text-purple-800 mb-1.5">🎯 出题人怎么出 · 卷面常见问法</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.ask_style)"></div>
              </div>

              <div v-if="detail.mindset" class="p-3.5 rounded-xl border border-dashed border-amber-300 bg-amber-50/70 min-w-0">
                <div class="text-xs font-bold text-amber-800 mb-1.5">📌 破解思维与考场提醒</div>
                <div class="text-xs md:text-sm text-amber-950 math-rich" v-html="renderMathHtml(detail.mindset)"></div>
              </div>
            </div>
          </template>
        </div>

        <!-- 模块二：宽屏对照上海历年真题题型演练（不再挤压在右侧窄条！） -->
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-4 sm:p-5 space-y-4 min-w-0 max-w-full">
          <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#e6ece8]">
            <div>
              <div class="font-bold text-sm md:text-base">📝 对照上海历年真题题型演练</div>
              <div class="text-xs text-[#607268] mt-0.5">纯题干与配图默认隐藏答案，先在草稿纸推演再展开五步剥洋葱详解</div>
            </div>
            <div class="flex items-center gap-2">
              <span class="text-xs px-2.5 py-1 rounded-full bg-[#e8f3ee] text-[#1f6f54] font-semibold">
                本节 {{ detail.examples.length }} 道精讲例题 · 历年考频 {{ detail.q_count }} 题
              </span>
            </div>
          </div>

          <div v-if="detail.locked" class="py-8 text-center space-y-2.5 text-xs text-[#607268]">
            <div>🔒 该考点对应的重构母题与五步剥洋葱详解将在激活完整版后开放</div>
            <button @click="emit('open-license')" class="px-4 py-2 rounded-xl border border-[#1f6f54] text-[#1f6f54] font-semibold hover:bg-[#e8f3ee] cursor-pointer">
              解锁完整题库 →
            </button>
          </div>

          <div v-else-if="!detail.examples.length" class="text-xs text-[#607268] py-6 text-center space-y-2">
            <div>该考点当前暂无内置重构例题，可直接使用下方无限加练引擎或前往真题库按关键词检索。</div>
          </div>

          <div
            v-else
            class="grid gap-4"
            :class="detail.examples.length > 1 ? 'xl:grid-cols-2' : 'grid-cols-1 max-w-3xl'"
          >
            <div
              v-for="(q, idx) in detail.examples"
              :key="q.qid"
              class="p-3.5 sm:p-4 rounded-xl border border-[#e6ece8] bg-[#f9faf9] flex flex-col gap-3 min-w-0 max-w-full"
              :class="(q.rich?.mode === 'passage' || q.rich?.mode === 'cn_passage') && !q.q_images?.length ? 'xl:col-span-2' : ''"
            >
              <div class="flex items-center gap-1.5 text-xs min-w-0">
                <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white font-bold shrink-0">例 {{ idx + 1 }}</span>
                <span class="px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 font-semibold shrink-0">{{ q.year }}</span>
                <span class="text-[#607268] truncate flex-1 min-w-0" :title="q.exam">{{ q.exam }} · {{ q.section }}第{{ q.num }}题</span>
              </div>

              <ExamQuestionPaper
                :q="q"
                @zoom-img="(u) => emit('zoom-img', u)"
                @jump-kp="loadDetail"
              />

              <div class="mt-auto flex gap-2 pt-1">
                <button
                  @click="markQuestion(q, 'ok')"
                  class="flex-1 py-1.5 rounded-lg text-xs border transition cursor-pointer"
                  :class="q.my_result === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-semibold' : 'bg-white border-[#dfe6e1] hover:border-emerald-500'"
                >
                  ✓ 做对了
                </button>
                <button
                  @click="markQuestion(q, 'no')"
                  class="flex-1 py-1.5 rounded-lg text-xs border transition cursor-pointer"
                  :class="q.my_result === 'no' ? 'bg-red-600 text-white border-red-600 font-semibold' : 'bg-white border-[#dfe6e1] hover:border-red-500'"
                >
                  ✗ 记入错题本
                </button>
              </div>
            </div>
          </div>

          <!-- 本地参数化无限加练（代数计算类考点专属，零 API 费、100% 可解） -->
          <div v-if="!detail.locked && detail.can_generate_more" class="p-4 rounded-xl border border-blue-200 bg-blue-50/40 space-y-2.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div>
                <div class="text-xs font-bold text-blue-900">⚡ 本地无限加练引擎</div>
                <div class="text-[11px] text-[#607268]">逆向构造保干净解 · 零 API 费用 · 支持无限次换新数</div>
              </div>
              <button
                @click="generateMore"
                :disabled="genBusy"
                class="px-3.5 py-1.5 rounded-lg bg-blue-600 text-white text-xs font-semibold hover:opacity-95 disabled:opacity-50 cursor-pointer shrink-0"
              >
                {{ genBusy ? '出题中…' : (genItem ? '再换一道 ↻' : '现出一道新题 →') }}
              </button>
            </div>
            <div v-if="genItem" class="pt-1">
              <ExamQuestionPaper
                :q="{
                  section: '加练题',
                  stem_txt: genItem.stem_txt,
                  answer_txt: genItem.answer_txt,
                  rich: genItem,
                }"
                compact
                @jump-kp="loadDetail"
              />
            </div>
          </div>

          <button
            @click="emit('go-practice-kp', detail.kp)"
            class="w-full py-2.5 rounded-xl border border-[#1f6f54] text-[#1f6f54] hover:bg-[#e8f3ee] text-xs font-semibold transition cursor-pointer"
          >
            去历年真题库检索「{{ detail.kp }} {{ detail.name }}」相关题目 →
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
