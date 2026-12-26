<script setup>
import { ref, computed } from 'vue'
import { renderMathHtml } from '../utils/mathFmt'

const props = defineProps({
  rich: Object,
  answerTxt: String,
  defaultOpen: { type: Boolean, default: false },
})
const emit = defineEmits(['jump-kp', 'toggle'])
const isOpen = ref(!!props.defaultOpen)

const condPillMap = {
  1: 'bg-[#e6f6ee] text-[#14533c] border-[#a7dec4]',
  2: 'bg-[#e8f1ff] text-[#1e40af] border-[#bfdbfe]',
  3: 'bg-[#fef2f2] text-[#991b1b] border-[#fecaca]',
  4: 'bg-[#f3e8ff] text-[#6b21a8] border-[#e9d5ff]',
}
const condDotMap = {
  1: 'bg-[#1f6f54]',
  2: 'bg-[#2563eb]',
  3: 'bg-[#dc2626]',
  4: 'bg-[#9333ea]',
}

const isQuick3 = computed(() => props.rich?.mode === 'quick3')

const kpsList = computed(() => {
  if (props.rich?.kps_used?.length) return props.rich.kps_used
  const seen = new Set()
  const out = []
  for (const d of props.rich?.deductions || []) {
    if (d.kp && !seen.has(d.kp)) {
      seen.add(d.kp)
      out.push({ kp: d.kp, name: d.kp_name || d.kp })
    }
  }
  return out
})
</script>

