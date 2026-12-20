<script setup>
import { ref, computed } from 'vue'

const kps = [
  {
    code: '21.6',
    name: '根与系数关系（韦达定理）+ 判别式',
    tag: '必考 · 23/68 套覆盖',
    one: '见“两根 m、n”先写 m + n = −b/a、mn = c/a；含参数求最值时，第一行必须先写 Δ ≥ 0 定参数范围！',
    formula: 'x₁ + x₂ = −b/a ， x₁·x₂ = c/a （前提：a ≠ 0 且 Δ = b² − 4ac ≥ 0）',
    pitfalls: [
      '配方算出顶点后直接当最小值，忘了 Δ ≥ 0 限制的端点才是真正最值',
      '代入 −b/a 时漏写负号，或漏除二次项系数 a',
    ],
    order: '① 先写 Δ ≥ 0 定范围 → ② 写韦达两式 → ③ 把目标式化成 (x₁+x₂) 与 x₁x₂ 组合 → ④ 配方并结合第 ① 步范围取端点',
    cheat: '口诀：有参先 Δ，见根先韦达，最值看端点！',
    examples: [
      {
        id: 'e1',
        src: '原创改编 · 上海期末解答压轴风格',
        stem: '已知关于 x 的方程 x² − 2kx + k² − 4k + 12 = 0 有两个实数根 x₁、x₂，求 (x₁ + 2)(x₂ + 2) 的最小值。',
        ans: '25（当 k = 3 时取到）',
        steps: [
          '由方程有两个实数根：Δ = (−2k)² − 4(k² − 4k + 12) = 16k − 48 ≥ 0 ⇒ k ≥ 3。',
          '由韦达定理：x₁ + x₂ = 2k，x₁x₂ = k² − 4k + 12。',
          '展开目标式：(x₁ + 2)(x₂ + 2) = x₁x₂ + 2(x₁ + x₂) + 4 = (k² − 4k + 12) + 4k + 4 = k² + 16。',
          '因为 k ≥ 3，所以当 k = 3 时最小值为 3² + 16 = 25。（验算：k=3 时 x₁=x₂=3，(3+2)²=25 ✓）',
        ],
      },
      {
        id: 'e2',
        src: '原创改编 · 上海期末填空高频风格',
        stem: '若 m、n 是方程 x² − 5x − 2 = 0 的两个实数根，则 m² + n² = ________。',
        ans: '29',
        steps: [
          '先验 Δ = 25 − 4×1×(−2) = 33 > 0，有两实根。',
          '由韦达定理：m + n = 5，mn = −2。',
          'm² + n² = (m + n)² − 2mn = 5² − 2×(−2) = 29。',
        ],
      },
    ],
  },
  {
    code: '22.3',
    name: '勾股定理与无图分类讨论',
    tag: '压轴高频 · 56/68 套覆盖',
    one: '题干“没有配图”的几何填空，90% 要分两种图形讨论：高在三角形内部（锐角）还是外部（钝角）、已知边是斜边还是直角边。',
    formula: 'a² + b² = c² ；常见勾股数：(3,4,5)、(5,12,13)、(8,15,17)、(7,24,25)',
    pitfalls: [
      '只画锐角三角形（高在内部），直接漏掉钝角三角形（高在外部）的第二个答案',
      '默认题中较大的数一定是斜边，忘了它也可能是直角边',
    ],
    order: '① 看清有没有配图 → ② 分别画“锐角/钝角”或“斜边/直角边”两种草图 → ③ 勾股求线段 → ④ 检查三角形三边关系',
    cheat: '口诀：几何无图必分类，画完两图再动笔！',
    examples: [
      {
        id: 'e3',
        src: '原创改编 · 上海期末填空易错风格',
        stem: '在 △ABC 中，AB = 15，AC = 20，BC 边上的高 AD = 12，则 BC 的长为 ________。',
        ans: '25 或 7',
        steps: [
          '在 Rt△ABD 中，BD = √(15² − 12²) = 9；在 Rt△ACD 中，CD = √(20² − 12²) = 16。',
          '情况 1（高 AD 在 △ABC 内部）：BC = BD + CD = 9 + 16 = 25。',
          '情况 2（高 AD 在 △ABC 外部）：BC = CD − BD = 16 − 9 = 7（检验 15+7 > 20 成立）。',
        ],
      },
      {
        id: 'e4',
        src: '原创改编 · 基础必刷风格',
        stem: '已知直角三角形的两条边长分别为 6 和 8，则第三条边的长为 ________。',
        ans: '10 或 2√7',
        steps: [
          '情况 1（6、8 都是直角边）：第三边为斜边 = √(6² + 8²) = 10。',
          '情况 2（8 是斜边、6 是直角边）：第三边 = √(8² − 6²) = √28 = 2√7。',
        ],
      },
    ],
  },
]

const idx = ref(0)
const marks = ref({})
const cur = computed(() => kps[idx.value])

function mark(id, v) {
  marks.value[id] = marks.value[id] === v ? '' : v
}
</script>

