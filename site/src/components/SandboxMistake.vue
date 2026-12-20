<script setup>
import { ref, computed } from 'vue'

const phase = ref(1) // 1 扫码拍卷 -> 2 错题卡 + 3题通关 -> 3 A4打印预览
const checks = ref([
  { id: 1, tag: '同考法 1', stem: '方程 x² − 4x + 1 = 0 两根为 a、b，则 a² + b² = ____。', ans: '14', res: '' },
  { id: 2, tag: '同考法 2', stem: '关于 x 的方程 x² − 2mx + m² − 2m + 6 = 0 有两实根，m 的范围是 ____。', ans: 'm ≥ 3', res: '' },
  { id: 3, tag: '同考法 3', stem: '方程 x² − 2px + p² − 2p + 4 = 0 两根为 x₁、x₂，求 (x₁+1)(x₂+1) 最小值。', ans: '9（p=2时）', res: '' },
])

const okCount = computed(() => checks.value.filter((c) => c.res === 'ok').length)
const passed = computed(() => okCount.value === 3)

function toggle(c, v) {
  c.res = c.res === v ? '' : v
}
</script>

<template>
  <div class="bg-white border border-[#e4e8e3] rounded-3xl p-5 md:p-7 shadow-[0_12px_40px_-24px_rgba(20,31,26,0.18)] space-y-5">
    <div class="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-[#edf0ec]">
      <div class="flex flex-wrap gap-2 text-xs">
        <button @click="phase = 1" class="px-3.5 py-1.5 rounded-xl font-semibold border cursor-pointer transition"
          :class="phase === 1 ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3]'">
          ① 手机扫码直拍
        </button>
        <button @click="phase = 2" class="px-3.5 py-1.5 rounded-xl font-semibold border cursor-pointer transition"
          :class="phase === 2 ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3]'">
          ② 同考法 3 题通关体验
        </button>
        <button @click="phase = 3" class="px-3.5 py-1.5 rounded-xl font-semibold border cursor-pointer transition"
          :class="phase === 3 ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-[#fafaf7] border-[#e4e8e3]'">
          ③ 护眼 A4 空白卷打印
        </button>
      </div>
      <span class="text-xs text-[#5a6b62]">所有照片与记录只存自家电脑</span>
    </div>

    <!-- 阶段 1：局域网手机扫码直拍 -->
    <div v-if="phase === 1" class="grid md:grid-cols-2 gap-5 items-center fade-up">
      <div class="p-5 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] space-y-3">
        <div class="text-xs font-bold text-[#1f6f54]">告别“导照片 → 拖文件夹 → 手动拼文档”</div>
        <h4 class="text-base font-bold">电脑打开工作台，手机同 Wi-Fi 扫一下就能直接拍整页试卷</h4>
        <p class="text-xs text-[#5a6b62] leading-relaxed">
          通过你自配的 AI 接口（支持 DeepSeek、阿里云百炼、硅基流动或本地模型，纯 BYOK），自动完成：识别错题号与考点 → 撰写「错在哪 / 为什么错 / 怎么改」→ 经八上超纲护栏校验 → 自动匹配 3 道同考法检验题。
        </p>
        <button @click="phase = 2" class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:bg-[#175741] cursor-pointer">
          模拟拍完上传 → 查看生成的错题卡
        </button>
      </div>
      <div class="p-5 rounded-2xl border border-[#e4e8e3] bg-[#f7f9f7] flex items-center gap-5">
        <div class="w-24 h-24 rounded-xl bg-white border border-[#e4e8e3] p-2 grid grid-cols-6 gap-0.5 shrink-0">
          <div v-for="i in 36" :key="i" :style="{ background: (i * 7 + 2) % 3 ? '#141f1a' : 'transparent' }" />
        </div>
        <div class="text-xs space-y-1.5">
          <div class="font-bold">局域网直传 · 不经任何第三方云</div>
          <div class="text-[#5a6b62]">· 手机/iPad 连同一 Wi-Fi 即扫即用</div>
          <div class="text-[#5a6b62]">· 手机和 iPad 访问不占用 2 台授权设备名额</div>
          <div class="text-[#5a6b62]">· 识别不准的题目支持手动点选微调</div>
        </div>
      </div>
    </div>

    <!-- 阶段 2：错题卡 + 同考法 3 题交互通关 -->
    <div v-else-if="phase === 2" class="space-y-4 fade-up">
      <div class="p-4 rounded-2xl bg-[#fafaf7] border border-[#e4e8e3] flex flex-wrap items-center gap-3">
        <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white font-mono text-xs font-bold">M009</span>
        <b class="text-sm">21.6 韦达定理 + Δ≥0 最值</b>
        <span class="text-xs px-2 py-0.5 rounded-md bg-red-50 text-red-700">漏写 Δ≥0 定范围</span>
        <span class="ml-auto text-xs font-bold px-2.5 py-1 rounded-full"
          :class="passed ? 'bg-emerald-600 text-white' : 'bg-[#e8f3ee] text-[#1f6f54]'">
          {{ passed ? '🏆 已通关 3/3！' : `检验进度 ${okCount}/3（点下方按钮试试）` }}
        </span>
      </div>

      <div class="grid md:grid-cols-3 gap-3.5">
        <div v-for="c in checks" :key="c.id" class="p-4 rounded-2xl border border-[#e4e8e3] bg-[#fafaf7] flex flex-col gap-2.5">
          <div class="text-xs font-bold text-[#1f6f54]">{{ c.tag }}</div>
          <div class="text-xs leading-relaxed flex-1">{{ c.stem }}</div>
          <details class="text-xs">
            <summary class="cursor-pointer text-[#5a6b62] hover:text-[#1f6f54]">偷看答案</summary>
            <div class="mt-1 font-bold text-emerald-700">{{ c.ans }}</div>
          </details>
          <div class="flex gap-1.5 pt-1">
            <button @click="toggle(c, 'ok')" class="flex-1 py-1.5 rounded-lg text-xs border cursor-pointer transition"
              :class="c.res === 'ok' ? 'bg-emerald-600 text-white border-emerald-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-emerald-500'">
              做对了
            </button>
            <button @click="toggle(c, 'no')" class="flex-1 py-1.5 rounded-lg text-xs border cursor-pointer transition"
              :class="c.res === 'no' ? 'bg-red-600 text-white border-red-600 font-bold' : 'bg-white border-[#e4e8e3] hover:border-red-500'">
              又错了
            </button>
          </div>
        </div>
      </div>

      <div v-if="passed" class="p-3.5 rounded-2xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-900 flex flex-wrap items-center justify-between gap-2">
        <span>🎉 太棒了！3 道同考法全部做对，该错题自动标记为「已通关」，3 天后系统会提醒复测 1 题巩固记忆。</span>
        <button @click="phase = 3" class="font-bold text-[#1f6f54] hover:underline cursor-pointer">再看看 A4 打印卷 →</button>
      </div>
    </div>

    <!-- 阶段 3：护眼 A4 空白卷预览 -->
    <div v-else class="grid md:grid-cols-[1fr_320px] gap-5 items-center fade-up">
      <div class="p-6 rounded-2xl border border-[#d6ddd8] bg-white shadow-inner space-y-4">
        <div class="flex items-center justify-between border-b-2 border-[#141f1a] pb-2">
          <div>
            <div class="font-bold text-sm">八年级上数学 · 本周未通关错题重做卷（A4 空白护眼版）</div>
            <div class="text-[11px] text-[#5a6b62]">姓名：________ · 日期：2026-12-20 · 已自动隐藏答案与解析</div>
          </div>
          <span class="text-[11px] px-2 py-0.5 rounded bg-[#fafaf7] border border-[#e4e8e3]">第 1 页</span>
        </div>
        <div class="space-y-4 text-xs">
          <div>
            <b>1. [21.6 韦达定理 · 同考法 1]</b> 方程 x² − 4x + 1 = 0 两根为 a、b，则 a² + b² = ________。
            <div class="h-8 border-b border-dashed border-[#e4e8e3]"></div>
          </div>
          <div>
            <b>2. [21.6 韦达定理 · 同考法 3]</b> 方程 x² − 2px + p² − 2p + 4 = 0 两根为 x₁、x₂，求 (x₁+1)(x₂+1) 的最小值。
            <div class="h-16 border-b border-dashed border-[#e4e8e3]"></div>
          </div>
        </div>
      </div>

      <div class="space-y-3 text-xs">
        <div class="font-bold text-sm">少盯屏幕，拿笔在纸上画辅助线</div>
        <p class="text-[#5a6b62] leading-relaxed">
          家长都担心孩子刷题伤眼睛。学径内置 A4 打印排版，周末一键把本周「未通关错题 + 同考法检验题」打成干净空白卷，做完再回工作台对答案打卡。
        </p>
        <div class="p-3 rounded-xl bg-[#eef6f2] text-[#1f6f54] font-semibold">
          ✓ 自动隐藏原卷红笔与解析<br/>
          ✓ 自动留出草稿与解题空白区
        </div>
      </div>
    </div>
  </div>
</template>
