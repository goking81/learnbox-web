<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  q: { type: Object, required: true },
  compact: { type: Boolean, default: false },
})
const emit = defineEmits(['jump-kp'])

const rich = computed(() => props.q?.rich || {})
const paragraphs = computed(() => rich.value.paragraphs || [])
const subQuestions = computed(() => rich.value.sub_questions || [])
const wordBank = computed(() => rich.value.word_bank || [])

// 默认关闭语法雷达，保持干净考场阅读体验；点击开启后红标三单/时态、紫标 U1–U6 语法！
const radarOn = ref(false)
// 当前高亮证据句 id（如 'e1'），展开或点击右侧小题时自动联动点亮左文！
const activeEv = ref('')
// 用户选中的选项 & 展开解析状态
const chosen = ref({})
const revealed = ref({})

watch(
  () => props.q?.qid,
  () => {
    activeEv.value = ''
    chosen.value = {}
    revealed.value = {}
  }
)

function escHtml(s) {
  return String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

/**
 * 递归解析 [e1:...] / [g:...] / [s3:...] 嵌套标签：
 * - [eN:...] 当 activeEv === 'eN' 时点亮暖黄证据句底纹
 * - [g:...]  当 radarOn 开启时点亮牛津紫 U1–U6 语法徽标
 * - [s3:...] 当 radarOn 开启时点亮砖红三单/时态提醒
 */
function renderPassageHtml(raw) {
  let out = escHtml(raw)
  // 先处理内层 [g:...] 和 [s3:...]
  out = out.replace(/\[g:([^\]]+)\]/g, (_, inner) => {
    if (!radarOn.value) return inner
    return `<span class="eng-radar-g" title="U1–U6 核心语法点">${inner}</span>`
  })
  out = out.replace(/\[s3:([^\]]+)\]/g, (_, inner) => {
    if (!radarOn.value) return inner
    return `<span class="eng-radar-s3" title="三单 / 时态一致重点">${inner}</span>`
  })
  // 再处理外层 [eN:...] 证据句
  out = out.replace(/\[(e\d+):([^\]]+)\]/g, (_, eid, inner) => {
    const isOn = activeEv.value === eid
    const cls = isOn ? 'eng-ev-hit' : 'eng-ev-idle'
    const num = eid.slice(1)
    const badge = isOn ? `<span class="eng-ev-badge">证据 (${num})</span>` : ''
    return `<span class="${cls}" data-ev="${eid}">${badge}${inner}</span>`
  })
  // 换行与加粗题空 (1) ______
  out = out.replace(/\n/g, '<br/>')
  out = out.replace(/\((\d+)\)\s*______/g, '<span class="eng-blank">($1) ______</span>')
  return out
}

function selectOption(sq, opt) {
  const letter = String(opt || '').trim().charAt(0).toUpperCase()
  chosen.value = { ...chosen.value, [sq.id]: letter }
  revealed.value = { ...revealed.value, [sq.id]: true }
  if (sq.evidence_id) activeEv.value = sq.evidence_id
}

function toggleReveal(sq) {
  const next = !revealed.value[sq.id]
  revealed.value = { ...revealed.value, [sq.id]: next }
  if (next && sq.evidence_id) {
    activeEv.value = sq.evidence_id
  } else if (!next && activeEv.value === sq.evidence_id) {
    activeEv.value = ''
  }
}

function isCorrectChoice(sq) {
  const pick = chosen.value[sq.id]
  if (!pick) return null
  const ans = String(sq.answer || '').trim().charAt(0).toUpperCase()
  return pick === ans
}

const answeredCount = computed(() => Object.keys(chosen.value).length)
const correctCount = computed(() =>
  subQuestions.value.filter((sq) => sq.options?.length && isCorrectChoice(sq) === true).length
)
const mcqTotal = computed(() => subQuestions.value.filter((sq) => sq.options?.length).length)

function revealAll() {
  const next = {}
  for (const sq of subQuestions.value) next[sq.id] = true
  revealed.value = next
  if (subQuestions.value[0]?.evidence_id) activeEv.value = subQuestions.value[0].evidence_id
}

function resetQuiz() {
  chosen.value = {}
  revealed.value = {}
  activeEv.value = ''
}
</script>

