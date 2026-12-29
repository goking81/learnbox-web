<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import QuestionOnionCard from './QuestionOnionCard.vue'
import ExamQuestionPaper from './ExamQuestionPaper.vue'
import CropBoxEditor from './CropBoxEditor.vue'

const props = defineProps({
  studentId: Number,
  subject: { type: String, default: '数学' },
  initialKp: { type: String, default: '' },
  initialMistakeId: { type: String, default: '' },
})
const emit = defineEmits(['zoom-img', 'jump-kp', 'open-upload', 'changed', 'clear-filter'])

const exams = ref([])
const mistakes = ref([])
const statusFilter = ref('')
const kpFilter = ref(props.initialKp || '')
const activeId = ref(props.initialMistakeId || '')
const loading = ref(true)
const loadError = ref('')
const listCollapsed = ref(false)
let loadSeq = 0

function clearKpFilter() {
  kpFilter.value = ''
  emit('clear-filter')
}

// 备选池按需懒加载状态
const poolOpen = ref(false)
const poolPage = ref(1)
const poolPageSize = 6
const poolTotal = ref(0)
const poolItems = ref([])
const poolLoading = ref(false)
const poolSource = ref('auto') // 'auto' | 'raw' | 'clean'
const poolRawAvailable = ref(false)
const poolRawTotal = ref(0)
const poolCleanTotal = ref(0)

// A4 空白错题重做卷打印状态
const printMode = ref(false)
const printScope = ref('pending') // 'pending' 未通关 | 'current_exam' 当前这一期 | 'all' 全部
const printIncludeOrigin = ref(true)
const printCleanStem = ref(true) // 纯文字题优先印纯净无红叉题干
const printIncludeChecks = ref(true)
const printIncludeAnswers = ref(true)
const printIncludeSteps = ref(true)

// 已入库错题事后重裁 / 编辑 / 删除状态
const recropOpen = ref(false)
const recropSaving = ref(false)
const recropErr = ref('')
const editOpen = ref(false)
const editSaving = ref(false)
const editErr = ref('')
const editForm = ref(null)
const deleting = ref(false)

function openRecrop() {
  if (!current.value?.can_recrop) return
  recropErr.value = ''
  recropOpen.value = true
}

async function onRecropConfirm({ box, pagePath }) {
  if (!current.value) return
  recropSaving.value = true
  recropErr.value = ''
  try {
    const res = await api.recropMistake(current.value.id, {
      box,
      source_page_path: pagePath,
    })
    current.value.img_url = res.img_url
    current.value.crop_box = res.crop_box
    current.value.source_page_path = res.source_page_path
    current.value.source_page_url = res.source_page_url
    recropOpen.value = false
  } catch (err) {
    recropErr.value = err?.message || '重裁失败，请重试'
  } finally {
    recropSaving.value = false
  }
}

function openEdit() {
  const m = current.value
  if (!m) return
  editErr.value = ''
  editForm.value = {
    qno: m.qno || '',
    kp: m.kp || '',
    stem_txt: m.stem_txt || '',
    has_figure: !!m.has_figure,
    kaofa: m.kaofa || '',
    student_ans: m.student_ans || '',
    correct_ans: m.correct_ans || '',
    wrong_txt: m.wrong_txt || '',
    why_txt: m.why_txt || '',
    fix_txt: m.fix_txt || '',
    stepsText: (m.steps || []).join('\n'),
    teach: !!m.teach,
    rematch_checks: false,
  }
  editOpen.value = true
}

async function saveEdit() {
  if (!current.value || !editForm.value) return
  editSaving.value = true
  editErr.value = ''
  try {
    const f = editForm.value
    await api.updateMistake(current.value.id, {
      qno: f.qno.trim() || current.value.qno,
      kp: f.kp.trim() || current.value.kp,
      stem_txt: f.stem_txt.trim(),
      has_figure: !!f.has_figure,
      kaofa: f.kaofa.trim(),
      student_ans: f.student_ans.trim(),
      correct_ans: f.correct_ans.trim(),
      wrong_txt: f.wrong_txt.trim(),
      why_txt: f.why_txt.trim(),
      fix_txt: f.fix_txt.trim(),
      steps: (f.stepsText || '').split('\n').map((s) => s.trim()).filter(Boolean),
      teach: !!f.teach,
      rematch_checks: !!f.rematch_checks,
    })
    editOpen.value = false
    await load()
    emit('changed')
  } catch (err) {
    editErr.value = err?.message || '保存失败，请重试'
  } finally {
    editSaving.value = false
  }
}

