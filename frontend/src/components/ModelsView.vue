<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import InteractiveModelLab from './InteractiveModelLab.vue'
import PhysicsInteractiveLab from './PhysicsInteractiveLab.vue'
import ChemistryInteractiveLab from './ChemistryInteractiveLab.vue'
import EnglishInteractiveLab from './EnglishInteractiveLab.vue'
import ChineseInteractiveLab from './ChineseInteractiveLab.vue'

const DRAGGABLE_CODES = new Set(['M14', 'M16', 'M15'])

const props = defineProps({
  curriculumKey: String,
  subject: { type: String, default: '数学' },
})
const emit = defineEmits(['zoom-img', 'open-license'])

const isPhysics = computed(() => props.subject === '物理')
const isChemistry = computed(() => props.subject === '化学')
const isEnglish = computed(() => props.subject === '英语')
const isChinese = computed(() => props.subject === '语文')
const expectedCount = computed(() => (isChinese.value || isEnglish.value || isChemistry.value || isPhysics.value ? 12 : 16))
const loading = ref(true)
const loadError = ref('')
const models = ref([])
const activeCode = ref('')
const vizStep = ref(1)
const svgWrap = ref(null)
const listCollapsed = ref(false)
let loadSeq = 0

const current = computed(() => models.value.find((m) => m.code === activeCode.value) || models.value[0] || null)
const isPhysicsLabViz = computed(() => !!(current.value?.viz?.mode === 'physics_lab' && !current.value.locked))
const isChemistryLabViz = computed(() => !!(current.value?.viz?.mode === 'chemistry_lab' && !current.value.locked))
const isEnglishLabViz = computed(() => !!(current.value?.viz?.mode === 'english_lab' && !current.value.locked))
const isChineseLabViz = computed(() => !!(current.value?.viz?.mode === 'chinese_lab' && !current.value.locked))
// 若该模型已把专属可拖动实验直接内嵌至下方例题卡片（M15），或为理化英语文原生互动工坊，顶部不重复堆叠步骤图
const showTopViz = computed(() => !!(current.value?.viz && !current.value.locked && current.value.code !== 'M15' && !isPhysicsLabViz.value && !isChemistryLabViz.value && !isEnglishLabViz.value && !isChineseLabViz.value))

async function load() {
  const seq = ++loadSeq
  loading.value = true
  loadError.value = ''
  try {
    const res = await api.listModels(props.curriculumKey, props.subject)
    if (seq !== loadSeq) return
    models.value = res.items || []
    if (models.value.length && !activeCode.value) {
      // 优先定位到第一个未锁定且带动态 SVG 图解的模型
      const withViz = models.value.find((m) => !m.locked && m.viz) || models.value.find((m) => !m.locked)
      activeCode.value = (withViz || models.value[0]).code
    }
    await nextTick()
    syncSvgStages()
  } catch (err) {
    if (seq !== loadSeq) return
    loadError.value = err?.message || '网络连接波动，暂未加载到本学科专题数据'
  } finally {
    if (seq === loadSeq) loading.value = false
  }
}

function selectModel(code) {
  activeCode.value = code
  vizStep.value = 1
  nextTick(syncSvgStages)
}

function setVizStep(n) {
  if (!current.value?.viz) return
  const max = current.value.viz.steps?.length || 1
  vizStep.value = Math.max(1, Math.min(max, n))
  nextTick(syncSvgStages)
}

function syncSvgStages() {
  if (!svgWrap.value) return
  const nodes = svgWrap.value.querySelectorAll('.vstage')
  nodes.forEach((el) => {
    const s = parseInt(el.getAttribute('data-s') || '0', 10)
    el.classList.toggle('off', s > vizStep.value)
  })
}

watch(() => [props.curriculumKey, props.subject], () => {
  activeCode.value = ''
  load()
})
onMounted(load)
</script>

