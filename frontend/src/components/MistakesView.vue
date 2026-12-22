<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import QuestionOnionCard from './QuestionOnionCard.vue'

const props = defineProps({
  studentId: Number,
})
const emit = defineEmits(['zoom-img', 'jump-kp', 'open-upload', 'changed'])

const exams = ref([])
const mistakes = ref([])
const statusFilter = ref('')
const activeId = ref('')
const loading = ref(false)

// 备选池按需懒加载状态
const poolOpen = ref(false)
const poolPage = ref(1)
const poolTotal = ref(0)
const poolItems = ref([])
const poolLoading = ref(false)

// A4 空白错题重做卷打印状态
const printMode = ref(false)
const printScope = ref('pending') // 'pending' 未通关 | 'current_exam' 当前这一期 | 'all' 全部
const printIncludeOrigin = ref(true)
const printIncludeChecks = ref(true)
const printIncludeAnswers = ref(true)
const printIncludeSteps = ref(true)

function formatCheckSteps(ck) {
  if (ck?.rich?.deductions?.length) {
    return ck.rich.deductions.map((d) => `${d.stage ? d.stage + '：' : ''}${d.action} ⇒ ${d.yields}`)
  }
  if (ck?.analysis_txt) {
    return String(ck.analysis_txt)
      .split('\n')
      .map((s) => s.trim())
      .filter(Boolean)
  }
  return []
}

const printMistakes = computed(() => {
  if (printScope.value === 'pending') return mistakes.value.filter((m) => m.status !== 'pass')
  if (printScope.value === 'current_exam' && current.value) {
    return mistakes.value.filter((m) => m.exam_id === current.value.exam_id)
  }
  return mistakes.value
})

const todayStr = new Date().toISOString().slice(0, 10)

function doPrint() {
  window.print()
}

const filtered = computed(() => {
  return mistakes.value.filter((m) => {
    if (!statusFilter.value) return true
    if (statusFilter.value === 'teach') return m.teach
    return m.status === statusFilter.value
  })
})

const grouped = computed(() => {
  const byEx = new Map()
  const exMap = Object.fromEntries(exams.value.map((e) => [e.id, e]))
  for (const m of filtered.value) {
    if (!byEx.has(m.exam_id)) {
      byEx.set(m.exam_id, { exam: exMap[m.exam_id] || { id: m.exam_id, date: m.created_at, title: m.exam_id }, items: [] })
    }
    byEx.get(m.exam_id).items.push(m)
  }
  return Array.from(byEx.values())
})

const current = computed(() => filtered.value.find((m) => m.id === activeId.value) || filtered.value[0] || null)

async function load() {
  loading.value = true
  try {
    const res = await api.listMistakes(props.studentId)
    exams.value = res.exams || []
    mistakes.value = res.mistakes || []
    if (!mistakes.value.some((m) => m.id === activeId.value) && mistakes.value.length) {
      activeId.value = mistakes.value[0].id
    }
  } finally {
    loading.value = false
  }
}

function selectMistake(id) {
  activeId.value = id
  poolOpen.value = false
  poolItems.value = []
  poolPage.value = 1
}

async function markCheck(m, q, val) {
  const next = q.my_result === val ? '' : val
  await api.saveAttempt({
    student_id: props.studentId,
    target_type: 'mistake_check',
    target_id: q.qid,
    mistake_id: m.id,
    result: next,
  })
  q.my_result = next
  // 本地同步状态
  m.done_count = m.checks.filter((c) => c.my_result).length
  m.ok_count = m.checks.filter((c) => c.my_result === 'ok').length
  m.status = m.checks.length && m.ok_count === m.checks.length ? 'pass' : m.done_count > 0 ? 'doing' : 'new'
  emit('changed')
}

async function togglePool() {
  if (!current.value) return
  poolOpen.value = !poolOpen.value
  if (poolOpen.value && !poolItems.value.length) {
    await loadPool(1)
  }
}

