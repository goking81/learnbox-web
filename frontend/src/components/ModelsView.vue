<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'
import InteractiveModelLab from './InteractiveModelLab.vue'

const DRAGGABLE_CODES = new Set(['M14', 'M07', 'M16', 'M15'])

const props = defineProps({
  curriculumKey: String,
})
const emit = defineEmits(['zoom-img', 'open-license'])

const models = ref([])
const activeCode = ref('')
const vizStep = ref(1)
const svgWrap = ref(null)
const vizTab = ref('drag') // 'drag' | 'step' (当模型同时支持可拖动实验与分步图解时)

const current = computed(() => models.value.find((m) => m.code === activeCode.value) || models.value[0] || null)
const hasDragLab = computed(() => !!(current.value && !current.value.locked && DRAGGABLE_CODES.has(current.value.code)))

async function load() {
  const res = await api.listModels(props.curriculumKey)
  models.value = res.items || []
  if (models.value.length && !activeCode.value) {
    // 优先定位到第一个未锁定且带动态 SVG 图解的模型
    const withViz = models.value.find((m) => !m.locked && m.viz) || models.value.find((m) => !m.locked)
    activeCode.value = (withViz || models.value[0]).code
  }
  await nextTick()
  syncSvgStages()
}

function selectModel(code) {
  activeCode.value = code
  vizStep.value = 1
  vizTab.value = DRAGGABLE_CODES.has(code) ? 'drag' : 'step'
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

watch(() => props.curriculumKey, () => {
  activeCode.value = ''
  load()
})
onMounted(load)
</script>

<template>
  <div class="max-w-[1440px] mx-auto space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div>
        <h2 class="text-lg font-bold">压轴题专项突破 · 17 大高频模型（51 道真题）</h2>
        <p class="text-xs text-[#607268] mt-0.5">全部采用上海八上已学工具讲解（全等/勾股/面积法/等腰/方程），0 超纲</p>
      </div>
      <span class="text-xs px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
        🛡 51/51 题零超纲认证
      </span>
    </div>

    <div v-if="!models.length" class="bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
      当前学段暂无压轴模型数据，请切换至「八年级上」查看 17 个八上数学压轴模型。
    </div>

    <div v-else class="grid lg:grid-cols-[270px_1fr] gap-4 items-start">
      <!-- 左侧 17 模型导航 -->
      <div class="bg-white border border-[#dfe6e1] rounded-2xl p-3 lg:sticky lg:top-4 max-h-[80vh] overflow-y-auto space-y-1.5">
        <div class="text-xs font-bold text-[#607268] px-2 pb-1.5 border-b border-[#e6ece8]">17 个核心压轴模型</div>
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
          <span v-else-if="DRAGGABLE_CODES.has(m.code)" class="text-[10px] px-1.5 py-0.5 rounded bg-rose-100 text-rose-800 font-bold shrink-0">可拖</span>
          <span v-else-if="m.viz" class="text-[10px] px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-bold shrink-0">互动</span>
        </button>
      </div>

      <!-- 右侧模型精讲 + 动态图解 + 例题演练 -->
      <div v-if="current" class="space-y-4 min-w-0">
        <!-- 七块核心破题逻辑 -->
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-3.5">
          <div class="flex flex-wrap items-center gap-2 pb-3 border-b border-[#e6ece8]">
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
                免费体验版已开放 2 个带互动分步图解的经典几何压轴模型。激活完整版后即可离线解锁全部 17 个八上高频压轴模型与 51 道零超纲分步详解。
              </p>
              <button
                @click="emit('open-license')"
                class="px-5 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold shadow-xs hover:opacity-95 cursor-pointer"
              >
                🔑 输入激活码解锁全部 17 模型 →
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

        <!-- 可拖动 SVG 交互实验室 + 分步画辅助线图解 -->
        <div v-if="hasDragLab || current.viz" class="bg-white border border-blue-200 rounded-2xl p-5 space-y-4">
          <div v-if="hasDragLab && current.viz" class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#e6ece8]">
            <div class="inline-flex rounded-xl border border-[#dfe6e1] bg-[#f9faf9] p-0.5 text-xs">
              <button
                @click="vizTab = 'drag'"
                class="px-3 py-1 rounded-lg transition cursor-pointer"
                :class="vizTab === 'drag' ? 'bg-[#1f6f54] text-white font-semibold shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
              >
                🖐 动手拖动实验
              </button>
              <button
                @click="vizTab = 'step'; nextTick(syncSvgStages)"
                class="px-3 py-1 rounded-lg transition cursor-pointer"
                :class="vizTab === 'step' ? 'bg-[#1f6f54] text-white font-semibold shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
              >
                🎬 分步画辅助线
              </button>
            </div>
            <span class="text-[11px] text-[#607268]">先动手拖动感受不变量，再切分步看标准书写顺序</span>
          </div>

          <InteractiveModelLab v-if="hasDragLab && (!current.viz || vizTab === 'drag')" :model-code="current.code" />

          <template v-else-if="current.viz">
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
          </template>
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
              <span class="px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 font-semibold">{{ ex.year }}</span>
              <span class="text-[#607268]">{{ ex.exam }} · {{ ex.sec }}第 {{ ex.num }} 题</span>
            </div>

            <!-- 完整题干 + 精确 SVG 配图（先看题思考，再展开下方解答） -->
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
            <div
              v-else-if="ex.stem"
              class="p-3.5 rounded-xl border border-[#dfe6e1] bg-white text-xs md:text-sm text-[#17261f] leading-relaxed math-rich"
              v-html="renderMathHtml(ex.stem)"
            ></div>
            <div v-if="ex.svg" class="py-1" v-html="ex.svg"></div>

            <!-- 对应八上零超纲解答 -->
            <details class="text-xs">
              <summary class="cursor-pointer font-bold text-[#1f6f54] select-none px-3 py-2 rounded-lg bg-[#e8f3ee]/70 hover:bg-[#e8f3ee] transition">
                📖 展开八上零超纲分步解答与标准答案
              </summary>
              <div class="mt-2.5 p-3.5 rounded-xl bg-white border border-[#e6ece8] space-y-2">
                <template v-if="idx === 0 && current.solutions?.demo">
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
