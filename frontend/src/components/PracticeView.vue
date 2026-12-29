<script setup>
import { ref, watch, onMounted } from 'vue'
import { api } from '../api'
import ExamQuestionPaper from './ExamQuestionPaper.vue'

const props = defineProps({
  curriculumKey: String,
  studentId: Number,
  subject: { type: String, default: '数学' },
  initialKp: String,
  initialQuery: String,
})
const emit = defineEmits(['zoom-img', 'jump-kp', 'open-license', 'changed'])

const kps = ref([])
const source = ref('clean') // 'clean' 公发精编母题 | 'raw' 本机私人 1,325 原卷
const privateRawTotal = ref(0)
const privateRawKpCounts = ref({})
const kp = ref(props.initialKp || '')
const section = ref('')
const year = ref('')
const keyword = ref(props.initialQuery || '')
const page = ref(1)
const pageSize = 10

const loading = ref(false)
const loadError = ref('')
const total = ref(0)
let listSeq = 0
const items = ref([])
const sections = ref([])
const years = ref([])
const isFreeLimited = ref(false)
const toast = ref('')

function switchSource(nextSrc) {
  if (source.value === nextSrc) return
  source.value = nextSrc
  section.value = ''
  year.value = ''
  fetchList(true)
}

async function loadKps() {
  try {
    const res = await api.listKnowledge(props.curriculumKey, props.studentId, props.subject)
    kps.value = res.items || []
  } catch {}
}

async function fetchList(resetPage = false) {
  if (resetPage) page.value = 1
  const seq = ++listSeq
  loading.value = true
  loadError.value = ''
  try {
    const res = await api.searchQuestions({
      curriculum_key: props.curriculumKey,
      student_id: props.studentId,
      subject: props.subject,
      source: source.value,
      kp: kp.value,
      section: section.value,
      year: year.value,
      q: keyword.value,
      page: page.value,
      page_size: pageSize,
    })
    if (seq !== listSeq) return
    total.value = res.total
    items.value = res.items || []
    sections.value = res.sections || []
    years.value = res.years || []
    isFreeLimited.value = !!res.is_free_limited
    privateRawTotal.value = res.private_raw_total || 0
    privateRawKpCounts.value = res.private_raw_kp_counts || {}
  } catch (err) {
    if (seq !== listSeq) return
    loadError.value = err?.message || '网络连接波动，暂未加载到真题列表'
  } finally {
    if (seq === listSeq) loading.value = false
  }
}

async function mark(q, val) {
  const next = q.my_result === val ? '' : val
  await api.saveAttempt({
    student_id: props.studentId,
    target_type: 'question',
    target_id: q.qid,
    result: next,
  })
  q.my_result = next
  emit('changed')
}

async function addToMistakes(q) {
  const res = await api.addMistakeFromQuestion(props.studentId, q.qid)
  q.my_result = 'no'
  await api.saveAttempt({
    student_id: props.studentId,
    target_type: 'question',
    target_id: q.qid,
    result: 'no',
  })
  toast.value = res?.already_exists
    ? `「${q.section}第${q.num}题」已在错题本中（已自动去重，不重复收录）`
    : `已将「${q.section}第${q.num}题」加入错题本并自动匹配同考法题`
  setTimeout(() => (toast.value = ''), 3500)
  emit('changed')
}

watch(() => props.initialKp, (v) => {
  if (v !== undefined) {
    kp.value = v
    fetchList(true)
  }
})
watch(() => props.initialQuery, (v) => {
  if (v !== undefined && v !== keyword.value) {
    keyword.value = v
    fetchList(true)
  }
})
watch(() => [props.curriculumKey, props.studentId, props.subject], () => {
  kp.value = props.initialKp || ''
  section.value = ''
  year.value = ''
  source.value = 'clean'
  loadKps()
  fetchList(true)
})
onMounted(() => {
  loadKps()
  fetchList(true)
})
</script>