<template>
  <div class="rounded-2xl border border-[#cfc9e8] bg-white shadow-xs overflow-hidden">
    <!-- 顶部栏：语篇类型 + 标题 + 隐藏语法雷达开关 -->
    <div class="px-4 py-2.5 bg-gradient-to-r from-[#f2f0fa] via-[#f8f7fc] to-white border-b border-[#e2def2] flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2 min-w-0">
        <span class="px-2 py-0.5 rounded-md bg-[#574b90] text-white text-[11px] font-bold shrink-0">
          {{ rich.passage_type || '语篇精练' }}
        </span>
        <span class="text-xs font-extrabold text-[#2e2654] truncate">
          {{ rich.passage_title || q.exam }}
        </span>
        <span v-if="mcqTotal && answeredCount" class="text-[11px] px-2 py-0.5 rounded-full bg-white border border-[#cfc9e8] text-[#574b90] font-bold">
          已答 {{ answeredCount }}/{{ mcqTotal }} · 对 {{ correctCount }}
        </span>
      </div>

      <div class="flex items-center gap-1.5 flex-wrap">
        <button
          type="button"
          @click="radarOn = !radarOn"
          class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition cursor-pointer flex items-center gap-1"
          :class="radarOn
            ? 'bg-[#574b90] text-white border-[#574b90] shadow-xs'
            : 'bg-white text-[#574b90] border-[#cfc9e8] hover:bg-[#f2f0fa]'"
        >
          <span>🔍</span>
          <span>{{ radarOn ? '关闭语法雷达（已开启）' : '开启语法雷达' }}</span>
        </button>
        <button
          type="button"
          @click="revealAll"
          class="px-2 py-1 rounded-lg text-[11px] font-semibold bg-white border border-[#e2def2] text-[#4c427a] hover:bg-[#f2f0fa] cursor-pointer"
        >
          全部解析
        </button>
        <button
          v-if="answeredCount || Object.keys(revealed).length"
          type="button"
          @click="resetQuiz"
          class="px-2 py-1 rounded-lg text-[11px] font-semibold bg-white border border-[#e2def2] text-[#667085] hover:bg-slate-50 cursor-pointer"
        >
          重置
        </button>
      </div>
    </div>

    <!-- 语法雷达图例条（开启时展开） -->
    <div v-if="radarOn || activeEv" class="px-4 py-1.5 bg-[#faf9fd] border-b border-[#ece9f6] flex flex-wrap items-center gap-3 text-[11px] text-[#4c427a]">
      <span v-if="radarOn" class="inline-flex items-center gap-1">
        <span class="px-1.5 py-0.5 rounded bg-rose-100 text-rose-700 font-bold border border-rose-300">红标</span>
        三单 -s / 时态一致陷阱
      </span>
      <span v-if="radarOn" class="inline-flex items-center gap-1">
        <span class="px-1.5 py-0.5 rounded bg-[#ebe6fb] text-[#47388a] font-bold border border-[#c3b8ee]">紫标</span>
        U1–U6 核心连词 / 不定式语法
      </span>
      <span v-if="activeEv" class="inline-flex items-center gap-1">
        <span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 font-bold border border-amber-300">黄底</span>
        当前小题原文证据句（点击右侧小题切换）
      </span>
    </div>

    <!-- 左文右题沉浸双栏主工作区 -->
    <div class="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-[#ebe8f5]">
      <!-- 左栏：固定阅读文章（微暖护眼纸面感） -->
      <div class="lg:col-span-7 p-4 sm:p-5 bg-[#fdfcf8]">
        <!-- 选词填空词库方框 -->
        <div v-if="wordBank.length" class="mb-3.5 p-2.5 rounded-xl border border-dashed border-[#a59ad4] bg-[#f5f3fc]">
          <div class="text-[11px] font-bold text-[#574b90] mb-1.5">📦 词库方框（做题前先瞄一眼括号里的词性！）</div>
          <div class="flex flex-wrap gap-1.5">
            <span
              v-for="(w, idx) in wordBank"
              :key="idx"
              class="px-2 py-0.5 rounded-md bg-white border border-[#d6d0ed] text-xs font-bold text-[#2f2757]"
            >
              {{ w }}
            </span>
          </div>
        </div>

        <div class="space-y-3 text-[14.5px] leading-[1.9] text-[#1e1d26] font-serif">
          <p
            v-for="p in paragraphs"
            :key="p.id"
            class="indent-6 first:indent-0"
            v-html="renderPassageHtml(p.text)"
          ></p>
        </div>

        <div class="mt-4 pt-2.5 border-t border-[#ece7d9] flex flex-wrap items-center justify-between gap-2 text-[11px] text-[#7a748e]">
          <span>💡 点击右侧任意题目的「定位原文/看解析」，左侧自动黄底标出证据句</span>
          <button
            v-if="activeEv"
            type="button"
            @click="activeEv = ''"
            class="text-[#574b90] hover:underline cursor-pointer"
          >
            清除证据高亮
          </button>
        </div>
      </div>

      <!-- 右栏：联动多题交互区 -->
      <div class="lg:col-span-5 p-3.5 sm:p-4 bg-white space-y-3 max-h-[620px] overflow-y-auto">
        <div
          v-for="sq in subQuestions"
          :key="sq.id"
          class="rounded-xl border p-3 transition"
          :class="activeEv === sq.evidence_id
            ? 'border-[#574b90] bg-[#faf9fe] shadow-xs'
            : 'border-[#e7e4f2] bg-white hover:border-[#cfc9e8]'"
        >
          <div class="flex items-start justify-between gap-2">
            <div class="text-xs font-bold text-[#251f47] leading-relaxed">
              <span class="inline-block px-1.5 py-0.5 rounded bg-[#f2f0fa] text-[#574b90] font-extrabold mr-1.5">{{ sq.label }}</span>
              <span>{{ sq.prompt }}</span>
            </div>
          </div>

          <!-- 选择题 / 选词填空 / 信息匹配选项 -->
          <div v-if="sq.options?.length" class="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-1.5">
            <button
              v-for="(opt, oi) in sq.options"
              :key="oi"
              type="button"
              @click="selectOption(sq, opt)"
              class="text-left px-2.5 py-1.5 rounded-lg border text-xs transition cursor-pointer"
              :class="(() => {
                const l = String(opt).trim().charAt(0).toUpperCase()
                const ans = String(sq.answer || '').trim().charAt(0).toUpperCase()
                const pick = chosen[sq.id]
                if (pick) {
                  if (l === ans) return 'bg-emerald-50 border-emerald-500 text-emerald-900 font-bold'
                  if (l === pick && pick !== ans) return 'bg-rose-50 border-rose-400 text-rose-800 font-semibold'
                }
                return 'bg-[#fbfbfe] border-[#e4e1f0] text-[#2c2a3a] hover:border-[#574b90] hover:bg-[#f4f2fc]'
              })()"
            >
              {{ opt }}
            </button>
          </div>

          <!-- 操作条：定位证据句 + 展开解析 -->
          <div class="mt-2 flex items-center justify-between gap-2 text-[11px]">
            <button
              type="button"
              @click="toggleReveal(sq)"
              class="font-bold text-[#574b90] hover:underline cursor-pointer"
            >
              {{ revealed[sq.id] ? '收起解析 ▲' : (sq.options?.length ? '定位原文 & 看解析 ▼' : '查看满分答法 & 定位原文 ▼') }}
            </button>
            <button
              v-if="sq.kp"
              type="button"
              @click="emit('jump-kp', sq.kp)"
              class="px-1.5 py-0.5 rounded bg-[#f2f0fa] text-[#574b90] hover:bg-[#e4dff7] font-semibold cursor-pointer"
            >
              📖 {{ sq.kp }}
            </button>
          </div>

          <!-- 单小题答案与深度解析 -->
          <div v-if="revealed[sq.id]" class="mt-2.5 pt-2.5 border-t border-[#ebe8f5] space-y-1.5 text-xs">
            <div class="flex flex-wrap items-center gap-1.5">
              <span class="px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-900 font-extrabold">
                标准答案：{{ sq.answer }}
              </span>
              <span v-if="sq.options?.length && chosen[sq.id]" class="text-[11px] font-bold" :class="isCorrectChoice(sq) ? 'text-emerald-700' : 'text-rose-600'">
                {{ isCorrectChoice(sq) ? '✓ 答对了！' : `✗ 你选了 ${chosen[sq.id]}` }}
              </span>
            </div>
            <div class="text-[#374151] leading-relaxed">
              <b class="text-[#2f2757]">解析：</b>{{ sq.explain }}
            </div>
            <div v-if="sq.pitfall" class="p-2 rounded-lg bg-amber-50/90 border border-amber-200 text-amber-900 text-[11px] leading-relaxed">
              <b>⚠ 易错排雷：</b>{{ sq.pitfall }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部学霸语篇总策略 -->
    <div v-if="rich.scholar_tips" class="px-4 py-2.5 bg-[#f7f6fc] border-t border-[#e7e3f4] flex flex-wrap items-center justify-between gap-2 text-xs">
      <div class="text-[#3b316b] leading-relaxed">
        <b>💡 语篇抢分策略：</b>{{ rich.scholar_tips }}
      </div>
      <div v-if="rich.kps_used?.length" class="flex flex-wrap gap-1">
        <button
          v-for="ku in rich.kps_used"
          :key="ku.kp"
          type="button"
          @click="emit('jump-kp', ku.kp)"
          class="px-2 py-0.5 rounded-full bg-white border border-[#cfc9e8] text-[11px] font-semibold text-[#574b90] hover:bg-[#574b90] hover:text-white transition cursor-pointer"
        >
          {{ ku.kp }} {{ ku.name.slice(0, 12) }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
:deep(.eng-radar-s3) {
  background: #fee2e2;
  color: #b91c1c;
  border-bottom: 2px solid #dc2626;
  padding: 0 4px;
  border-radius: 4px;
  font-weight: 700;
}
:deep(.eng-radar-g) {
  background: #ede9fe;
  color: #4c1d95;
  border-bottom: 2px solid #6d28d9;
  padding: 0 4px;
  border-radius: 4px;
  font-weight: 700;
}
:deep(.eng-ev-hit) {
  background: #fef3c7;
  box-shadow: 0 0 0 2px #fcd34d;
  border-radius: 4px;
  padding: 1px 4px;
  transition: background 0.2s ease;
}
:deep(.eng-ev-badge) {
  display: inline-block;
  font-family: -apple-system, "Microsoft YaHei", sans-serif;
  font-size: 10px;
  font-weight: 800;
  background: #d97706;
  color: #fff;
  padding: 0 5px;
  border-radius: 999px;
  margin-right: 5px;
  vertical-align: 1px;
}
:deep(.eng-blank) {
  font-family: -apple-system, "Microsoft YaHei", sans-serif;
  font-weight: 800;
  color: #574b90;
  background: #f2f0fa;
  padding: 0 5px;
  border-radius: 4px;
}
</style>