async function deleteCurrentMistake() {
  const m = current.value
  if (!m || deleting.value) return
  if (!window.confirm(`确认删除错题「${m.id} ${m.qno}」吗？\n删除后将移除本题裁剪图与做题记录（原整页试卷仍会保留）。`)) {
    return
  }
  deleting.value = true
  try {
    await api.deleteMistake(m.id)
    await load()
    emit('changed')
  } catch (err) {
    window.alert(`删除失败：${err?.message || err}`)
  } finally {
    deleting.value = false
  }
}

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
    if (kpFilter.value && m.kp !== kpFilter.value) return false
    if (!statusFilter.value) return true
    if (statusFilter.value === 'teach') return m.teach
    return m.status === statusFilter.value
  })
})

function parseQnoNum(qno) {
  const s = String(qno || '').trim()
  const m = s.match(/第\s*(\d+)/) || s.match(/(\d+)/)
  const main = m ? parseInt(m[1], 10) : 9999
  let sub = 0
  if (m) {
    const rest = s.slice((m.index || 0) + m[0].length)
    const ms = rest.match(/[（(]\s*(\d+)\s*[）)]|第\s*(\d+)\s*小?问/)
    if (ms) sub = parseInt(ms[1] || ms[2] || '0', 10)
  }
  return [main, sub, s]
}

function cmpMistakeByQno(a, b) {
  const [ma, sa, ta] = parseQnoNum(a.qno)
  const [mb, sb, tb] = parseQnoNum(b.qno)
  if (ma !== mb) return ma - mb
  if (sa !== sb) return sa - sb
  return ta.localeCompare(tb, 'zh-CN')
}

const grouped = computed(() => {
  const byEx = new Map()
  const exMap = Object.fromEntries(exams.value.map((e) => [e.id, e]))
  for (const m of filtered.value) {
    if (!byEx.has(m.exam_id)) {
      byEx.set(m.exam_id, { exam: exMap[m.exam_id] || { id: m.exam_id, date: m.created_at, title: m.exam_id }, items: [] })
    }
    byEx.get(m.exam_id).items.push(m)
  }
  for (const g of byEx.values()) {
    g.items.sort(cmpMistakeByQno)
  }
  return Array.from(byEx.values())
})

const orderedFiltered = computed(() => grouped.value.flatMap((g) => g.items))
const current = computed(() => orderedFiltered.value.find((m) => m.id === activeId.value) || orderedFiltered.value[0] || null)
const currentIdx = computed(() => orderedFiltered.value.findIndex((m) => m.id === current.value?.id))

function stepMistake(delta) {
  const list = orderedFiltered.value
  if (!list.length) return
  const next = list[(currentIdx.value + delta + list.length) % list.length]
  if (next) selectMistake(next.id)
}

async function load() {
  const seq = ++loadSeq
  loading.value = true
  loadError.value = ''
  try {
    const res = await api.listMistakes(props.studentId, props.subject)
    if (seq !== loadSeq) return
    exams.value = res.exams || []
    mistakes.value = res.mistakes || []
    if (props.initialMistakeId && mistakes.value.some((m) => m.id === props.initialMistakeId)) {
      activeId.value = props.initialMistakeId
    } else if (!filtered.value.some((m) => m.id === activeId.value)) {
      activeId.value = filtered.value[0]?.id || mistakes.value[0]?.id || ''
    }
  } catch (err) {
    if (seq !== loadSeq) return
    loadError.value = err?.message || '网络连接波动，暂未加载到错题本'
  } finally {
    if (seq === loadSeq) loading.value = false
  }
}

