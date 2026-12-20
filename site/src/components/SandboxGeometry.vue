<script setup>
import { ref, computed } from 'vue'

const models = [
  {
    id: 'hand',
    badge: '全等压轴 · 高频模型 01',
    title: '手拉手旋转全等（共顶点双等腰直角）',
    scene: '题目只要出现“两个共顶点的等腰直角 / 等边三角形”，不用建系、不用相似，4 步固定收尾。',
    steps: [
      { t: '1. 锁定公共顶点与双等腰', d: '点 A 为公共顶点，△ABC 与 △ADE 均为等腰直角三角形（AB = AC，AD = AE，∠BAC = ∠DAE = 90°）。' },
      { t: '2. 连出“拉手线”构造旋转角', d: '连接 BD、CE：由 ∠BAC = ∠DAE，两边同加 ∠CAD，得夹角 ∠BAD = ∠CAE。' },
      { t: '3. SAS 证旋转三角形全等', d: '在 △ABD 与 △ACE 中：AB = AC，∠BAD = ∠CAE，AD = AE ⇒ △ABD ≌ △ACE（SAS）⇒ BD = CE。' },
      { t: '4. “8字模型”互余导角证垂直', d: '由全等得 ∠ABD = ∠ACE；在对顶角构成的“8字”中，∠BFC = ∠BAC = 90° ⇒ BD ⊥ CE，彻底证毕！' },
    ],
  },
  {
    id: 'kshape',
    badge: '勾股 + 全等 · 高频模型 02',
    title: '一线三垂直（K 字型全等）',
    scene: '等腰直角三角形顶点落在直线 l 上，向直线作双垂线，瞬间转化成“互余导角 + AAS 全等 + 勾股求边”。',
    steps: [
      { t: '1. 过两锐角顶点向直线 l 作垂线', d: '已知 ∠ACB = 90°、AC = BC，顶点 C 在直线 l 上。作 AM ⊥ l、BN ⊥ l，凑出一条直线上的三个直角。' },
      { t: '2. 平角互余导角（同角的余角相等）', d: '∠1 + ∠2 = 90°（直角三角形两锐角互余），且 ∠2 + ∠3 = 90°（平角减 90°）⇒ ∠1 = ∠3。' },
      { t: '3. AAS 证两直角三角形全等', d: '∠AMC = ∠CNB = 90°，∠1 = ∠3，AC = BC ⇒ △AMC ≌ △CNB（AAS）。' },
      { t: '4. 线段转移求长度', d: '由全等得 CM = BN、AM = CN ⇒ MN = MC + CN = BN + AM；若求 AB，直接在 Rt△ 中用勾股即可。' },
    ],
  },
]

const activeIdx = ref(0)
const step = ref(1)
const cur = computed(() => models[activeIdx.value])

function switchModel(i) {
  activeIdx.value = i
  step.value = 1
}
</script>

