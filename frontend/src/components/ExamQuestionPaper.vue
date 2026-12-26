<script setup>
import { ref, computed } from 'vue'
import { renderMathHtml } from '../utils/mathFmt'
import QuestionOnionCard from './QuestionOnionCard.vue'
import EnglishPassagePaper from './EnglishPassagePaper.vue'
import ChineseReadingPaper from './ChineseReadingPaper.vue'

const props = defineProps({
  q: { type: Object, required: true },
  compact: { type: Boolean, default: false },
})
const emit = defineEmits(['zoom-img', 'jump-kp'])

// 默认关闭条件高亮：平时一眼看去就是干净逼真的上海期末印刷真题卷；点按钮或展开剥洋葱时自动高亮！
const hlOn = ref(false)

const stemRaw = computed(() => props.q?.rich?.stem_tagged || props.q?.stem_txt || '')
const hasConditions = computed(() => /\[c[1-4]:/.test(stemRaw.value))
const isPhyQ = computed(() => String(props.q?.qid || '').includes('_PHY_') || String(props.q?.exam || '').includes('物理'))
const isChemQ = computed(() => String(props.q?.qid || '').includes('_CHEM_') || /^C\d{2}_Q/.test(String(props.q?.qid || '')) || String(props.q?.exam || '').includes('化学'))
const isEngQ = computed(() => String(props.q?.qid || '').includes('_ENG_') || /^E\d{2}_Q/.test(String(props.q?.qid || '')) || String(props.q?.exam || '').includes('英语') || String(props.q?.subject || '') === '英语')
const isCnQ = computed(() => String(props.q?.qid || '').includes('_CN_') || /^L\d{2}_Q/.test(String(props.q?.qid || '')) || String(props.q?.exam || '').includes('语文') || String(props.q?.subject || '') === '语文')
const isPassageMode = computed(() => props.q?.rich?.mode === 'passage' && !props.q?.q_images?.length)
const isCnPassageMode = computed(() => props.q?.rich?.mode === 'cn_passage' && !props.q?.q_images?.length)
const showLeadingNum = computed(() => {
  const num = props.q?.num
  if (!num) return false
  return !/^\s*\d+[.、）)]/.test(stemRaw.value)
})

function onOnionToggle(isOpen) {
  if (hasConditions.value) {
    hlOn.value = !!isOpen
  }
}
</script>

<template>
  <!-- 英语新卷型语篇题：沉浸双栏语篇台；语文文言对比/现代文阅读题：古籍宣纸双栏阅读台 -->
  <EnglishPassagePaper
    v-if="isPassageMode"
    :q="q"
    :compact="compact"
    @jump-kp="(k) => emit('jump-kp', k)"
  />
  <ChineseReadingPaper
    v-else-if="isCnPassageMode"
    :q="q"
    :compact="compact"
    @jump-kp="(k) => emit('jump-kp', k)"
  />
  <div v-else class="space-y-2.5 min-w-0 max-w-full">
    <!-- 若自带真实扫描原图则直接展示原图 -->
    <div v-if="q.q_images?.length" class="space-y-1.5">
      <img
        v-for="u in q.q_images"
        :key="u"
        :src="u"
        loading="lazy"
        @click="emit('zoom-img', u)"
        class="w-full rounded-xl border border-[#e6ece8] bg-white cursor-zoom-in"
        alt="原卷真题"
      />
    </div>

    <!-- 方案 B：微暖真卷扫描质感 · 高仿真上海期末印刷试卷切题卡 -->
    <div
      v-else-if="stemRaw"
      class="exam-paper-clip"
      :class="{ 'hl-on': hlOn, 'is-compact': compact }"
    >
      <div class="exam-paper-micro">
        <span>{{ isCnQ ? '八年级第一学期期末语文 · 统编五四新教材同源真题' : (isEngQ ? '八年级第一学期期末英语 · 沪教新教材同源真题' : (isChemQ ? '八年级第一学期期末化学 · 沪教新教材同源真题' : (isPhyQ ? '八年级第一学期期末物理 · 沪科新教材同源真题' : '八年级第一学期期末数学 · 同源考法真题'))) }}</span>
        <div class="flex items-center gap-2">
          <span v-if="q.section || q.num" class="hidden sm:inline">
            {{ q.num ? `题位 #${q.num}` : '' }}{{ q.num && q.section ? ' · ' : '' }}{{ q.section || '' }}
          </span>
          <button
            v-if="hasConditions"
            type="button"
            @click="hlOn = !hlOn"
            class="exam-hl-btn"
            :class="{ on: hlOn }"
            :title="hlOn ? '关闭条件标色，还原干净真卷题面' : '像荧光笔一样标出题干中的条件 ①②③'"
          >
            {{ hlOn ? '✨ 已标色 ①②③' : '🧅 条件标色' }}
          </button>
        </div>
      </div>

      <!-- 含几何图：上海真卷经典「左题干 + 右黑白细线几何图（下方标注第 N 题图）」 -->
      <div v-if="q.svg_code" class="flex flex-col sm:flex-row items-start gap-3.5">
        <div class="flex-1 min-w-0 exam-paper-body math-rich">
          <span v-if="showLeadingNum" class="exam-q-num">{{ q.num }}.</span>
          <span v-html="renderMathHtml(stemRaw)"></span>
        </div>
        <div class="exam-paper-fig w-full sm:w-[218px] shrink-0">
          <div class="exam-svg-wrap" v-html="q.svg_code"></div>
          <div v-if="q.num" class="exam-fig-cap">第 {{ q.num }} 题图</div>
        </div>
      </div>

      <!-- 纯代数 / 填空 / 选择题面 -->
      <div v-else class="exam-paper-body math-rich">
        <span v-if="showLeadingNum" class="exam-q-num">{{ q.num }}.</span>
        <span v-html="renderMathHtml(stemRaw)"></span>
      </div>
    </div>

    <!-- 仅有图无文本时的兜底 -->
    <div v-if="!stemRaw && q.svg_code" class="exam-paper-clip">
      <div class="exam-svg-wrap" v-html="q.svg_code"></div>
    </div>

    <!-- 五步剥洋葱解析（展开时自动点亮题干上的荧光笔条件 ①②③，收起自动还原干净试卷！） -->
    <QuestionOnionCard
      v-if="q.rich?.deductions?.length"
      :rich="q.rich"
      :answer-txt="q.answer_txt"
      @jump-kp="(k) => emit('jump-kp', k)"
      @toggle="onOnionToggle"
    />
    <details v-else class="text-xs">
      <summary class="cursor-pointer text-[#2563eb] font-semibold select-none">查看答案与分步解析</summary>
      <div class="mt-2 space-y-2">
        <div
          v-if="q.answer_safe || q.answer_txt"
          class="px-2.5 py-1.5 rounded-lg bg-emerald-50 text-emerald-800 font-semibold math-rich"
          v-html="'答案：' + renderMathHtml(q.answer_safe || q.answer_txt)"
        ></div>
        <img
          v-for="su in q.sol_images"
          :key="su"
          :src="su"
          loading="lazy"
          @click="emit('zoom-img', su)"
          class="w-full rounded-lg border border-[#e6ece8] bg-white cursor-zoom-in"
          alt="答案与解析"
        />
        <div
          v-if="!q.sol_images?.length && q.analysis_txt"
          class="p-2.5 rounded-lg bg-[#f9faf9] text-[#475569] math-rich"
          v-html="renderMathHtml(q.analysis_txt)"
        ></div>
      </div>
    </details>
  </div>
</template>
