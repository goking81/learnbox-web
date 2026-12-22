<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import QuestionOnionCard from './QuestionOnionCard.vue'

const props = defineProps({
  curriculumKey: String,
  studentId: Number,
  initialKp: String,
})
const emit = defineEmits(['zoom-img', 'go-practice-kp', 'open-license', 'changed'])

const list = ref([])
const currentKp = ref(props.initialKp || '')
const detail = ref(null)
const loading = ref(false)
const filterText = ref('')
const addedToast = ref('')
const genItem = ref(null)
const genBusy = ref(false)
const sidebarCollapsed = ref(false)
const viewMode = ref('all') // 'all' (精讲 + 宽屏演练) | 'practice' (专注刷本节例题)

const grouped = computed(() => {
  const kw = filterText.value.trim().toLowerCase()
  const map = new Map()
  for (const item of list.value) {
    if (kw && !(`${item.kp} ${item.name} ${item.chapter}`.toLowerCase().includes(kw))) continue
    if (!map.has(item.chapter)) map.set(item.chapter, [])
    map.get(item.chapter).push(item)
  }
  return Array.from(map.entries())
})

async function loadList() {
  const res = await api.listKnowledge(props.curriculumKey, props.studentId)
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
}

async function loadDetail(kp) {
  loading.value = true
  currentKp.value = kp
  genItem.value = null
  try {
    detail.value = await api.getKnowledge(kp, props.curriculumKey, props.studentId)
  } finally {
    loading.value = false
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
    await api.addMistakeFromQuestion(props.studentId, q.qid)
    addedToast.value = `已将「${q.section}第${q.num}题」加入错题本并自动匹配 3 道同考法题`
    setTimeout(() => (addedToast.value = ''), 3500)
    emit('changed')
  }
}

watch(() => props.initialKp, (val) => {
  if (val && val !== currentKp.value) loadDetail(val)
})
watch(() => [props.curriculumKey, props.studentId], loadList)
onMounted(loadList)
</script>