<template>
  <details
    v-if="rich?.deductions?.length"
    :open="defaultOpen"
    @toggle="isOpen = $event.target.open; emit('toggle', isOpen)"
    class="text-xs border border-[#dfe6e1] rounded-xl overflow-hidden bg-white min-w-0 max-w-full"
  >
    <summary class="px-3 py-2.5 bg-[#f4faf7] cursor-pointer font-bold text-[#1f6f54] select-none hover:bg-[#e8f3ee] flex items-center justify-between gap-2">
      <span v-if="isQuick3">⚡ 展开三步直觉破题（抓关键信息 → 核心本质与排坑 → 大白话口诀）</span>
      <span v-else>🧅 展开五步剥洋葱解析（找条件 → 条件生条件 → 知识点直达 → 学霸 Tips）</span>
      <span class="text-[10px] font-normal text-[#607268] shrink-0">{{ isOpen ? '点击收起 ▴' : '点击展开 ▾' }}</span>
    </summary>

    <!-- 物理概念/生活现象小题专属：清爽三步直觉破题（绝不硬套冗长五步） -->
    <div v-if="isQuick3" class="p-3.5 space-y-3">
      <div v-if="answerTxt" class="px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 font-bold math-rich">
        🎯 标准答案：<span v-html="renderMathHtml(answerTxt)"></span>
      </div>

      <div v-if="rich.conditions?.[0]" class="p-2.5 rounded-lg border bg-[#edf5fc] border-[#bdd7ec] text-[#123859] math-rich">
        <span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white text-[10px] font-bold mr-1.5">第1步 · 抓关键信息</span>
        <span v-html="renderMathHtml(rich.conditions[0].text)"></span>
      </div>

      <div class="p-2.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-1.5">
          <span class="font-bold text-[#17261f] flex items-center gap-1.5">
            <span class="px-1.5 py-0.5 rounded bg-[#2563eb] text-white text-[10px]">第2步</span>
            <span>核心本质与避坑排错</span>
          </span>
          <div class="flex flex-wrap gap-1">
            <button
              v-for="ku in kpsList"
              :key="ku.kp"
              type="button"
              @click="emit('jump-kp', ku.kp)"
              class="px-2 py-0.5 rounded bg-[#e8f3ee] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] font-semibold text-[10px] transition cursor-pointer"
            >
              📖 {{ ku.kp }} {{ ku.name }} ↗
            </button>
          </div>
        </div>
        <div class="math-rich text-[#334155]" v-html="renderMathHtml(rich.deductions[0].action)"></div>
        <div v-if="rich.pitfalls" class="p-2 rounded-lg bg-red-50/70 border border-red-200 text-[#7f1d1d] math-rich">
          <b>⚠️ 最容易栽的坑：</b><span v-html="renderMathHtml(rich.pitfalls)"></span>
        </div>
      </div>

      <div v-if="rich.scholar_tips" class="p-2.5 rounded-lg border border-dashed border-amber-300 bg-amber-50/70 math-rich">
        <div class="font-bold text-amber-900 mb-0.5">💡 第3步 · 学霸大白话口诀</div>
        <div class="text-amber-950" v-html="renderMathHtml(rich.scholar_tips)"></div>
      </div>
    </div>

    <!-- 数学全题型 + 物理实验/作图/综合计算大题：完整五步剥洋葱 -->
    <div v-else class="p-3.5 space-y-3.5">
      <div v-if="answerTxt" class="px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 font-bold math-rich">
        🎯 标准答案：<span v-html="renderMathHtml(answerTxt)"></span>
      </div>

      <!-- 1. 找条件 -->
      <div v-if="rich.conditions?.length" class="space-y-1.5">
        <div class="font-bold text-[#17261f] flex items-center gap-1.5">
          <span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white text-[10px]">第1步</span>
          <span>看题目，找条件</span>
        </div>
        <div class="grid gap-1.5">
          <div
            v-for="c in rich.conditions"
            :key="c.id"
            class="flex items-start gap-2 p-2 rounded-lg border"
            :class="condPillMap[c.id] || condPillMap[1]"
          >
            <span
              class="w-4 h-4 rounded-full text-white text-[10px] font-bold flex items-center justify-center shrink-0 mt-1"
              :class="condDotMap[c.id] || condDotMap[1]"
            >{{ c.id }}</span>
            <div class="math-rich flex-1">
              <b>条件 {{ c.id }}：</b><span v-html="renderMathHtml(c.text)"></span>
            </div>
          </div>
        </div>
      </div>

      <!-- 2. 条件生条件（多级逻辑推演链 + 每步直链知识点） -->
      <div class="space-y-1.5">
        <div class="font-bold text-[#17261f] flex items-center gap-1.5">
          <span class="px-1.5 py-0.5 rounded bg-[#2563eb] text-white text-[10px]">第2步</span>
          <span>条件生条件 · 层层推演（不懂点右侧直达知识点）</span>
        </div>
        <div class="space-y-1.5">
          <template v-for="(d, idx) in rich.deductions" :key="idx">
            <div class="p-2.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] space-y-1.5">
              <div class="flex flex-wrap items-center justify-between gap-1.5">
                <div class="flex flex-wrap items-center gap-1">
                  <span class="px-1.5 py-0.5 rounded bg-[#17261f] text-white text-[10px] font-bold">{{ d.stage }}</span>
                  <span
                    v-for="ft in d.from_tags"
                    :key="ft"
                    class="px-1.5 py-0.5 rounded bg-white border border-[#cfe0d7] text-[#1f6f54] text-[10px] font-semibold"
                  >{{ ft }}</span>
                </div>
                <button
                  v-if="d.kp"
                  type="button"
                  @click="emit('jump-kp', d.kp)"
                  class="px-2 py-0.5 rounded bg-[#e8f3ee] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] font-semibold text-[10px] transition cursor-pointer"
                  title="点击直接学习本步用到的知识点"
                >
                  📖 {{ d.kp }} {{ d.kp_name }} ↗
                </button>
              </div>
              <div class="math-rich text-[#334155]">
                <b>推演：</b><span v-html="renderMathHtml(d.action)"></span>
              </div>
              <div class="math-rich px-2.5 py-1 rounded bg-emerald-50 border border-emerald-200 text-emerald-950 font-semibold">
                ➜ <span v-html="renderMathHtml(d.yields)"></span>
              </div>
            </div>
            <div v-if="idx < rich.deductions.length - 1" class="text-center text-[#1f6f54] font-bold text-[11px] leading-none">↓ 推出的条件继续往下推</div>
          </template>
        </div>
      </div>

      <!-- 3. 串联知识点直达 -->
      <div v-if="kpsList.length" class="space-y-1.5">
        <div class="font-bold text-[#17261f] flex items-center gap-1.5">
          <span class="px-1.5 py-0.5 rounded bg-purple-700 text-white text-[10px]">第3步</span>
          <span>本题知识点直达学习</span>
        </div>
        <div class="flex flex-wrap gap-1.5">
          <button
            v-for="ku in kpsList"
            :key="ku.kp"
            type="button"
            @click="emit('jump-kp', ku.kp)"
            class="px-2.5 py-1 rounded-lg border border-[#1f6f54]/35 bg-[#e8f3ee]/70 hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] font-semibold text-[11px] transition cursor-pointer"
          >
            📖 {{ ku.kp }} {{ ku.name }} →
          </button>
        </div>
      </div>

      <!-- 4. 关键点 & 易错点 -->
      <div v-if="rich.key_point || rich.pitfalls" class="grid sm:grid-cols-2 gap-2">
        <div v-if="rich.key_point" class="p-2.5 rounded-lg bg-blue-50/50 border border-blue-200 math-rich">
          <div class="font-bold text-blue-900 mb-0.5">🔑 第4步 · 破题关键点</div>
          <div class="text-[#1e293b]" v-html="renderMathHtml(rich.key_point)"></div>
        </div>
        <div v-if="rich.pitfalls" class="p-2.5 rounded-lg bg-red-50/50 border border-red-200 math-rich">
          <div class="font-bold text-red-800 mb-0.5">⚠️ 高频易错点</div>
          <div class="text-[#451a03]" v-html="renderMathHtml(rich.pitfalls)"></div>
        </div>
      </div>

      <!-- 5. 学霸 Tips -->
      <div v-if="rich.scholar_tips" class="p-3 rounded-lg border border-dashed border-amber-300 bg-amber-50/60 math-rich">
        <div class="font-bold text-amber-900 mb-0.5">💬 第5步 · 学霸 Tips（大白话思路）</div>
        <div class="text-amber-950" v-html="renderMathHtml(rich.scholar_tips)"></div>
      </div>
    </div>
  </details>
</template>