<template>
  <div class="bg-white border border-[#e4e8e3] rounded-3xl p-5 md:p-7 shadow-[0_12px_40px_-24px_rgba(20,31,26,0.18)] space-y-5">
    <div class="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[#edf0ec]">
      <div class="flex flex-wrap gap-2">
        <button
          v-for="(k, i) in kps"
          :key="k.code"
          @click="idx = i"
          class="px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition cursor-pointer"
          :class="idx === i ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3] hover:border-[#1f6f54]'"
        >
          {{ k.code }} {{ k.name }}
        </button>
      </div>
      <span class="text-xs text-[#5a6b62]">完整版内置本学期全部 <b class="text-[#1f6f54]">41</b> 个考点</span>
    </div>

    <div class="grid lg:grid-cols-[1.1fr_1fr] gap-5 items-start">
      <!-- 左：结构化考点精讲 -->
      <div class="space-y-3">
        <div class="flex flex-wrap items-center gap-2">
          <span class="font-mono text-xs px-2 py-0.5 rounded bg-[#e8f3ee] text-[#1f6f54] font-bold">{{ cur.code }}</span>
          <h3 class="text-base font-bold">{{ cur.name }}</h3>
          <span class="text-[11px] px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">{{ cur.tag }}</span>
        </div>

        <div class="p-3.5 rounded-2xl bg-[#eef6f2] border border-[#d2e7dc]">
          <div class="text-xs font-bold text-[#1f6f54] mb-1">💡 一句话讲透</div>
          <div class="text-xs md:text-sm leading-relaxed">{{ cur.one }}</div>
        </div>

        <div class="p-3.5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3]">
          <div class="text-xs font-bold mb-1">📐 核心公式速记</div>
          <div class="math-font text-sm font-semibold text-[#141f1a]">{{ cur.formula }}</div>
        </div>

        <div class="grid sm:grid-cols-2 gap-3">
          <div class="p-3.5 rounded-2xl bg-red-50/50 border border-red-200/80">
            <div class="text-xs font-bold text-red-700 mb-1">⚠️ 高频易错坑</div>
            <ul class="m-0 pl-4 space-y-1 text-xs leading-relaxed">
              <li v-for="p in cur.pitfalls" :key="p">{{ p }}</li>
            </ul>
          </div>
          <div class="p-3.5 rounded-2xl bg-emerald-50/50 border border-emerald-200/80">
            <div class="text-xs font-bold text-emerald-800 mb-1">🧭 答题逻辑顺序</div>
            <div class="text-xs leading-relaxed">{{ cur.order }}</div>
          </div>
        </div>

        <div class="p-3.5 rounded-2xl border border-dashed border-amber-300 bg-amber-50/60 text-xs">
          <b class="text-amber-900">📌 学霸小抄：</b><span class="text-amber-950">{{ cur.cheat }}</span>
        </div>
      </div>

      <!-- 右：同屏对照例题演练 -->
      <div class="space-y-3 bg-[#fafaf7] border border-[#e4e8e3] rounded-2xl p-4">
        <div class="flex items-center justify-between text-xs pb-2 border-b border-[#e4e8e3]">
          <b class="text-sm text-[#141f1a]">📝 同屏对照例题演练</b>
          <span class="text-[#5a6b62]">答案默认折叠，先想再看</span>
        </div>

        <div v-for="(q, qi) in cur.examples" :key="q.id" class="bg-white border border-[#e4e8e3] rounded-xl p-3.5 space-y-2.5">
          <div class="flex items-center gap-2 text-[11px]">
            <span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-bold">例 {{ qi + 1 }}</span>
            <span class="text-[#5a6b62]">{{ q.src }}</span>
          </div>
          <div class="text-xs md:text-sm leading-relaxed font-medium">{{ q.stem }}</div>

          <details class="text-xs">
            <summary class="cursor-pointer text-[#1f6f54] font-semibold select-none">展开八上零超纲分步解析</summary>
            <div class="mt-2 p-3 rounded-xl bg-[#f7f9f7] border border-[#e4e8e3] space-y-1.5">
              <div class="font-bold text-emerald-800">标准答案：{{ q.ans }}</div>
              <ol class="list-decimal pl-4 space-y-1 text-[#3a4a42] leading-relaxed">
                <li v-for="(st, si) in q.steps" :key="si">{{ st }}</li>
              </ol>
            </div>
          </details>

          <div class="flex gap-2 pt-1">
            <button
              @click="mark(q.id, 'ok')"
              class="flex-1 py-1.5 rounded-lg text-xs border transition cursor-pointer"
              :class="marks[q.id] === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-semibold' : 'border-[#e4e8e3] hover:border-emerald-500'"
            >
              ✓ 做对了
            </button>
            <button
              @click="mark(q.id, 'no')"
              class="flex-1 py-1.5 rounded-lg text-xs border transition cursor-pointer"
              :class="marks[q.id] === 'no' ? 'bg-red-600 text-white border-red-600 font-semibold' : 'border-[#e4e8e3] hover:border-red-500'"
            >
              ✗ 收入错题本
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