async function loadPool(p) {
  if (!current.value) return
  poolLoading.value = true
  poolPage.value = p
  try {
    const res = await api.getMistakePool(current.value.id, p)
    poolTotal.value = res.total
    poolItems.value = res.items || []
  } finally {
    poolLoading.value = false
  }
}

function badgeClass(s) {
  if (s === 'pass') return 'bg-emerald-50 text-emerald-700 border-emerald-200'
  if (s === 'doing') return 'bg-blue-50 text-blue-700 border-blue-200'
  return 'bg-[#f4f6f4] text-[#607268] border-[#dfe6e1]'
}
function badgeText(m) {
  if (m.status === 'pass') return '已通关'
  if (m.status === 'doing') return `检验中 ${m.done_count}/${m.checks.length}`
  return '待检验'
}
function badgeHint(m) {
  if (m.status === 'pass') return '同考法检验题已全部做对，本题已通关'
  if (m.status === 'doing') return '已完成部分同考法检验题，全部做对后自动通关'
  return '尚未完成下方同考法检验题；全部点「做对了」即自动通关'
}

watch(() => props.studentId, load)
onMounted(load)
defineExpose({ reload: load })
</script>

<template>
  <div class="max-w-[1400px] mx-auto space-y-4">
    <div class="no-print flex flex-wrap items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">错题攻克 · 错因诊断 + 同考法检验通关</h2>
        <p class="text-xs text-[#607268] mt-0.5">做题记录直存本地数据库不丢失；每道错题配完整题干/原图、解答过程与同考法检验；支持 A4 护眼打印</p>
      </div>
      <div class="flex flex-wrap gap-2">
        <button
          v-if="mistakes.length"
          @click="printMode = !printMode"
          class="px-3.5 py-2 rounded-xl border text-xs font-semibold transition cursor-pointer"
          :class="printMode ? 'bg-[#17261f] text-white border-[#17261f]' : 'bg-white border-[#dfe6e1] hover:border-[#1f6f54] text-[#17261f]'"
        >
          {{ printMode ? '← 返回错题详情' : '🖨 打印 A4 错题卷' }}
        </button>
        <button
          @click="emit('open-upload')"
          class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-sm hover:opacity-95 cursor-pointer"
        >
          📷 扫码 / 拍照录新卷
        </button>
      </div>
    </div>

    <!-- A4 空白错题重做卷打印预览与配置视图 -->
    <div v-if="printMode" class="space-y-4">
      <div class="no-print bg-white border border-[#dfe6e1] rounded-2xl p-4 flex flex-wrap items-center gap-3 text-xs">
        <div class="flex items-center gap-1.5">
          <span class="font-semibold text-[#607268]">打印范围：</span>
          <select v-model="printScope" class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]">
            <option value="pending">全部未通关错题（推荐）</option>
            <option value="current_exam">仅当前选中这一期试卷</option>
            <option value="all">全部错题卡</option>
          </select>
        </div>

        <label class="inline-flex items-center gap-1.5 cursor-pointer">
          <input type="checkbox" v-model="printIncludeOrigin" class="accent-[#1f6f54]" />
          <span>包含原错题图</span>
        </label>
        <label class="inline-flex items-center gap-1.5 cursor-pointer">
          <input type="checkbox" v-model="printIncludeChecks" class="accent-[#1f6f54]" />
          <span>附带同考法 3 题</span>
        </label>
        <label class="inline-flex items-center gap-1.5 cursor-pointer">
          <input type="checkbox" v-model="printIncludeAnswers" class="accent-[#1f6f54]" />
          <span>末尾另起一页附参考答案</span>
        </label>
        <label v-if="printIncludeAnswers" class="inline-flex items-center gap-1.5 cursor-pointer">
          <input type="checkbox" v-model="printIncludeSteps" class="accent-[#1f6f54]" />
          <span>附详细解答过程</span>
        </label>

        <span class="text-[#607268] ml-auto">共 <b>{{ printMistakes.length }}</b> 组错题</span>
        <button
          @click="doPrint"
          :disabled="!printMistakes.length"
          class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white font-semibold hover:opacity-95 disabled:opacity-40 cursor-pointer"
        >
          🖨 立即打印 / 另存为 PDF
        </button>
      </div>

      <!-- 实际 A4 纸张输出区 -->
      <div class="print-only-sheet max-w-[210mm] mx-auto bg-white border border-[#dfe6e1] rounded-2xl p-8 shadow-sm space-y-6">
        <div class="border-b-2 border-[#141f1a] pb-3 flex items-end justify-between">
          <div>
            <h1 class="text-xl font-extrabold tracking-tight">八年级上数学 · 错题重做与同考法巩固卷（A4 空白版）</h1>
            <div class="text-xs text-[#555] mt-1">
              姓名：____________　　日期：{{ todayStr }}　　得分 / 通关：______ / {{ printMistakes.length }}
            </div>
          </div>
          <div class="text-[11px] text-[#666]">LearnBox 生成 · 空白卷已自动隐藏解析</div>
        </div>

        <div v-if="!printMistakes.length" class="py-10 text-center text-xs text-[#607268]">
          当前筛选范围内没有需要打印的错题（太棒了，都通关啦！）。
        </div>

        <div v-for="(m, mi) in printMistakes" :key="m.id" class="space-y-4 pb-4 border-b border-dashed border-[#cbd5e1] last:border-0">
          <!-- 原错题 -->
          <div v-if="printIncludeOrigin" class="print-item space-y-2">
            <div class="text-xs font-bold flex items-center gap-2">
              <span class="px-1.5 py-0.5 rounded bg-[#141f1a] text-white">第 {{ mi + 1 }} 组 · 原错题</span>
              <span>{{ m.id }} {{ m.qno }}</span>
              <span class="text-[#555] font-normal">考点：{{ m.kp }} {{ m.kp_name }}</span>
            </div>
            <img v-if="m.img_url" :src="m.img_url" class="max-w-[92%] max-h-[260px] object-contain border border-[#e5e7eb] rounded" alt="原题" />
            <template v-else-if="m.stem_txt">
              <div class="text-xs text-[#17261f] math-rich" v-html="renderMathHtml(m.stem_txt)"></div>
              <div v-if="m.svg_code" class="py-1 max-w-[320px]" v-html="m.svg_code"></div>
            </template>
            <div class="h-14 border-b border-dotted border-[#cbd5e1]"></div>
          </div>

          <!-- 同考法检验题 -->
          <template v-if="printIncludeChecks && m.checks?.length">
            <div v-for="(ck, ci) in m.checks" :key="ck.qid" class="print-item pl-3 border-l-2 border-[#94a3b8] space-y-1.5">
              <div class="text-xs font-semibold text-[#1e293b]">
                {{ mi + 1 }}.{{ ci + 1 }} 【同考法检验 {{ ci + 1 }}】
                <span class="font-normal text-[#64748b]">（{{ ck.year }} {{ ck.kp }} {{ ck.kp_name }} · {{ ck.section }}第{{ ck.num }}题）</span>
              </div>
              <img
                v-for="u in ck.q_images"
                :key="u"
                :src="u"
                class="max-w-[92%] max-h-[240px] object-contain border border-[#e5e7eb] rounded"
                alt="同考法题"
              />
              <div v-if="!ck.q_images?.length && ck.stem_txt" class="text-xs text-[#17261f] math-rich" v-html="renderMathHtml(ck.stem_txt)"></div>
              <div v-if="ck.svg_code" class="py-1 max-w-[320px]" v-html="ck.svg_code"></div>
              <div class="h-16 border-b border-dotted border-[#cbd5e1]"></div>
            </div>
          </template>
        </div>

        <!-- 可选：末尾单独分页的参考答案与详细解答页 -->
        <div v-if="printIncludeAnswers && printMistakes.length" class="print-page-break space-y-3.5 pt-2">
          <h2 class="text-base font-extrabold border-b border-[#141f1a] pb-1.5">
            {{ printIncludeSteps ? '参考答案与分步详解页（家长自留）' : '参考答案核对页（家长自留）' }}
          </h2>
          <div v-for="(m, mi) in printMistakes" :key="'ans-' + m.id" class="print-item text-xs space-y-2 pb-3 border-b border-[#e5e7eb] last:border-0">
            <div class="math-rich">
              <b>第 {{ mi + 1 }} 组（{{ m.id }} · {{ m.kp }} {{ m.kp_name }}）原题正解：</b>
              <span class="font-bold text-[#1f6f54]" v-html="renderMathHtml(m.correct_ans || '见下方步骤')"></span>
            </div>
            <ol v-if="printIncludeSteps && m.steps?.length" class="list-decimal pl-5 space-y-0.5 text-[#334155] math-rich">
              <li v-for="(st, si) in m.steps" :key="si" v-html="renderMathHtml(st)"></li>
            </ol>
            <div v-if="printIncludeChecks && m.checks?.length" class="pl-3 space-y-2 border-l-2 border-[#cbd5e1]">
              <div v-for="(ck, ci) in m.checks" :key="ck.qid" class="space-y-1">
                <div class="math-rich text-[#1e293b]">
                  <b>{{ mi + 1 }}.{{ ci + 1 }} 同考法检验答案：</b>
                  <span class="font-semibold text-[#1f6f54]" v-html="renderMathHtml(ck.answer_txt || ck.answer_safe || '见下方解答过程')"></span>
                </div>
                <ol v-if="printIncludeSteps && formatCheckSteps(ck).length" class="list-decimal pl-5 space-y-0.5 text-[#475569] math-rich">
                  <li v-for="(cst, csi) in formatCheckSteps(ck)" :key="csi" v-html="renderMathHtml(cst)"></li>
                </ol>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="loading" class="py-12 text-center text-xs text-[#607268]">正在加载错题本…</div>

    <div v-else-if="!mistakes.length" class="bg-white border border-dashed border-[#cbd5e1] rounded-2xl p-12 text-center space-y-3">
      <div class="text-4xl">📷</div>
      <div class="text-sm font-bold">当前孩子还没有错题卡</div>
      <p class="text-xs text-[#607268]">直接用手机拍照上传试卷，或从「历年真题库」一键收入错题。</p>
      <button @click="emit('open-upload')" class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer">
        立即拍照上传
      </button>
    </div>

    <div v-else class="grid lg:grid-cols-[290px_1fr] gap-4 items-start">
      <!-- 左侧按期分组目录 -->
      <div class="bg-white border border-[#dfe6e1] rounded-2xl p-3 lg:sticky lg:top-4 max-h-[82vh] flex flex-col">
        <div class="flex flex-wrap gap-1.5 pb-2.5 border-b border-[#e6ece8]">
          <button
            v-for="[val, lab] in [['','全部'], ['new','待检验'], ['doing','检验中'], ['pass','已通关'], ['teach','建议重讲']]"
            :key="val"
            @click="statusFilter = val"
            class="text-[11px] px-2 py-1 rounded-lg border cursor-pointer transition"
            :class="statusFilter === val ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-semibold' : 'border-[#dfe6e1] hover:bg-[#e8f3ee]'"
          >
            {{ lab }}
          </button>
        </div>

        <div class="overflow-y-auto mt-2.5 space-y-3 pr-0.5 flex-1">
          <div v-for="g in grouped" :key="g.exam.id">
            <div class="text-[11px] font-bold text-[#607268] px-1.5 mb-1.5 flex items-center gap-1.5">
              <span class="px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 whitespace-nowrap shrink-0">{{ g.exam.date }}</span>
              <span class="truncate min-w-0">{{ g.exam.title }}</span>
            </div>
            <button
              v-for="m in g.items"
              :key="m.id"
              @click="selectMistake(m.id)"
              class="w-full text-left p-2.5 mb-1.5 rounded-xl border transition cursor-pointer"
              :class="m.id === current?.id ? 'border-[#1f6f54] bg-[#e8f3ee]' : 'border-[#e6ece8] hover:border-[#1f6f54]'"
            >
              <div class="flex items-center gap-1.5 text-xs">
                <b class="font-mono text-[#1f6f54]">{{ m.id }}</b>
                <span class="truncate">{{ m.qno }}</span>
                <span class="ml-auto text-[10px] px-1.5 py-0.5 rounded-full border shrink-0" :class="badgeClass(m.status)">
                  {{ badgeText(m) }}
                </span>
              </div>
              <div class="text-[11px] text-[#607268] mt-1 truncate">{{ m.kp }} {{ m.kp_name }}</div>
            </button>
          </div>
        </div>
      </div>

      <!-- 右侧错题详情卡 -->
      <div v-if="current" class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-4 min-w-0">
        <!-- 卡片头 -->
        <div class="flex flex-wrap items-center gap-2 pb-3 border-b border-[#e6ece8]">
          <span class="px-2 py-0.5 rounded-md bg-[#1f6f54] text-white font-mono text-xs font-bold">{{ current.id }}</span>
          <b class="text-base">{{ current.qno }}</b>
          <button
            @click="emit('jump-kp', current.kp)"
            class="text-xs px-2.5 py-1 rounded-lg bg-[#e8f3ee] text-[#1f6f54] font-semibold hover:underline cursor-pointer"
          >
            📖 打开知识点精讲 · {{ current.kp }} {{ current.kp_name }} →
          </button>
          <span v-if="current.teach" class="text-xs px-2 py-0.5 rounded-md bg-amber-50 text-amber-800 border border-amber-200 font-semibold">
            建议重讲
          </span>
          <span v-if="!current.guard_passed" class="text-xs px-2 py-0.5 rounded-md bg-red-50 text-red-700 border border-red-200">
            ⚠️ 护栏提醒：含 {{ current.guard_hits.join('、') }}
          </span>
          <span class="ml-auto text-xs px-2.5 py-0.5 rounded-full border font-semibold" :class="badgeClass(current.status)" :title="badgeHint(current)">
            {{ badgeText(current) }}
          </span>
        </div>

        <!-- 顶部通栏：原错题（原卷裁剪图 或 题库文字题干+SVG）+ 作答与答案对比，彻底告别左侧下方大块留白 -->
        <div class="space-y-4">
          <div class="rounded-xl border border-[#dfe6e1] bg-[#f9faf9] p-4 space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-xs font-bold text-[#1f6f54]">
                {{ current.img_url ? '📷 原错题实拍裁剪（点击可高清放大）' : '📝 原错题题干（来自内置题库）' }}
              </span>
              <div class="flex flex-wrap items-center gap-2 text-xs">
                <span class="px-2.5 py-1 rounded-lg bg-red-50 border border-red-200/70 text-red-700 math-rich">
                  <b>孩子作答：</b><span v-html="renderMathHtml(current.student_ans || '未填')"></span>
                </span>
                <span class="px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-200/80 text-emerald-700 math-rich">
                  <b>正确答案：</b><span class="font-semibold" v-html="renderMathHtml(current.correct_ans || '见下方步骤')"></span>
                </span>
              </div>
            </div>

            <div v-if="current.img_url" class="flex justify-center bg-white rounded-xl border border-[#e6ece8] p-2">
              <img
                :src="current.img_url"
                @click="emit('zoom-img', current.img_url)"
                class="max-w-full max-h-[280px] object-contain rounded-lg cursor-zoom-in"
                alt="错题原图"
              />
            </div>
            <div v-else-if="current.rich?.stem_tagged || current.stem_txt" class="p-3.5 rounded-xl bg-white border border-[#e6ece8] space-y-2.5">
              <div
                class="text-xs md:text-sm text-[#17261f] leading-relaxed math-rich"
                v-html="renderMathHtml(current.rich?.stem_tagged || current.stem_txt)"
              ></div>
              <div v-if="current.svg_code" class="pt-1" v-html="current.svg_code"></div>
            </div>
            <div v-else class="p-6 rounded-xl border border-dashed border-[#cbd5e1] text-center text-xs text-[#607268] bg-white">
              暂无原卷截图
            </div>
          </div>

          <!-- 三栏横排错因诊断（宽屏一屏尽收眼底） -->
          <div class="grid md:grid-cols-3 gap-3 text-xs md:text-sm leading-relaxed">
            <div v-if="current.wrong_txt" class="p-3.5 rounded-xl border-l-4 border-red-400 bg-[#f9faf9]">
              <div class="text-xs font-bold text-red-700 mb-1">错在哪 / 高频易错点</div>
              <div class="text-xs md:text-sm math-rich" v-html="renderMathHtml(current.wrong_txt)"></div>
            </div>

            <div v-if="current.why_txt" class="p-3.5 rounded-xl border-l-4 border-amber-400 bg-[#f9faf9]">
              <div class="text-xs font-bold text-amber-800 mb-1">为什么错 / 破题关键</div>
              <div class="text-xs md:text-sm math-rich" v-html="renderMathHtml(current.why_txt)"></div>
            </div>

            <div v-if="current.fix_txt" class="p-3.5 rounded-xl border-l-4 border-emerald-500 bg-[#f9faf9]">
              <div class="text-xs font-bold text-emerald-800 mb-1">下次怎么改 / 学霸思路</div>
              <div class="text-xs md:text-sm math-rich" v-html="renderMathHtml(current.fix_txt)"></div>
            </div>
          </div>

          <!-- 全宽五步剥洋葱解析 / 解题步骤 -->
          <QuestionOnionCard
            v-if="current.rich?.deductions?.length"
            :rich="current.rich"
            :answer-txt="current.correct_ans"
            :default-open="true"
            @jump-kp="(k) => emit('jump-kp', k)"
          />
          <div v-else-if="current.steps?.length" class="p-4 rounded-xl border-l-4 border-blue-500 bg-[#f9faf9]">
            <div class="text-xs font-bold text-blue-800 mb-1.5">解题步骤（仅用八上工具）</div>
            <ol class="list-decimal pl-5 space-y-1.5 text-xs md:text-sm math-rich">
              <li v-for="(s, idx) in current.steps" :key="idx" v-html="renderMathHtml(s)"></li>
            </ol>
          </div>
        </div>

        <!-- 同考法检验通关 -->
        <div class="pt-4 border-t border-dashed border-[#dfe6e1] space-y-3">
          <div class="flex flex-wrap items-center gap-2">
            <b class="text-sm text-[#1f6f54]">检验 · 同考法 {{ current.checks.length }} 题</b>
            <span class="text-xs px-2.5 py-0.5 rounded-full bg-[#e8f3ee] text-[#1f6f54]">
              已做 {{ current.done_count }}/{{ current.checks.length }} · 对 {{ current.ok_count }}
            </span>
            <span class="text-xs text-[#607268]">考法：{{ current.kaofa }}（全部点「做对了」即从待检验自动通关）</span>
          </div>

          <div class="space-y-3">
            <div
              v-for="(q, idx) in current.checks"
              :key="q.qid"
              class="rounded-xl border border-[#e6ece8] overflow-hidden"
            >
              <div class="px-3.5 py-2 bg-[#f9faf9] border-b border-[#e6ece8] flex flex-wrap items-center gap-2 text-xs">
                <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white font-bold">同考法 {{ idx + 1 }}</span>
                <span v-if="q.kp !== current.kp" class="px-1.5 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200 font-semibold">同章关联 · {{ q.kp }}</span>
                <span class="px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 font-semibold">{{ q.year }}</span>
                <span class="text-[#607268] truncate flex-1">{{ q.exam }} · {{ q.section }}第{{ q.num }}题</span>
                <div class="flex gap-1.5">
                  <button
                    @click="markCheck(current, q, 'ok')"
                    class="px-2.5 py-1 rounded-lg border text-xs cursor-pointer transition"
                    :class="q.my_result === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-bold' : 'bg-white border-[#dfe6e1] hover:border-emerald-500'"
                  >
                    做对了
                  </button>
                  <button
                    @click="markCheck(current, q, 'no')"
                    class="px-2.5 py-1 rounded-lg border text-xs cursor-pointer transition"
                    :class="q.my_result === 'no' ? 'bg-red-600 text-white border-red-600 font-bold' : 'bg-white border-[#dfe6e1] hover:border-red-500'"
                  >
                    又错了
                  </button>
                </div>
              </div>

              <div class="p-3.5 space-y-2">
                <img
                  v-for="u in q.q_images"
                  :key="u"
                  :src="u"
                  loading="lazy"
                  @click="emit('zoom-img', u)"
                  class="max-w-full rounded-lg border border-[#e6ece8] bg-white cursor-zoom-in"
                  alt="同考法真题"
                />
                <div
                  v-if="!q.q_images?.length && (q.rich?.stem_tagged || q.stem_txt)"
                  class="p-3 rounded-lg border border-[#e6ece8] bg-[#f9faf9] text-xs md:text-sm text-[#17261f] math-rich"
                  v-html="renderMathHtml(q.rich?.stem_tagged || q.stem_txt)"
                ></div>
                <div v-if="q.svg_code" class="py-1" v-html="q.svg_code"></div>
                <QuestionOnionCard
                  v-if="q.rich?.deductions?.length"
                  :rich="q.rich"
                  :answer-txt="q.answer_txt"
                  @jump-kp="(k) => emit('jump-kp', k)"
                />
                <details v-else class="text-xs">
                  <summary class="cursor-pointer text-[#2563eb] font-semibold select-none">看答案与分步解析</summary>
                  <div class="mt-2 space-y-2">
                    <div v-if="q.answer_txt || q.answer_safe" class="px-2.5 py-1 rounded bg-emerald-50 text-emerald-800 font-semibold inline-block math-rich">
                      答案：<span v-html="renderMathHtml(q.answer_txt || q.answer_safe)"></span>
                    </div>
                    <img
                      v-for="su in q.sol_images"
                      :key="su"
                      :src="su"
                      loading="lazy"
                      @click="emit('zoom-img', su)"
                      class="max-w-full rounded-lg border border-[#e6ece8] bg-white cursor-zoom-in"
                      alt="答案与解析"
                    />
                    <div
                      v-if="!q.sol_images?.length && q.analysis_txt"
                      class="p-2.5 rounded-lg bg-[#f9faf9] text-[#475569] leading-relaxed math-rich"
                      v-html="renderMathHtml(q.analysis_txt)"
                    ></div>
                  </div>
                </details>
              </div>
            </div>
          </div>

          <!-- 同考点 / 同章备选池（按需分页加载） -->
          <div class="rounded-xl border border-[#dfe6e1] overflow-hidden">
            <button
              @click="togglePool"
              class="w-full px-4 py-3 bg-[#f9faf9] hover:bg-[#e8f3ee] flex items-center justify-between text-xs font-semibold cursor-pointer transition"
            >
              <span>{{ poolOpen ? '▾' : '▸' }} 同考点 / 同章备选加练池 · 「{{ current.kp }} {{ current.kp_name }}」（按需加载）</span>
              <span class="text-[#1f6f54]">{{ poolOpen ? '收起' : '展开加练' }}</span>
            </button>
            <div v-if="poolOpen" class="p-4 space-y-3 border-t border-[#e6ece8]">
              <div v-if="poolLoading" class="text-center text-xs text-[#607268] py-4">加载备选题中…</div>
              <div v-else-if="!poolItems.length" class="text-center text-xs text-[#607268] py-4">当前考点与本章全部例题均已列入上方同考法检验。</div>
              <div v-else class="space-y-3">
                <div v-for="pq in poolItems" :key="pq.qid" class="p-3.5 rounded-xl border border-[#e6ece8] bg-[#f9faf9] space-y-2">
                  <div class="text-xs text-[#607268] flex flex-wrap items-center gap-1.5">
                    <b class="text-blue-700">{{ pq.year }}</b>
                    <span class="px-1.5 py-0.5 rounded bg-white border border-[#dfe6e1] text-[#1f6f54] font-mono">{{ pq.kp }}</span>
                    <span>{{ pq.exam }} · {{ pq.section }}第{{ pq.num }}题</span>
                  </div>
                  <img
                    v-for="u in pq.q_images"
                    :key="u"
                    :src="u"
                    loading="lazy"
                    @click="emit('zoom-img', u)"
                    class="max-w-full rounded-lg border border-[#e6ece8] bg-white cursor-zoom-in"
                    alt="备选题"
                  />
                  <div
                    v-if="!pq.q_images?.length && (pq.rich?.stem_tagged || pq.stem_txt)"
                    class="p-3 rounded-lg border border-[#e6ece8] bg-white text-xs md:text-sm text-[#17261f] math-rich"
                    v-html="renderMathHtml(pq.rich?.stem_tagged || pq.stem_txt)"
                  ></div>
                  <div v-if="pq.svg_code" class="py-1" v-html="pq.svg_code"></div>
                  <QuestionOnionCard
                    v-if="pq.rich?.deductions?.length"
                    :rich="pq.rich"
                    :answer-txt="pq.answer_txt"
                    @jump-kp="(k) => emit('jump-kp', k)"
                  />
                  <details v-else class="text-xs">
                    <summary class="cursor-pointer text-[#2563eb] font-semibold">看答案与解析</summary>
                    <div class="mt-2 space-y-2">
                      <div v-if="pq.answer_txt || pq.answer_safe" class="px-2.5 py-1 rounded bg-emerald-50 text-emerald-800 font-semibold inline-block math-rich">
                        答案：<span v-html="renderMathHtml(pq.answer_txt || pq.answer_safe)"></span>
                      </div>
                      <img
                        v-for="su in pq.sol_images"
                        :key="su"
                        :src="su"
                        loading="lazy"
                        @click="emit('zoom-img', su)"
                        class="mt-1.5 max-w-full rounded-lg border border-[#e6ece8] bg-white cursor-zoom-in"
                        alt="解析"
                      />
                      <div
                        v-if="!pq.sol_images?.length && pq.analysis_txt"
                        class="p-2.5 rounded-lg bg-white text-[#475569] leading-relaxed math-rich"
                        v-html="renderMathHtml(pq.analysis_txt)"
                      ></div>
                    </div>
                  </details>
                </div>
                <div v-if="poolTotal > 8" class="flex items-center justify-center gap-3 text-xs pt-1">
                  <button @click="loadPool(poolPage - 1)" :disabled="poolPage <= 1" class="px-3 py-1 rounded-lg border border-[#dfe6e1] disabled:opacity-40 cursor-pointer">上一页</button>
                  <span>第 {{ poolPage }} / {{ Math.ceil(poolTotal / 8) }} 页</span>
                  <button @click="loadPool(poolPage + 1)" :disabled="poolPage * 8 >= poolTotal" class="px-3 py-1 rounded-lg border border-[#dfe6e1] disabled:opacity-40 cursor-pointer">下一页</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