<template>
  <div class="max-w-6xl mx-auto space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">上海八上{{ subject }}历年真题库（按题型 · 按考点 · 按年份）</h2>
        <p class="text-xs text-[#607268] mt-0.5">
          {{ source === 'raw'
            ? `本机私人${subject}原卷扫描库（仅本机可见，已自动剔除超纲题，整篇阅读完整合并切图不割裂，配干净答案与解析，点图可放大）`
            : (subject === '语文'
              ? '上海统编五四新教材八上原创母题 · 文言/现代文自带「左文右题沉浸双栏阅读台 + 实词/采分雷达 + 原文证据句联动高亮」，严锁 18 首诗 + 9 篇文言 + 《红岩》'
              : (subject === '英语'
                ? '上海沪教新教材八上 Unit 1–6 原创母题 · 语篇阅读自带「左文右题沉浸双栏 + 隐藏语法雷达 + 证据句联动高亮」，0 超纲'
                : (subject === '化学'
                  ? '上海沪教新教材八上专题 1~3 原创母题 · 概念/符号小题三步直觉秒杀，实验/曲线/装置五步剥洋葱，0 超纲'
                  : (subject === '物理'
                    ? '上海沪科版新教材八上原创母题 · 概念小题三步秒杀，实验/作图/计算五步剥洋葱，0 超纲'
                    : '高仿真上海期末印刷卷面 · 默认纯净无剧透，展开五步剥洋葱自动荧光笔高亮条件 ①②③')))) }}
        </p>
      </div>
      <span class="text-xs text-[#607268]">共命中 <b class="text-[#1f6f54]">{{ total }}</b> 道真题</span>
    </div>

    <!-- 双轨库切换（仅当检测到本机存在私人 1,325 原卷索引库时显示） -->
    <div v-if="privateRawTotal > 0" class="flex flex-wrap items-center gap-2">
      <button
        @click="switchSource('clean')"
        class="px-3.5 py-2 rounded-xl text-xs font-semibold border cursor-pointer transition"
        :class="source === 'clean' ? 'bg-[#1f6f54] text-white border-[#1f6f54] shadow-xs' : 'bg-white text-[#55675e] border-[#dfe6e1] hover:border-[#1f6f54]'"
      >
        ✨ 精编母题库（{{ subject === '语文' ? '双栏文言/现代文阅读台 + 采分拆解 · 20 考点全覆盖' : (subject === '英语' ? '双栏语篇台 + 句型翻译精练 · 20 考点全覆盖' : (subject === '化学' ? '三步/五步自适应 · 18 考点全覆盖' : (subject === '物理' ? '三步/五步自适应 · 22 考点全覆盖' : '五步剥洋葱 · 35 考点全覆盖'))) }}）
      </button>
      <button
        @click="switchSource('raw')"
        class="px-3.5 py-2 rounded-xl text-xs font-semibold border cursor-pointer transition"
        :class="source === 'raw' ? 'bg-amber-600 text-white border-amber-600 shadow-xs' : 'bg-white text-[#55675e] border-[#dfe6e1] hover:border-amber-500'"
      >
        🗂️ 本机私人原卷库（{{ privateRawTotal }} 题 · 高清扫描图 · 仅本机可见）
      </button>
    </div>

    <div v-if="isFreeLimited" class="px-4 py-2.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs flex flex-wrap items-center justify-between gap-2">
      <span>🔓 当前处于免费体验版，仅展示 4 大核心必考考点（{{ subject === '语文' ? '1.1 / 1.6 / 2.5 / 3.1' : (subject === '英语' ? '0.1 / 6.1 / 7.1 / 9.1' : (subject === '化学' ? '1.3 / 2.3 / 3.4 / 3.5' : (subject === '物理' ? '4.5 / 4.3 / 5.3 / 5.6' : '21.5 / 22.1 / 20.7 / 22.8'))) }}）的精选例题。激活完整版可解锁全部考点题库。</span>
      <button @click="emit('open-license')" class="px-3 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">
        输入激活码解锁 →
      </button>
    </div>

    <div v-if="toast" class="px-4 py-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-medium">
      ✅ {{ toast }}
    </div>

    <!-- 筛选条 -->
    <div class="bg-white border border-[#dfe6e1] rounded-2xl p-3.5 sm:p-4 flex flex-wrap gap-2.5 items-center min-w-0">
      <select v-model="kp" @change="fetchList(true)" class="text-xs px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] max-w-full">
        <option value="">全部考点</option>
        <option v-for="k in kps" :key="k.kp" :value="k.kp">
          {{ k.kp }} {{ k.name }} ({{ source === 'raw' ? (privateRawKpCounts[k.kp] || 0) : k.q_count }})
        </option>
      </select>

      <select v-model="section" @change="fetchList(true)" class="text-xs px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]">
        <option value="">全部题型</option>
        <option v-for="s in sections" :key="s" :value="s">{{ s }}</option>
      </select>

      <select v-model="year" @change="fetchList(true)" class="text-xs px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]">
        <option value="">全部年份</option>
        <option v-for="y in years" :key="y" :value="y">{{ y }} 年</option>
      </select>

      <input
        v-model="keyword"
        @keyup.enter="fetchList(true)"
        placeholder="搜区县 / 学校 / 关键词，回车搜索…"
        class="flex-1 min-w-[180px] text-xs px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9]"
      />

      <button @click="fetchList(true)" class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer">
        检索
      </button>
    </div>

    <!-- 题目列表 -->
    <div v-if="loading" class="text-center py-12 text-xs text-[#607268]">正在加载真题与切图…</div>
    <div v-else-if="loadError && !items.length" class="bg-white border border-amber-200 rounded-2xl p-8 text-center space-y-3">
      <div class="text-sm font-bold text-[#17261f]">网络波动，暂未加载到{{ subject }}真题库</div>
      <div class="text-xs text-[#607268]">{{ loadError }}</div>
      <button
        type="button"
        @click="fetchList(false)"
        class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:opacity-95 cursor-pointer"
      >
        🔄 重新加载
      </button>
    </div>
    <div v-else-if="!items.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      没有符合条件的真题，换个筛选条件试试。
    </div>

    <div v-else class="grid md:grid-cols-2 gap-4 min-w-0">
      <div
        v-for="q in items"
        :key="q.qid"
        class="bg-white border border-[#dfe6e1] rounded-2xl p-3.5 sm:p-4 flex flex-col gap-3 min-w-0 max-w-full"
        :class="(q.rich?.mode === 'passage' || q.rich?.mode === 'cn_passage') && !q.q_images?.length ? 'md:col-span-2' : ''"
      >
        <div class="flex flex-wrap items-center gap-1.5 text-xs min-w-0">
          <span class="px-2 py-0.5 rounded bg-blue-50 text-blue-700 font-bold shrink-0">{{ q.year }}</span>
          <span class="px-2 py-0.5 rounded bg-[#e8f3ee] text-[#1f6f54] font-semibold shrink-0">{{ q.section }} 第{{ q.num }}题</span>
          <span class="text-[#607268] truncate flex-1 min-w-0" :title="q.exam">{{ q.exam }}</span>
        </div>

        <ExamQuestionPaper
          :q="q"
          @zoom-img="(u) => emit('zoom-img', u)"
          @jump-kp="(k) => emit('jump-kp', k)"
        />

        <div class="mt-auto pt-2.5 border-t border-[#e6ece8] flex flex-wrap items-center gap-2">
          <button
            v-if="q.kp"
            @click="emit('jump-kp', q.kp)"
            class="text-xs text-[#1f6f54] font-semibold hover:underline cursor-pointer"
          >
            📖 {{ q.kp }} {{ q.kp_name }}
          </button>
          <span class="flex-1"></span>
          <button
            @click="mark(q, 'ok')"
            class="px-2.5 py-1 rounded-lg text-xs border transition cursor-pointer"
            :class="q.my_result === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-semibold' : 'border-[#dfe6e1] hover:border-emerald-500'"
          >
            ✓ 做对了
          </button>
          <button
            @click="addToMistakes(q)"
            class="px-2.5 py-1 rounded-lg text-xs border transition cursor-pointer"
            :class="q.my_result === 'no' ? 'bg-red-600 text-white border-red-600 font-semibold' : 'border-[#dfe6e1] hover:border-red-500'"
          >
            + 收入错题本
          </button>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > pageSize" class="flex items-center justify-center gap-3 pt-2 text-xs">
      <button
        @click="page--; fetchList()"
        :disabled="page <= 1"
        class="px-3.5 py-1.5 rounded-xl border border-[#dfe6e1] bg-white disabled:opacity-40 cursor-pointer"
      >
        ← 上一页
      </button>
      <span>第 <b>{{ page }}</b> / {{ Math.ceil(total / pageSize) }} 页</span>
      <button
        @click="page++; fetchList()"
        :disabled="page * pageSize >= total"
        class="px-3.5 py-1.5 rounded-xl border border-[#dfe6e1] bg-white disabled:opacity-40 cursor-pointer"
      >
        下一页 →
      </button>
    </div>
  </div>
</template>