<template>
  <div class="max-w-[1440px] mx-auto">
    <div v-if="addedToast" class="mb-3 px-4 py-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-medium">
      ✅ {{ addedToast }}
    </div>

    <div v-if="!list.length && !loading" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      当前学段（{{ curriculumKey }}）的知识点精讲尚未迁入，请切换至「八年级上」查看完整 {{ list.length || 35 }} 个新教材数学考点。
    </div>

    <div
      v-else
      class="grid gap-4 items-start"
      :class="sidebarCollapsed ? 'grid-cols-1' : 'lg:grid-cols-[240px_1fr]'"
    >
      <!-- 左栏：本学期 41 考点目录树（支持一键折叠，给精讲与例题腾出满屏宽度） -->
      <div
        v-show="!sidebarCollapsed"
        class="bg-white border border-[#dfe6e1] rounded-2xl p-3 lg:sticky lg:top-[72px] max-h-[calc(100vh-92px)] flex flex-col"
      >
        <div class="flex items-center justify-between gap-1 px-1 pb-2">
          <span class="text-xs font-bold text-[#607268]">八上数学 · {{ list.length }} 个考点</span>
          <button
            @click="sidebarCollapsed = true"
            class="hidden lg:inline-flex items-center text-[11px] px-1.5 py-0.5 rounded-md border border-[#dfe6e1] text-[#607268] hover:border-[#1f6f54] hover:text-[#1f6f54] cursor-pointer"
            title="收起考点目录，全宽阅读精讲与例题"
          >
            ◀ 收起
          </button>
        </div>
        <input
          v-model="filterText"
          placeholder="筛选考点编号或名称…"
          class="w-full text-xs px-2.5 py-1.5 mb-2.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] focus:outline-none focus:border-[#1f6f54]"
        />
        <div class="overflow-y-auto space-y-3 pr-0.5 flex-1">
          <div v-for="[ch, items] in grouped" :key="ch">
            <div class="text-[11px] font-bold text-[#607268] px-2 mb-1">{{ ch }}</div>
            <button
              v-for="it in items"
              :key="it.kp"
              @click="loadDetail(it.kp)"
              class="w-full text-left px-2.5 py-2 rounded-xl text-xs mb-1 flex items-center gap-1.5 transition cursor-pointer"
              :class="it.kp === currentKp ? 'bg-[#1f6f54] text-white font-semibold' : 'hover:bg-[#e8f3ee]'"
            >
              <span class="font-mono opacity-85 shrink-0">{{ it.kp }}</span>
              <span class="truncate flex-1">{{ it.name }}</span>
              <span v-if="it.locked" class="text-[11px] opacity-75 shrink-0" title="完整版解锁">🔒</span>
              <span v-else-if="it.is_read" class="text-[11px]" :class="it.kp === currentKp ? 'text-emerald-200' : 'text-emerald-600'">✓</span>
            </button>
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
          <span class="text-xs px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200">
            {{ detail.level }} · 覆盖 {{ detail.covers }}/68 套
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

          <!-- 免费版未解锁优雅门控卡 -->
          <div v-if="detail.locked" class="p-6 rounded-2xl border border-amber-200 bg-amber-50/50 text-center space-y-3">
            <div class="text-3xl">🔒</div>
            <div class="text-base font-bold text-[#17261f]">「{{ detail.kp }} {{ detail.name }}」为完整版考点内容</div>
            <p class="text-xs text-[#607268] max-w-md mx-auto leading-relaxed">
              免费体验版已完整开放 4 大高频必考考点（21.5 / 22.1 / 20.7 / 22.8）与 2 个互动压轴模型，让您亲手体验这套「拆解真题 → 定位断层 → 同类检验」闭环。激活完整版后即可离线解锁全部 {{ list.length || 35 }} 个新教材八上考点精讲与 16 个压轴模型。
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
              <div v-if="detail.theory" class="p-4 rounded-xl border border-[#e6ece8] bg-[#f9faf9]">
                <div class="text-xs font-bold text-[#17261f] mb-1.5">📚 知识要点 · 定理 · 公式</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.theory)"></div>
              </div>

              <div v-if="detail.formulas" class="p-4 rounded-xl border border-blue-200 bg-blue-50/40">
                <div class="text-xs font-bold text-blue-800 mb-1.5">⚡ 公式速记与典型变形</div>
                <div class="text-xs md:text-sm text-[#1e293b] math-rich" v-html="renderMathHtml(detail.formulas)"></div>
              </div>
            </div>

            <div class="grid md:grid-cols-2 gap-4">
              <div v-if="detail.pitfalls" class="p-3.5 rounded-xl border border-red-200 bg-red-50/40">
                <div class="text-xs font-bold text-red-700 mb-1.5">⚠️ 高频易错坑</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.pitfalls)"></div>
              </div>
              <div v-if="detail.solve_order" class="p-3.5 rounded-xl border border-emerald-200 bg-emerald-50/40">
                <div class="text-xs font-bold text-emerald-800 mb-1.5">🧭 答题逻辑顺序</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.solve_order)"></div>
              </div>
            </div>

            <div class="grid md:grid-cols-2 gap-4">
              <div v-if="detail.ask_style" class="p-3.5 rounded-xl border border-purple-200 bg-purple-50/40">
                <div class="text-xs font-bold text-purple-800 mb-1.5">🎯 出题人怎么出 · 卷面常见问法</div>
                <div class="text-xs md:text-sm text-[#2c3c34] math-rich" v-html="renderMathHtml(detail.ask_style)"></div>
              </div>

              <div v-if="detail.mindset" class="p-3.5 rounded-xl border border-dashed border-amber-300 bg-amber-50/70">
                <div class="text-xs font-bold text-amber-800 mb-1.5">📌 破解思维与考场提醒</div>
                <div class="text-xs md:text-sm text-amber-950 math-rich" v-html="renderMathHtml(detail.mindset)"></div>
              </div>
            </div>
          </template>
        </div>

        <!-- 模块二：宽屏对照上海历年真题题型演练（不再挤压在右侧窄条！） -->
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-4">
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
              class="p-4 rounded-xl border border-[#e6ece8] bg-[#f9faf9] flex flex-col gap-3"
            >
              <div class="flex items-center gap-1.5 text-xs">
                <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white font-bold">例 {{ idx + 1 }}</span>
                <span class="px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 font-semibold">{{ q.year }}</span>
                <span class="text-[#607268] truncate flex-1" :title="q.exam">{{ q.exam }} · {{ q.section }}第{{ q.num }}题</span>
              </div>

              <div v-if="q.q_images?.length" class="space-y-1.5">
                <img
                  v-for="u in q.q_images"
                  :key="u"
                  :src="u"
                  loading="lazy"
                  @click="emit('zoom-img', u)"
                  class="w-full rounded-lg border border-[#dfe6e1] bg-white cursor-zoom-in"
                  alt="原卷真题"
                />
              </div>
              <div
                v-else-if="q.rich?.stem_tagged || q.stem_txt"
                class="p-3.5 rounded-xl border border-[#dfe6e1] bg-white text-xs md:text-sm text-[#17261f] leading-relaxed math-rich"
                v-html="renderMathHtml(q.rich?.stem_tagged || q.stem_txt)"
              ></div>
              <div v-if="q.svg_code" class="py-1" v-html="q.svg_code"></div>

              <QuestionOnionCard
                v-if="q.rich?.deductions?.length"
                :rich="q.rich"
                :answer-txt="q.answer_txt"
                @jump-kp="loadDetail"
              />
              <details v-else class="text-xs">
                <summary class="cursor-pointer text-[#2563eb] font-semibold select-none">查看答案与分步解析</summary>
                <div class="mt-2 space-y-2">
                  <div v-if="q.answer_safe || q.answer_txt" class="px-2.5 py-1.5 rounded-lg bg-emerald-50 text-emerald-800 font-semibold math-rich" v-html="'答案：' + renderMathHtml(q.answer_safe || q.answer_txt)"></div>
                  <img
                    v-for="su in q.sol_images"
                    :key="su"
                    :src="su"
                    loading="lazy"
                    @click="emit('zoom-img', su)"
                    class="w-full rounded-lg border border-[#dfe6e1] bg-white cursor-zoom-in"
                    alt="答案与解析"
                  />
                  <div v-if="!q.sol_images.length && q.analysis_txt" class="p-2.5 rounded-lg bg-white border border-[#e6ece8] text-[#475569] math-rich" v-html="renderMathHtml(q.analysis_txt)"></div>
                </div>
              </details>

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
            <div v-if="genItem" class="p-3.5 rounded-xl bg-white border border-blue-100 space-y-2.5 text-xs md:text-sm">
              <div class="text-[#17261f] math-rich" v-html="renderMathHtml(genItem.stem_tagged || genItem.stem_txt)"></div>
              <QuestionOnionCard
                :rich="genItem"
                :answer-txt="genItem.answer_txt"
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