<template>
  <div class="bg-white border border-[#e4e8e3] rounded-3xl p-5 md:p-7 shadow-[0_12px_40px_-24px_rgba(20,31,26,0.18)]">
    <div class="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[#edf0ec]">
      <div class="flex flex-wrap gap-2">
        <button
          v-for="(m, idx) in models"
          :key="m.id"
          @click="switchModel(idx)"
          class="px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition cursor-pointer"
          :class="activeIdx === idx ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3] text-[#141f1a] hover:border-[#1f6f54]'"
        >
          {{ m.title }}
        </button>
      </div>
      <span class="text-xs px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200 font-semibold">
        🛡 仅用上海八上工具 · 零超纲
      </span>
    </div>

    <div class="grid lg:grid-cols-[1.15fr_1fr] gap-6 mt-5 items-center">
      <!-- 左侧动态 SVG 画布 -->
      <div class="space-y-3.5">
        <div class="rounded-2xl bg-[#f7f9f7] border border-[#e4e8e3] p-4 flex flex-col items-center">
          <div class="w-full flex items-center justify-between text-[11px] text-[#5a6b62] mb-2">
            <span>{{ cur.badge }}</span>
            <span class="font-semibold text-[#1f6f54]">可点击下方按钮亲自演练</span>
          </div>

          <!-- 模型 1：手拉手全等 -->
          <svg v-if="activeIdx === 0" viewBox="0 0 460 275" class="w-full max-w-lg h-auto">
            <!-- 原始双等腰直角三角形 -->
            <polygon points="190,48 92,188 228,188" fill="rgba(31,111,84,0.08)" stroke="#1f6f54" stroke-width="2.2" />
            <polygon points="190,48 318,96 270,210" fill="rgba(37,99,235,0.07)" stroke="#2563eb" stroke-width="2.2" />

            <!-- 第 2 步：拉手辅助线 BD、CE -->
            <g :style="{ opacity: step >= 2 ? 1 : 0, transition: 'opacity .3s' }">
              <line x1="92" y1="188" x2="318" y2="96" stroke="#dc2626" stroke-width="2.5" stroke-dasharray="7 5" />
              <line x1="228" y1="188" x2="270" y2="210" stroke="#dc2626" stroke-width="2.5" stroke-dasharray="7 5" />
            </g>

            <!-- 第 3 步：高亮全等三角形 -->
            <g :style="{ opacity: step >= 3 ? 1 : 0, transition: 'opacity .3s' }">
              <polygon points="190,48 92,188 318,96" fill="rgba(220,38,38,0.12)" stroke="#dc2626" stroke-width="2.2" />
              <rect x="128" y="236" width="204" height="26" rx="8" fill="#ffffff" stroke="#fca5a5" />
              <text x="230" y="253" text-anchor="middle" fill="#b91c1c" font-size="12.5" font-weight="700">△ABD ≌ △ACE（SAS）</text>
            </g>

            <!-- 第 4 步：8字垂直高亮 -->
            <g :style="{ opacity: step >= 4 ? 1 : 0, transition: 'opacity .3s' }">
              <circle cx="241" cy="127" r="15" fill="rgba(217,119,6,0.14)" stroke="#d97706" stroke-width="2" />
              <rect x="262" y="114" width="124" height="24" rx="6" fill="#fffbeb" stroke="#fcd34d" />
              <text x="324" y="130" text-anchor="middle" fill="#b45309" font-size="12" font-weight="700">BD ⊥ CE（90°）</text>
            </g>

            <!-- 顶点与标注 -->
            <circle cx="190" cy="48" r="4.5" fill="#141f1a" /><text x="184" y="36" font-size="14" font-weight="700" fill="#141f1a">A</text>
            <circle cx="92" cy="188" r="4.5" fill="#141f1a" /><text x="74" y="196" font-size="14" font-weight="700" fill="#141f1a">B</text>
            <circle cx="228" cy="188" r="4.5" fill="#141f1a" /><text x="218" y="208" font-size="14" font-weight="700" fill="#141f1a">C</text>
            <circle cx="318" cy="96" r="4.5" fill="#141f1a" /><text x="327" y="100" font-size="14" font-weight="700" fill="#141f1a">D</text>
            <circle cx="270" cy="210" r="4.5" fill="#141f1a" /><text x="278" y="224" font-size="14" font-weight="700" fill="#141f1a">E</text>
          </svg>

          <!-- 模型 2：一线三垂直 -->
          <svg v-else viewBox="0 0 460 275" class="w-full max-w-lg h-auto">
            <!-- 直线 l -->
            <line x1="28" y1="205" x2="432" y2="205" stroke="#64748b" stroke-width="2.2" />
            <text x="405" y="195" font-size="12" fill="#64748b" font-weight="600">直线 l</text>
            <!-- 等腰直角三角形 ACB -->
            <polygon points="108,82 225,205 348,88" fill="rgba(31,111,84,0.08)" stroke="#1f6f54" stroke-width="2.4" />
            <!-- 第 1 步：作双垂线 -->
            <g :style="{ opacity: step >= 1 ? 1 : 0, transition: 'opacity .3s' }">
              <line x1="108" y1="82" x2="108" y2="205" stroke="#2563eb" stroke-width="2.2" stroke-dasharray="6 4" />
              <line x1="348" y1="88" x2="348" y2="205" stroke="#2563eb" stroke-width="2.2" stroke-dasharray="6 4" />
              <rect x="108" y="193" width="12" height="12" fill="none" stroke="#2563eb" stroke-width="1.6" />
              <rect x="336" y="193" width="12" height="12" fill="none" stroke="#2563eb" stroke-width="1.6" />
            </g>
            <!-- 第 2 步：互余导角 -->
            <g :style="{ opacity: step >= 2 ? 1 : 0, transition: 'opacity .3s' }">
              <text x="172" y="194" font-size="12" fill="#dc2626" font-weight="700">∠1</text>
              <text x="218" y="176" font-size="12" fill="#dc2626" font-weight="700">90°</text>
              <text x="256" y="194" font-size="12" fill="#dc2626" font-weight="700">∠3</text>
              <text x="115" y="114" font-size="12" fill="#dc2626" font-weight="700">∠2</text>
            </g>
            <!-- 第 3 步：全等高亮 -->
            <g :style="{ opacity: step >= 3 ? 1 : 0, transition: 'opacity .3s' }">
              <polygon points="108,82 108,205 225,205" fill="rgba(37,99,235,0.12)" />
              <polygon points="225,205 348,205 348,88" fill="rgba(217,119,6,0.14)" />
              <rect x="130" y="236" width="200" height="26" rx="8" fill="#ffffff" stroke="#93c5fd" />
              <text x="230" y="253" text-anchor="middle" fill="#1d4ed8" font-size="12.5" font-weight="700">△AMC ≌ △CNB（AAS）</text>
            </g>
            <!-- 第 4 步：线段转化 -->
            <g :style="{ opacity: step >= 4 ? 1 : 0, transition: 'opacity .3s' }">
              <rect x="132" y="22" width="196" height="26" rx="8" fill="#ecfdf5" stroke="#6ee7b7" />
              <text x="230" y="39" text-anchor="middle" fill="#065f46" font-size="12" font-weight="700">MN = MC + CN = BN + AM</text>
            </g>
            <circle cx="108" cy="82" r="4.5" fill="#141f1a" /><text x="96" y="72" font-size="14" font-weight="700">A</text>
            <circle cx="225" cy="205" r="4.5" fill="#141f1a" /><text x="220" y="224" font-size="14" font-weight="700">C</text>
            <circle cx="348" cy="88" r="4.5" fill="#141f1a" /><text x="355" y="82" font-size="14" font-weight="700">B</text>
            <text x="100" y="224" font-size="13" fill="#2563eb" font-weight="700">M</text>
            <text x="342" y="224" font-size="13" fill="#2563eb" font-weight="700">N</text>
          </svg>
        </div>

        <!-- 步骤控制器 -->
        <div class="flex items-center justify-between gap-2">
          <button
            @click="step = Math.max(1, step - 1)"
            :disabled="step <= 1"
            class="px-4 py-2 rounded-xl border border-[#e4e8e3] text-xs font-semibold hover:bg-[#f2f6f3] disabled:opacity-40 cursor-pointer transition"
          >
            ← 上一步
          </button>
          <div class="flex items-center gap-1.5">
            <button
              v-for="n in 4"
              :key="n"
              @click="step = n"
              class="h-2 rounded-full transition-all cursor-pointer"
              :class="n === step ? 'w-7 bg-[#1f6f54]' : n < step ? 'w-2.5 bg-[#1f6f54]/45' : 'w-2.5 bg-[#dce2dd]'"
            />
          </div>
          <button
            @click="step = Math.min(4, step + 1)"
            :disabled="step >= 4"
            class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:bg-[#175741] disabled:opacity-40 cursor-pointer transition"
          >
            下一步（画辅助线）→
          </button>
        </div>
      </div>

      <!-- 右侧四步推理链 -->
      <div class="space-y-2.5">
        <p class="text-xs text-[#5a6b62] leading-relaxed mb-3">{{ cur.scene }}</p>
        <button
          v-for="(s, idx) in cur.steps"
          :key="idx"
          @click="step = idx + 1"
          class="w-full text-left p-3.5 rounded-2xl border transition cursor-pointer"
          :class="idx + 1 === step ? 'border-[#1f6f54] bg-[#eef6f2] shadow-xs' : idx + 1 < step ? 'border-[#e4e8e3] bg-[#fafaf7]' : 'border-[#edf0ec] opacity-60 hover:opacity-90'"
        >
          <div class="text-xs font-bold" :class="idx + 1 === step ? 'text-[#1f6f54]' : 'text-[#141f1a]'">{{ s.t }}</div>
          <div class="text-xs text-[#5a6b62] mt-1 leading-relaxed">{{ s.d }}</div>
        </button>
      </div>
    </div>
  </div>
</template>