function selectMistake(id) {
  activeId.value = id
  poolOpen.value = false
  poolItems.value = []
  poolPage.value = 1
  poolSource.value = 'auto'
  poolRawAvailable.value = false
  poolRawTotal.value = 0
  poolCleanTotal.value = 0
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
  m.status = m.manual_pass || (m.checks.length && m.ok_count === m.checks.length) ? 'pass' : m.done_count > 0 ? 'doing' : 'new'
  emit('changed')
}

async function toggleManualPass(m) {
  if (!m) return
  const nextManual = !m.manual_pass
  await api.saveAttempt({
    student_id: props.studentId,
    target_type: 'mistake_manual_pass',
    target_id: m.id,
    mistake_id: m.id,
    result: nextManual ? 'ok' : '',
  })
  m.manual_pass = nextManual
  m.status = nextManual || (m.checks.length && m.ok_count === m.checks.length) ? 'pass' : m.done_count > 0 ? 'doing' : 'new'
  emit('changed')
}

async function togglePool() {
  if (!current.value) return
  poolOpen.value = !poolOpen.value
  if (poolOpen.value && !poolItems.value.length) {
    await loadPool(1, 'auto')
  }
}

async function loadPool(p, src = poolSource.value) {
  if (!current.value) return
  poolLoading.value = true
  poolPage.value = p
  try {
    const res = await api.getMistakePool(current.value.id, p, src)
    poolSource.value = res.source || 'clean'
    poolRawAvailable.value = !!res.raw_available
    poolRawTotal.value = res.raw_total || 0
    poolCleanTotal.value = res.clean_total || 0
    poolTotal.value = res.total || 0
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
  if (m.status === 'pass') return m.manual_pass ? '已通关·手动' : '已通关'
  if (m.status === 'doing') return `检验中 ${m.done_count}/${m.checks.length}`
  return '待检验'
}
function badgeHint(m) {
  if (m.status === 'pass') {
    return m.manual_pass
      ? '已由家长/孩子手动确认过关（可随时点击撤销）'
      : '同考法检验题已全部做对，本题已通关'
  }
  if (m.status === 'doing') return '已完成部分同考法检验题，全部做对后自动通关，也可手动确认过关'
  return '可完成下方同考法检验题自动通关，或直接点击「✓ 手动确认过关」'
}

watch(() => [props.initialKp, props.initialMistakeId], ([kp, mid]) => {
  kpFilter.value = kp || ''
  if (kp || mid) {
    statusFilter.value = ''
    printMode.value = false
  }
  if (mid && mistakes.value.some((m) => m.id === mid)) {
    activeId.value = mid
  } else if (filtered.value.length) {
    activeId.value = filtered.value[0].id
  }
})
watch(() => [props.studentId, props.subject], load)
onMounted(load)
defineExpose({ reload: load })
</script>

<template>
  <div class="max-w-[1400px] mx-auto space-y-4">
    <div class="no-print flex flex-wrap items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">{{ subject }}错题攻克 · 错因诊断 + 同考法检验通关</h2>
        <p class="text-xs text-[#607268] mt-0.5">做题记录按学科隔离直存本地不丢失；每道错题配完整题干/原图、解答过程与同考法检验；支持 A4 护眼打印</p>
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
          <span>包含原错题</span>
        </label>
        <label v-if="printIncludeOrigin" class="inline-flex items-center gap-1.5 cursor-pointer" title="纯计算/填空/方程题直接印干净无红叉印刷题干，彻底告别红叉干扰">
          <input type="checkbox" v-model="printCleanStem" class="accent-[#1f6f54]" />
          <span>纯文字题印无红叉干净版</span>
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
            <h1 class="text-xl font-extrabold tracking-tight">八年级上{{ subject }} · 错题重做与同考法巩固卷（A4 空白版）</h1>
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
            <!-- 纯文字题优先印无红叉干净排版题干；含图题印题干+原图；无文字题干时回退原图 -->
            <template v-if="printCleanStem && m.stem_txt && !m.has_figure">
              <div class="text-xs text-[#17261f] math-rich" v-html="renderMathHtml(m.stem_txt)"></div>
              <div v-if="m.svg_code" class="py-1 max-w-[320px]" v-html="m.svg_code"></div>
            </template>
            <template v-else-if="printCleanStem && m.stem_txt && m.has_figure">
              <div class="text-xs text-[#17261f] math-rich" v-html="renderMathHtml(m.stem_txt)"></div>
              <img v-if="m.img_url" :src="m.img_url" class="max-w-[92%] max-h-[240px] object-contain border border-[#e5e7eb] rounded" alt="原题图" />
              <div v-else-if="m.svg_code" class="py-1 max-w-[320px]" v-html="m.svg_code"></div>
            </template>
            <img v-else-if="m.img_url" :src="m.img_url" class="max-w-[92%] max-h-[260px] object-contain border border-[#e5e7eb] rounded" alt="原题" />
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

    <div v-else-if="loading && !mistakes.length" class="py-12 text-center text-xs text-[#607268]">正在加载错题本…</div>

    <div v-else-if="loadError && !mistakes.length" class="bg-white border border-amber-200 rounded-2xl p-8 text-center space-y-3">
      <div class="text-sm font-bold text-[#17261f]">网络波动，暂未加载到{{ subject }}错题本</div>
      <div class="text-xs text-[#607268]">{{ loadError }}</div>
      <button @click="load" class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer">
        🔄 重新加载
      </button>
    </div>

    <div v-else-if="!mistakes.length" class="bg-white border border-dashed border-[#cbd5e1] rounded-2xl p-12 text-center space-y-3">
      <div class="text-4xl">📷</div>
      <div class="text-sm font-bold">当前孩子还没有错题卡</div>
      <p class="text-xs text-[#607268]">直接用手机拍照上传试卷，或从「历年真题库」一键收入错题。</p>
      <button @click="emit('open-upload')" class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer">
        立即拍照上传
      </button>
    </div>

    <div v-else class="space-y-3">
      <!-- 按考点筛选提示条（由复习地图 / 知识点精讲直达跳转时出现） -->
      <div
        v-if="kpFilter"
        class="no-print px-4 py-2.5 rounded-xl bg-red-50/80 border border-red-200 flex flex-wrap items-center justify-between gap-2 text-xs text-red-900"
      >
        <div class="flex items-center gap-2">
          <span>📌</span>
          <span>
            正在定向查看考点 <b class="font-mono px-1.5 py-0.5 rounded bg-white border border-red-200">{{ kpFilter }}</b>
            的错题（共 <b>{{ filtered.length }}</b> 题）
          </span>
        </div>
        <div class="flex items-center gap-2">
          <button
            @click="emit('jump-kp', kpFilter)"
            class="px-2.5 py-1 rounded-lg bg-white border border-[#cde3d7] text-[#1f6f54] font-semibold hover:bg-[#e8f3ee] cursor-pointer"
          >
            📖 回看 {{ kpFilter }} 精讲 →
          </button>
          <button
            @click="clearKpFilter"
            class="px-2.5 py-1 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 cursor-pointer"
          >
            × 查看全部错题
          </button>
        </div>
      </div>

      <div
        class="grid gap-4 items-start"
        :class="listCollapsed ? 'grid-cols-1' : 'lg:grid-cols-[290px_1fr]'"
      >
      <!-- 左侧按期分组目录（支持一键收起，给右侧看题腾出满屏空间） -->
      <div
        v-show="!listCollapsed"
        class="bg-white border border-[#dfe6e1] rounded-2xl p-3 lg:sticky lg:top-4 max-h-[82vh] flex flex-col"
      >
        <div class="flex items-center justify-between gap-2 pb-2 mb-2 border-b border-[#e6ece8]">
          <span class="text-xs font-bold text-[#607268]">错题目录（{{ orderedFiltered.length }} 题）</span>
          <button
            type="button"
            @click="listCollapsed = true"
            class="hidden lg:inline-flex items-center text-[11px] px-2 py-0.5 rounded-md border border-[#dfe6e1] text-[#607268] hover:border-[#1f6f54] hover:text-[#1f6f54] cursor-pointer"
            title="收起左侧错题目录，全宽专注看题"
          >
            ◀ 收起
          </button>
        </div>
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
          <template v-if="listCollapsed">
            <button
              type="button"
              @click="listCollapsed = false"
              class="text-xs px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] hover:text-[#1f6f54] font-semibold cursor-pointer"
            >
              ▶ 展开目录（{{ orderedFiltered.length }}）
            </button>
            <div v-if="orderedFiltered.length > 1" class="inline-flex items-center rounded-lg border border-[#dfe6e1] bg-[#f9faf9] overflow-hidden text-xs">
              <button type="button" @click="stepMistake(-1)" class="px-2 py-1 hover:bg-[#e8f3ee] cursor-pointer" title="上一题">‹</button>
              <span class="px-2 py-1 text-[11px] text-[#607268] border-x border-[#e6ece8]">{{ currentIdx + 1 }}/{{ orderedFiltered.length }}</span>
              <button type="button" @click="stepMistake(1)" class="px-2 py-1 hover:bg-[#e8f3ee] cursor-pointer" title="下一题">›</button>
            </div>
          </template>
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
          <div class="ml-auto flex flex-wrap items-center gap-1.5">
            <button
              v-if="current.can_recrop"
              @click="openRecrop"
              class="text-xs px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] hover:text-[#1f6f54] font-semibold cursor-pointer transition"
              title="截图截偏或漏掉题干？直接从原卷大图拖框重裁，不消耗 API"
            >
              ✂️ 重裁原图
            </button>
            <button
              @click="openEdit"
              class="text-xs px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] hover:text-[#1f6f54] font-semibold cursor-pointer transition"
            >
              ✏️ 编辑
            </button>
            <button
              @click="toggleManualPass(current)"
              class="text-xs px-2.5 py-1 rounded-lg border font-semibold cursor-pointer transition"
              :class="
                current.manual_pass
                  ? 'bg-emerald-600 text-white border-emerald-600 hover:opacity-90'
                  : current.status === 'pass'
                    ? 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100'
                    : 'bg-emerald-50 text-[#1f6f54] border-[#8fd1b5] hover:bg-[#1f6f54] hover:text-white'
              "
              :title="current.manual_pass ? '点击撤销手动过关状态' : '即使不做后面的同考法练习题，也可直接确认本题已掌握过关'"
            >
              {{ current.manual_pass ? '✓ 已手动过关（撤销）' : '✓ 确认过关' }}
            </button>
            <button
              @click="deleteCurrentMistake"
              :disabled="deleting"
              class="text-xs px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-red-400 hover:text-red-600 font-semibold cursor-pointer transition disabled:opacity-40"
            >
              🗑️ 删除
            </button>
            <span class="text-xs px-2.5 py-0.5 rounded-full border font-semibold" :class="badgeClass(current.status)" :title="badgeHint(current)">
              {{ badgeText(current) }}
            </span>
          </div>
        </div>

        <!-- 顶部通栏：原错题（纯净印刷题干 + 原卷实拍裁剪双展示）+ 作答与答案对比 -->
        <div class="space-y-4">
          <div class="rounded-xl border border-[#dfe6e1] bg-[#f9faf9] p-4 space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-xs font-bold text-[#1f6f54]">
                {{ current.img_url ? '📷 原错题题干与实拍裁剪（点击图片可放大）' : '📝 原错题题干（来自内置题库）' }}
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

            <!-- 纯净印刷级文字题干（无论来自拍照转录还是内置题库，永不漏题干） -->
            <div v-if="current.rich?.stem_tagged || current.stem_txt" class="p-3.5 rounded-xl bg-white border border-[#cde6da] space-y-2.5">
              <div
                class="text-xs md:text-sm text-[#17261f] leading-relaxed math-rich"
                v-html="renderMathHtml(current.rich?.stem_tagged || current.stem_txt)"
              ></div>
              <div v-if="current.svg_code" class="pt-1" v-html="current.svg_code"></div>
            </div>

            <!-- 原卷实拍裁剪图（可放大，截偏可 2 秒点击重裁） -->
            <div v-if="current.img_url" class="space-y-1.5">
              <div v-if="current.can_recrop" class="flex items-center justify-between text-[11px] text-[#607268] px-0.5">
                <span>原卷实拍裁剪图</span>
                <button @click="openRecrop" class="text-[#1f6f54] font-semibold hover:underline cursor-pointer">
                  ✂️ 截偏或漏题干了？点此 2 秒从原卷重裁
                </button>
              </div>
              <div class="flex justify-center bg-white rounded-xl border border-[#e6ece8] p-2">
                <img
                  :src="current.img_url"
                  @click="emit('zoom-img', current.img_url)"
                  class="max-w-full max-h-[280px] object-contain rounded-lg cursor-zoom-in"
                  alt="错题原图"
                />
              </div>
            </div>
            <div v-else-if="!(current.rich?.stem_tagged || current.stem_txt)" class="p-6 rounded-xl border border-dashed border-[#cbd5e1] text-center text-xs text-[#607268] bg-white space-y-2">
              <div>暂无原卷截图与文字题干</div>
              <button v-if="current.can_recrop" @click="openRecrop" class="px-3 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">
                ✂️ 从原卷框选裁出本题
              </button>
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
            <span class="text-xs text-[#607268]">
              考法：{{ current.kaofa }}（{{ current.checks.length ? '全部点「做对了」自动通关，或直接手动确认过关' : '本题暂未匹配到同考法真题，讲透重做后可直接点右侧按钮手动过关' }}）
            </span>
            <button
              type="button"
              @click="toggleManualPass(current)"
              class="ml-auto text-xs px-3 py-1.5 rounded-lg border font-bold cursor-pointer transition shrink-0"
              :class="
                current.manual_pass
                  ? 'bg-emerald-600 text-white border-emerald-600 hover:opacity-90'
                  : 'bg-[#eef6f2] text-[#1f6f54] border-[#1f6f54] hover:bg-[#1f6f54] hover:text-white'
              "
            >
              {{ current.manual_pass ? '✓ 已手动确认过关 · 点击撤销' : '✓ 免做题 · 直接手动确认过关' }}
            </button>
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

              <div class="p-3.5">
                <ExamQuestionPaper
                  :q="q"
                  compact
                  @zoom-img="(u) => emit('zoom-img', u)"
                  @jump-kp="(k) => emit('jump-kp', k)"
                />
              </div>
            </div>
          </div>

          <!-- 同考点 / 同章备选池（按需分页加载：支持本机 1,325 道原卷真题 + 精编母题双轨） -->
          <div class="rounded-xl border border-[#dfe6e1] overflow-hidden">
            <button
              @click="togglePool"
              class="w-full px-4 py-3 bg-[#f9faf9] hover:bg-[#e8f3ee] flex flex-wrap items-center justify-between gap-2 text-xs font-semibold cursor-pointer transition"
            >
              <span class="flex flex-wrap items-center gap-1.5">
                <span>{{ poolOpen ? '▾' : '▸' }} 同考点备选加练池 · 「{{ current.kp }} {{ current.kp_name }}」</span>
                <span
                  v-if="current.raw_pool_count > 0"
                  class="px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 font-semibold text-[11px]"
                >
                  含本机 {{ current.raw_pool_count }} 道历年原卷真题
                </span>
                <span
                  v-if="current.pool_count > 0"
                  class="px-2 py-0.5 rounded-full bg-[#e8f3ee] text-[#1f6f54] border border-[#cde3d8] font-semibold text-[11px]"
                >
                  + {{ current.pool_count }} 道精编母题
                </span>
              </span>
              <span class="text-[#1f6f54]">{{ poolOpen ? '收起' : '展开加练' }}</span>
            </button>
            <div v-if="poolOpen" class="p-4 space-y-3 border-t border-[#e6ece8]">
              <!-- 本机原卷 / 精编母题切换条（仅本机存在私人原卷库时出现） -->
              <div v-if="poolRawAvailable" class="flex flex-wrap items-center justify-between gap-2 pb-1 border-b border-[#eef2ef]">
                <div class="flex flex-wrap items-center gap-1.5 text-xs">
                  <button
                    @click="loadPool(1, 'raw')"
                    class="px-3 py-1.5 rounded-lg border font-semibold cursor-pointer transition"
                    :class="poolSource === 'raw' ? 'bg-amber-600 text-white border-amber-600' : 'bg-white border-[#dfe6e1] text-[#55675e] hover:border-amber-400'"
                  >
                    🗂️ 本机历年原卷（{{ poolRawTotal }} 题 · 扫描原图）
                  </button>
                  <button
                    @click="loadPool(1, 'clean')"
                    class="px-3 py-1.5 rounded-lg border font-semibold cursor-pointer transition"
                    :class="poolSource === 'clean' ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dfe6e1] text-[#55675e] hover:border-[#1f6f54]'"
                  >
                    ✨ 精编母题（{{ poolCleanTotal }} 题 · 五步剥洋葱）
                  </button>
                </div>
                <span class="text-[11px] text-[#7a8a82]">已按错题题型优先排序 · 点图可放大</span>
              </div>

              <div v-if="poolLoading" class="text-center text-xs text-[#607268] py-4">加载备选题与切图中…</div>
              <div v-else-if="!poolItems.length" class="text-center text-xs text-[#607268] py-4">当前考点与本章全部例题均已列入上方同考法检验。</div>
              <div v-else class="space-y-3">
                <div v-for="pq in poolItems" :key="pq.qid" class="p-3.5 rounded-xl border border-[#e6ece8] bg-[#f9faf9] space-y-2">
                  <div class="text-xs text-[#607268] flex flex-wrap items-center gap-1.5">
                    <span v-if="pq.is_private_raw" class="px-1.5 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200 font-semibold">本机原卷</span>
                    <b class="text-blue-700">{{ pq.year }}</b>
                    <span class="px-1.5 py-0.5 rounded bg-white border border-[#dfe6e1] text-[#1f6f54] font-mono">{{ pq.kp }}</span>
                    <span>{{ pq.exam }} · {{ pq.section }}第{{ pq.num }}题</span>
                  </div>
                  <ExamQuestionPaper
                    :q="pq"
                    compact
                    @zoom-img="(u) => emit('zoom-img', u)"
                    @jump-kp="(k) => emit('jump-kp', k)"
                  />
                </div>
                <div v-if="poolTotal > poolPageSize" class="flex items-center justify-center gap-3 text-xs pt-1">
                  <button @click="loadPool(poolPage - 1)" :disabled="poolPage <= 1" class="px-3 py-1 rounded-lg border border-[#dfe6e1] bg-white disabled:opacity-40 cursor-pointer">上一页</button>
                  <span>第 <b>{{ poolPage }}</b> / {{ Math.ceil(poolTotal / poolPageSize) }} 页（共 {{ poolTotal }} 题）</span>
                  <button @click="loadPool(poolPage + 1)" :disabled="poolPage * poolPageSize >= poolTotal" class="px-3 py-1 rounded-lg border border-[#dfe6e1] bg-white disabled:opacity-40 cursor-pointer">下一页</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="bg-white border border-dashed border-[#cbd5e1] rounded-2xl p-10 text-center space-y-2.5">
        <div class="text-2xl">🔍</div>
        <div class="text-sm font-bold">当前筛选条件下没有错题</div>
        <p class="text-xs text-[#607268]">可以切换状态标签，或点上方「查看全部错题」回到完整错题本。</p>
      </div>
      </div>
    </div>

    <!-- 事后重裁原卷图弹层（对已入库的老错题同样可用，无需重调 API） -->
    <CropBoxEditor
      :open="recropOpen"
      :title="`重新框选「${current?.id || ''} ${current?.qno || ''}」的原卷截图`"
      :pages="current?.source_pages || []"
      :active-page-path="current?.source_page_path || current?.source_pages?.[0]?.path || ''"
      :box="current?.crop_box || { x: 0.02, y: 0.05, w: 0.96, h: 0.25 }"
      :saving="recropSaving"
      :err-msg="recropErr"
      @close="recropOpen = false"
      @confirm="onRecropConfirm"
    />

    <!-- 编辑错题卡弹层 -->
    <div v-if="editOpen && editForm" class="no-print fixed inset-0 z-[70] flex items-center justify-center p-4 bg-black/55 backdrop-blur-xs" @click.self="editOpen = false">
      <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-full max-w-2xl max-h-[88vh] flex flex-col overflow-hidden">
        <div class="px-5 py-3.5 border-b border-[#e6ece8] flex items-center justify-between">
          <b class="text-sm">✏️ 编辑错题卡 · {{ current?.id }}</b>
          <button @click="editOpen = false" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer">×</button>
        </div>
        <div class="p-5 overflow-y-auto space-y-3 text-xs">
          <div class="grid sm:grid-cols-2 gap-3">
            <label class="block">
              <span class="font-semibold">题号</span>
              <input v-model="editForm.qno" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]" />
            </label>
            <label class="block">
              <span class="font-semibold">考点编号（如 21.6）</span>
              <input v-model="editForm.kp" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] font-mono" />
            </label>
          </div>

          <label class="block">
            <span class="font-semibold">纯净印刷题干（打印 A4 空白卷与卡片展示用）</span>
            <textarea v-model="editForm.stem_txt" rows="3" placeholder="输入纯文字题干（分数写 1/2，根号写 √(表达式)）" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]"></textarea>
          </label>

          <div class="flex flex-wrap gap-4">
            <label class="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" v-model="editForm.has_figure" class="accent-[#1f6f54]" />
              <span>含几何图（打印 A4 空白卷时保留原图）</span>
            </label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" v-model="editForm.teach" class="accent-[#1f6f54]" />
              <span>标记「建议重讲」</span>
            </label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="checkbox" v-model="editForm.rematch_checks" class="accent-[#1f6f54]" />
              <span>按新考点重新匹配同考法题</span>
            </label>
          </div>

          <div class="grid sm:grid-cols-2 gap-3">
            <label class="block">
              <span class="font-semibold">孩子作答</span>
              <input v-model="editForm.student_ans" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]" />
            </label>
            <label class="block">
              <span class="font-semibold">正确答案</span>
              <input v-model="editForm.correct_ans" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]" />
            </label>
          </div>

          <label class="block">
            <span class="font-semibold">考法概括</span>
            <input v-model="editForm.kaofa" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]" />
          </label>

          <div class="grid sm:grid-cols-3 gap-2.5">
            <label class="block">
              <span class="font-semibold text-red-700">错在哪</span>
              <textarea v-model="editForm.wrong_txt" rows="3" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]"></textarea>
            </label>
            <label class="block">
              <span class="font-semibold text-amber-800">为什么错</span>
              <textarea v-model="editForm.why_txt" rows="3" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]"></textarea>
            </label>
            <label class="block">
              <span class="font-semibold text-emerald-800">下次怎么改</span>
              <textarea v-model="editForm.fix_txt" rows="3" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]"></textarea>
            </label>
          </div>

          <label class="block">
            <span class="font-semibold text-blue-800">解题步骤（每行一步）</span>
            <textarea v-model="editForm.stepsText" rows="4" class="w-full mt-1 px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9]"></textarea>
          </label>

          <div v-if="editErr" class="p-2.5 rounded-lg bg-red-50 border border-red-200 text-red-700">⚠️ {{ editErr }}</div>
        </div>
        <div class="px-5 py-3 border-t border-[#e6ece8] flex justify-end gap-2 bg-[#f9faf9]">
          <button @click="editOpen = false" class="px-4 py-2 rounded-xl border border-[#dfe6e1] bg-white text-xs cursor-pointer">取消</button>
          <button @click="saveEdit" :disabled="editSaving" class="px-5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer disabled:opacity-50">
            {{ editSaving ? '保存中…' : '保存修改' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