<template>
  <div class="max-w-[1440px] mx-auto space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h2 v-if="isChinese" class="text-lg font-bold">
          语文高频专题与写作工坊 · {{ models.length || 12 }} 大核心突破（{{ (models.length || 12) * 3 }} 道新教材典例与一类卷示范）
        </h2>
        <h2 v-else-if="isEnglish" class="text-lg font-bold">
          英语高频专项与期末作文工坊 · {{ models.length || 12 }} 大核心突破（{{ (models.length || 12) * 3 }} 道新卷典例与范文）
        </h2>
        <h2 v-else-if="isChemistry" class="text-lg font-bold">
          化学实验与装置压轴突破 · {{ models.length || 12 }} 大高频专项（{{ (models.length || 12) * 3 }} 道新教材典例）
        </h2>
        <h2 v-else-if="isPhysics" class="text-lg font-bold">
          物理实验与作图压轴突破 · {{ models.length || 12 }} 大高频专项（{{ (models.length || 12) * 3 }} 道新教材典例）
        </h2>
        <h2 v-else class="text-lg font-bold">
          压轴题专项突破 · {{ models.length || 16 }} 大高频模型（{{ (models.length || 16) * 3 }} 道全对板题型）
        </h2>
        <p class="text-xs text-[#607268] mt-0.5">
          {{ isChinese
            ? '100% 对齐上海统编五四新教材八上（18 首古诗词易错字 / 9 篇文言对比 / 现代文采分拼装台 / 《红岩》100% 必考 / 600 字全命题记叙文 4 大母题），0 超纲'
            : (isEnglish
              ? '100% 对齐上海沪教新教材八上 Unit 1–6（三单时态 / 句型转换 / 情景对话 / 四步翻译 / 语篇阅读 / 纯离线精听教练 / 6 大期末作文模板与金句套餐），0 超纲'
              : (isChemistry
                ? '100% 对齐上海沪教新教材八上专题 1~3（粗盐提纯 / 测氧曲线 / 燃烧现象 / CO₂ 四花 / 制气装置 / 万能瓶 / 便携供氧器），内嵌 12 个可交互 SVG 实验室，0 超纲'
                : (isPhysics
                  ? '100% 对齐上海沪科版（五四制）新教材八上 5 章（测量 / 机械运动 / 声现象 / 光现象 / 运动和力），内嵌可拖动 SVG 实验室，0 超纲'
                  : '100% 对齐上海新教材沪教版八上四章（19 实数 / 20 二次根式 / 21 一元二次方程 / 22 直角三角形），0 超纲'))) }}
        </p>
      </div>
      <span class="text-xs px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
        🛡 {{ (models.length || expectedCount) * 3 }}/{{ (models.length || expectedCount) * 3 }} 题新教材零超纲认证
      </span>
    </div>

    <div v-if="loading && !models.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      正在加载{{ subject }}专题与互动工坊…
    </div>

    <div v-else-if="loadError && !models.length" class="bg-white border border-amber-200 rounded-2xl p-8 text-center space-y-3">
      <div class="text-sm font-bold text-[#17261f]">网络波动，暂未加载到{{ subject }}专题与互动工坊</div>
      <div class="text-xs text-[#607268]">{{ loadError }}</div>
      <button
        type="button"
        @click="load"
        class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:opacity-95 cursor-pointer"
      >
        🔄 重新加载
      </button>
    </div>

    <div v-else-if="!models.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      当前学段暂无{{ subject }}专题数据，请切换至「八年级上」查看完整专题与互动工坊。
    </div>

    <div
      v-else
      class="grid gap-4 items-start"
      :class="listCollapsed ? 'grid-cols-1' : 'lg:grid-cols-[270px_1fr]'"
    >
      <!-- 左侧核心模型导航（支持一键收起，给右侧看题腾出满屏空间） -->
      <div
        v-show="!listCollapsed"
        class="bg-white border border-[#dfe6e1] rounded-2xl p-3 lg:sticky lg:top-4 max-h-[80vh] overflow-y-auto space-y-1.5"
      >
        <div class="flex items-center justify-between gap-2 px-2 pb-1.5 border-b border-[#e6ece8]">
          <span class="text-xs font-bold text-[#607268]">{{ models.length }} 个核心压轴模型</span>
          <button
            type="button"
            @click="listCollapsed = true"
            class="hidden lg:inline-flex items-center text-[11px] px-1.5 py-0.5 rounded-md border border-[#dfe6e1] text-[#607268] hover:border-[#1f6f54] hover:text-[#1f6f54] cursor-pointer"
            title="收起模型目录，全宽专注看图解与例题"
          >
            ◀ 收起
          </button>
        </div>
        <button
          v-for="m in models"
          :key="m.code"
          @click="selectModel(m.code)"
          class="w-full text-left px-2.5 py-2 rounded-xl text-xs transition flex items-center gap-2 cursor-pointer"
          :class="m.code === current?.code ? 'bg-[#1f6f54] text-white font-semibold' : 'hover:bg-[#e8f3ee]'"
        >
          <span class="font-mono text-[11px] px-1.5 py-0.5 rounded" :class="m.code === current?.code ? 'bg-white/20' : 'bg-[#f1f5f2] text-[#1f6f54]'">
            {{ m.code }}
          </span>
          <span class="truncate flex-1">{{ m.name }}</span>
          <span v-if="m.locked" class="text-[11px] opacity-75 shrink-0" title="完整版解锁">🔒</span>
          <span v-else-if="DRAGGABLE_CODES.has(m.code) || m.viz?.mode === 'physics_lab' || m.viz?.mode === 'chemistry_lab' || m.viz?.mode === 'english_lab' || m.viz?.mode === 'chinese_lab'" class="text-[10px] px-1.5 py-0.5 rounded bg-rose-100 text-rose-800 font-bold shrink-0">互动</span>
          <span v-else-if="m.viz" class="text-[10px] px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-bold shrink-0">互动</span>
        </button>
      </div>

      <!-- 右侧模型精讲 + 动态图解 + 例题演练 -->
      <div v-if="current" class="space-y-4 min-w-0">
        <!-- 七块核心破题逻辑 -->
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-3.5">
          <div class="flex flex-wrap items-center gap-2 pb-3 border-b border-[#e6ece8]">
            <button
              v-if="listCollapsed"
              type="button"
              @click="listCollapsed = false"
              class="text-xs px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] hover:text-[#1f6f54] font-semibold cursor-pointer"
            >
              ▶ 展开模型目录（{{ models.length }}）
            </button>
            <span class="font-mono text-xs px-2 py-0.5 rounded-md bg-amber-100 text-amber-900 font-bold">{{ current.code }}</span>
            <h3 class="text-lg font-bold">{{ current.name }}</h3>
            <span class="text-xs px-2 py-0.5 rounded-full bg-[#f4f6f4] text-[#607268]">{{ current.grp }}</span>
          </div>

          <div v-if="current.locked" class="space-y-3">
            <div v-if="current.see" class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8] text-xs leading-relaxed">
              <b class="text-[#1f6f54]">👀 一眼识别特征（预览）</b>
              <div class="mt-1 math-rich" v-html="renderMathHtml(current.see)"></div>
            </div>
            <div class="p-6 rounded-2xl border border-amber-200 bg-amber-50/50 text-center space-y-3">
              <div class="text-3xl">🔒</div>
              <div class="text-base font-bold text-[#17261f]">「{{ current.code }} {{ current.name }}」为完整版压轴模型</div>
              <p class="text-xs text-[#607268] max-w-md mx-auto leading-relaxed">
                免费体验版已开放 2 个经典几何压轴模型。激活完整版后即可离线解锁全部 {{ models.length }} 个上海新教材八上高频压轴模型与 {{ models.length * 3 }} 道零超纲分步详解。
              </p>
              <button
                @click="emit('open-license')"
                class="px-5 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-xs hover:opacity-95 cursor-pointer"
              >
                🔑 输入激活码解锁全部 {{ models.length }} 模型 →
              </button>
            </div>
          </div>

          <template v-else>
            <div class="grid md:grid-cols-2 gap-3 text-xs leading-relaxed">
              <div v-if="current.see" class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
                <b class="text-[#1f6f54]">👀 一眼识别特征</b>
                <div class="mt-1 math-rich" v-html="renderMathHtml(current.see)"></div>
              </div>
              <div v-if="current.cond" class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
                <b class="text-[#2563eb]">🧩 隐含条件翻译</b>
                <div class="mt-1 math-rich" v-html="renderMathHtml(current.cond)"></div>
              </div>
              <div v-if="current.infer" class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
                <b class="text-purple-700">🔗 关键辅助线 / 转化动作</b>
                <div class="mt-1 math-rich" v-html="renderMathHtml(current.infer)"></div>
              </div>
              <div v-if="current.chain" class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
                <b class="text-emerald-700">⛓ 标准推理链</b>
                <div class="mt-1 math-rich" v-html="renderMathHtml(current.chain)"></div>
              </div>
            </div>

            <div v-if="current.start_txt" class="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-xs leading-relaxed">
              <b class="text-amber-900">🚀 下笔第一步（卡壳时直接抄这句）：</b>
              <div class="mt-1 text-amber-950 math-rich" v-html="renderMathHtml(current.start_txt)"></div>
            </div>

            <div v-if="current.tip" class="text-xs text-rose-700 bg-rose-50 border border-rose-200 rounded-xl p-3 math-rich">
              <b>⚠️ 避坑提醒：</b><span v-html="renderMathHtml(current.tip)"></span>
            </div>
          </template>
        </div>

        <!-- 物理/化学/英语/语文专项专属：原生可交互实验室 / 精听教练 / 读写工坊 -->
        <PhysicsInteractiveLab v-if="isPhysicsLabViz" :demo-key="current.viz.demo_key" />
        <ChemistryInteractiveLab v-if="isChemistryLabViz" :demo-key="current.viz.demo_key" />
        <EnglishInteractiveLab v-if="isEnglishLabViz" :demo-key="current.viz.demo_key" />
        <ChineseInteractiveLab v-if="isChineseLabViz" :demo-key="current.viz.demo_key" />

        <!-- 通用概念分步画辅助线图解（仅对无内嵌可拖动题图的模型在顶部展示） -->
        <div v-if="showTopViz" class="bg-white border border-blue-200 rounded-2xl p-5 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <span class="text-xs px-2 py-0.5 rounded bg-blue-100 text-blue-800 font-bold mr-2">交互图解</span>
              <b class="text-sm">{{ current.viz.title }}</b>
            </div>
            <span class="text-xs text-[#607268]">{{ current.viz.hint }}</span>
          </div>

          <div class="grid md:grid-cols-[1.2fr_1fr] gap-4 items-start">
            <div class="space-y-3">
              <div
                ref="svgWrap"
                class="bg-[#f8fbff] border border-blue-100 rounded-xl p-3 flex items-center justify-center"
                v-html="`<svg viewBox='${current.viz.viewBox}' class='w-full max-w-lg h-auto'>${current.viz.svg}</svg>`"
              />
              <div class="flex items-center justify-between">
                <button
                  @click="setVizStep(vizStep - 1)"
                  :disabled="vizStep <= 1"
                  class="px-3.5 py-1.5 rounded-xl border border-[#dfe6e1] text-xs font-semibold disabled:opacity-40 cursor-pointer hover:bg-[#e8f3ee]"
                >
                  ← 上一步
                </button>
                <span class="text-xs font-semibold text-[#1f6f54]">
                  第 {{ vizStep }} / {{ current.viz.steps?.length || 1 }} 步
                </span>
                <button
                  @click="setVizStep(vizStep + 1)"
                  :disabled="vizStep >= (current.viz.steps?.length || 1)"
                  class="px-3.5 py-1.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold disabled:opacity-40 cursor-pointer hover:opacity-95"
                >
                  下一步（画辅助线）→
                </button>
              </div>
            </div>

            <div class="space-y-2">
              <button
                v-for="(st, idx) in current.viz.steps"
                :key="idx"
                @click="setVizStep(idx + 1)"
                class="w-full text-left p-3 rounded-xl border text-xs transition cursor-pointer"
                :class="idx + 1 === vizStep ? 'border-[#1f6f54] bg-[#e8f3ee] font-semibold' : idx + 1 < vizStep ? 'border-[#e6ece8] bg-[#f9faf9]' : 'border-[#e6ece8] opacity-55'"
              >
                <span class="inline-block w-5 h-5 rounded-full text-center leading-5 mr-2 text-[11px]" :class="idx + 1 <= vizStep ? 'bg-[#1f6f54] text-white' : 'bg-gray-200 text-gray-600'">
                  {{ idx + 1 }}
                </span>
                <span>{{ st }}</span>
              </button>
              <div v-if="current.viz.answer" class="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-900 font-semibold">
                ✅ 结论：{{ current.viz.answer }}
              </div>
            </div>
          </div>
        </div>

        <!-- 示范例题 + 2 道跟练真题（原卷切图 / 零超纲分步解答） -->
        <div v-if="!current.locked && current.examples?.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-4">
          <div class="font-bold text-sm">📝 本模型典型题型拆解（1 道精讲示范 + {{ Math.max(0, current.examples.length - 1) }} 道变式跟练）</div>

          <div
            v-for="(ex, idx) in current.examples"
            :key="idx"
            class="p-4 rounded-xl border bg-[#f9faf9] space-y-3"
            :class="idx === 0 ? 'border-amber-300 bg-amber-50/20' : 'border-[#e6ece8]'"
          >
            <div class="flex flex-wrap items-center gap-2 text-xs">
              <span class="px-2 py-0.5 rounded font-bold text-white" :class="idx === 0 ? 'bg-amber-600' : 'bg-[#2563eb]'">
                {{ idx === 0 ? '精讲例题' : `跟练 ${idx}` }}
              </span>
              <span v-if="ex.year" class="px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 font-semibold">{{ ex.year }}</span>
              <span class="text-[#607268]">
                {{ ex.exam }}{{ ex.sec || ex.section ? ` · ${ex.sec || ex.section}` : '' }}{{ ex.num ? ` 第 ${ex.num} 题` : '' }}
              </span>
            </div>

            <!-- 完整题干（微暖真卷扫描质感 · 静态几何图右排融纸，可拖动实验全宽紧随其下） -->
            <div v-if="ex.images?.length" class="grid gap-2">
              <img
                v-for="u in ex.images"
                :key="u"
                :src="u"
                loading="lazy"
                @click="emit('zoom-img', u)"
                class="max-w-full rounded-lg border border-[#dfe6e1] bg-white cursor-zoom-in"
                alt="压轴真题"
              />
            </div>
            <div v-else-if="ex.stem" class="exam-paper-clip">
              <div class="exam-paper-micro">
                <span>{{ isChinese ? '八年级第一学期期末语文 · 专题与写作典例' : (isEnglish ? '八年级第一学期期末英语 · 专项与作文典例' : (isChemistry ? '八年级第一学期期末化学 · 实验与装置压轴典例' : (isPhysics ? '八年级第一学期期末物理 · 实验与作图压轴典例' : '八年级第一学期期末数学 · 压轴同源真题'))) }}</span>
                <span>
                  {{ ex.num ? `题位 #${ex.num}` : (ex.section || '') }}{{ ex.num && ex.sec ? ' · ' + ex.sec : '' }}
                </span>
              </div>

              <!-- 含静态几何图（无拖动实验时）：经典左题干 + 右融纸几何图 -->
              <div v-if="ex.svg && !ex.lab" class="flex flex-col sm:flex-row items-start gap-3.5">
                <div class="flex-1 min-w-0 exam-paper-body math-rich">
                  <span v-if="ex.num && !/^\s*\d+[.、）)]/.test(ex.stem)" class="exam-q-num">{{ ex.num }}.</span>
                  <span v-html="renderMathHtml(ex.stem)"></span>
                </div>
                <div class="exam-paper-fig w-full sm:w-[228px] shrink-0">
                  <div class="exam-svg-wrap" v-html="ex.svg"></div>
                  <div v-if="ex.num" class="exam-fig-cap">第 {{ ex.num }} 题图</div>
                </div>
              </div>

              <!-- 纯题干或紧接全宽可拖动交互实验 -->
              <div v-else class="exam-paper-body math-rich">
                <span v-if="ex.num && !/^\s*\d+[.、）)]/.test(ex.stem)" class="exam-q-num">{{ ex.num }}.</span>
                <span v-html="renderMathHtml(ex.stem)"></span>
              </div>
            </div>
            <InteractiveModelLab v-if="ex.lab" :model-code="ex.lab" />
            <div v-else-if="!ex.stem && ex.svg" class="exam-paper-clip">
              <div class="exam-svg-wrap" v-html="ex.svg"></div>
            </div>

            <!-- 对应八上零超纲解答 -->
            <details class="text-xs">
              <summary class="cursor-pointer font-bold text-[#1f6f54] select-none px-3 py-2 rounded-lg bg-[#e8f3ee]/70 hover:bg-[#e8f3ee] transition">
                📖 展开八上零超纲分步解答与标准答案
              </summary>
              <div class="mt-2.5 p-3.5 rounded-xl bg-white border border-[#e6ece8] space-y-2">
                <template v-if="ex.qid && current.solutions?.[ex.qid]">
                  <ol class="list-decimal pl-5 space-y-1.5 math-rich">
                    <li v-for="(s, si) in current.solutions[ex.qid].steps" :key="si">
                      <span v-html="renderMathHtml(s)"></span>
                    </li>
                  </ol>
                  <div v-if="current.solutions[ex.qid].ans" class="p-2.5 rounded-lg bg-emerald-50 text-emerald-800 font-semibold math-rich" v-html="'标准答案：' + renderMathHtml(current.solutions[ex.qid].ans)"></div>
                </template>
                <template v-else-if="idx === 0 && current.solutions?.demo">
                  <ol class="list-decimal pl-5 space-y-1.5 math-rich">
                    <li v-for="(s, si) in current.solutions.demo.steps" :key="si">
                      <b v-if="Array.isArray(s)">{{ s[0] }}：</b>
                      <span v-html="renderMathHtml(Array.isArray(s) ? s[1] : s)"></span>
                    </li>
                  </ol>
                  <div v-if="current.solutions.demo.ans" class="p-2.5 rounded-lg bg-emerald-50 text-emerald-800 font-semibold math-rich" v-html="'标准答案：' + renderMathHtml(current.solutions.demo.ans)"></div>
                </template>
                <template v-else-if="idx > 0 && current.solutions?.prac?.[idx - 1]">
                  <ol class="list-decimal pl-5 space-y-1.5 math-rich">
                    <li v-for="(s, si) in current.solutions.prac[idx - 1].steps" :key="si">
                      <b v-if="Array.isArray(s)">{{ s[0] }}：</b>
                      <span v-html="renderMathHtml(Array.isArray(s) ? s[1] : s)"></span>
                    </li>
                  </ol>
                  <div v-if="current.solutions.prac[idx - 1].ans" class="p-2.5 rounded-lg bg-emerald-50 text-emerald-800 font-semibold math-rich" v-html="'标准答案：' + renderMathHtml(current.solutions.prac[idx - 1].ans)"></div>
                </template>
              </div>
            </details>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
