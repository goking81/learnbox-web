<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  q: { type: Object, required: true },
  compact: { type: Boolean, default: false },
})
const emit = defineEmits(['jump-kp'])

const rich = computed(() => props.q?.rich || {})
const sections = computed(() => rich.value.sections || [])
const subQuestions = computed(() => rich.value.sub_questions || [])

const radarOn = ref(false)
const activeEv = ref('')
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
 * 解析 [eN:...] / [v:...] / [t:...] 嵌套标签：
 * - [v:...] 开启雷达时标赭红（高频文言实词 / 描写手法 / 说明方法）
 * - [t:...] 开启雷达时标墨蓝（核心主旨句 / 中心句）
 * - [eN:...] 联动右侧小题时标暖黄证据句 + 证据 (N) 角标
 */
function renderCnHtml(raw) {
  let out = escHtml(raw)
  out = out.replace(/\[v:([^\]]+)\]/g, (_, inner) => {
    if (!radarOn.value) return inner
    return `<span class="cn-radar-v" title="高频实词 / 关键手法">${inner}</span>`
  })
  out = out.replace(/\[t:([^\]]+)\]/g, (_, inner) => {
    if (!radarOn.value) return inner
    return `<span class="cn-radar-t" title="中心句 / 核心主旨">${inner}</span>`
  })
  out = out.replace(/\[(e\d+):([^\]]+)\]/g, (_, eid, inner) => {
    const isOn = activeEv.value === eid
    const cls = isOn ? 'cn-ev-hit' : 'cn-ev-idle'
    const num = eid.slice(1)
    const badge = isOn ? `<span class="cn-ev-badge">证据 (${num})</span>` : ''
    return `<span class="${cls}" data-ev="${eid}">${badge}${inner}</span>`
  })
  out = out.replace(/\n/g, '<br/>')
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

function revealAll() {
  const next = {}
  for (const sq of subQuestions.value) next[sq.id] = true
  revealed.value = next
  if (subQuestions.value[0]?.evidence_id) activeEv.value = subQuestions.value[0].evidence_id
}

function resetAll() {
  chosen.value = {}
  revealed.value = {}
  activeEv.value = ''
}
</script>

<template>
  <div class="rounded-2xl border border-[#e3cfb9] bg-white shadow-xs overflow-hidden">
    <!-- 顶部栏 -->
    <div class="px-4 py-2.5 bg-gradient-to-r from-[#faf3ec] via-[#fdf9f4] to-white border-b border-[#ebdac7] flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2 min-w-0">
        <span class="px-2 py-0.5 rounded-md bg-[#8b4c28] text-white text-[11px] font-bold shrink-0">
          {{ rich.passage_type || '双栏精读台' }}
        </span>
        <span class="text-xs font-extrabold text-[#4a2611] truncate">
          {{ rich.passage_title || q.exam }}
        </span>
      </div>

      <div class="flex items-center gap-1.5 flex-wrap">
        <button
          type="button"
          @click="radarOn = !radarOn"
          class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition cursor-pointer flex items-center gap-1"
          :class="radarOn
            ? 'bg-[#8b4c28] text-white border-[#8b4c28] shadow-xs'
            : 'bg-white text-[#8b4c28] border-[#dfc5ad] hover:bg-[#faf3ec]'"
        >
          <span>🔍</span>
          <span>{{ radarOn ? '关闭实词/采分雷达（已开启）' : '开启实词/采分雷达' }}</span>
        </button>
        <button
          type="button"
          @click="revealAll"
          class="px-2 py-1 rounded-lg text-[11px] font-semibold bg-white border border-[#e5d4c2] text-[#5c2f16] hover:bg-[#faf3ec] cursor-pointer"
        >
          展开全部采分点
        </button>
        <button
          v-if="Object.keys(revealed).length || Object.keys(chosen).length"
          type="button"
          @click="resetAll"
          class="px-2 py-1 rounded-lg text-[11px] font-semibold bg-white border border-[#e5d4c2] text-[#786557] hover:bg-slate-50 cursor-pointer"
        >
          重置
        </button>
      </div>
    </div>

    <!-- 雷达图例条 -->
    <div v-if="radarOn || activeEv" class="px-4 py-1.5 bg-[#fdfaf6] border-b border-[#f0e4d6] flex flex-wrap items-center gap-3 text-[11px] text-[#5c2f16]">
      <span v-if="radarOn" class="inline-flex items-center gap-1">
        <span class="px-1.5 py-0.5 rounded bg-[#fde6d8] text-[#9a3412] font-bold border border-[#f5b794]">赭红</span>
        高频实词 / 描写手法 / 说明方法
      </span>
      <span v-if="radarOn" class="inline-flex items-center gap-1">
        <span class="px-1.5 py-0.5 rounded bg-[#e0f2fe] text-[#075985] font-bold border border-[#93c5fd]">墨蓝</span>
        中心句 / 核心主旨句
      </span>
      <span v-if="activeEv" class="inline-flex items-center gap-1">
        <span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 font-bold border border-amber-300">黄底</span>
        当前小题原文证据句
      </span>
    </div>

    <!-- 左文右题沉浸双栏区 -->
    <div class="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-[#efe4d7]">
      <!-- 左栏：古籍宣纸感原文 -->
      <div class="lg:col-span-7 p-4 sm:p-5 bg-[#fdfbf7] space-y-3.5">
        <div v-for="sec in sections" :key="sec.id" class="space-y-1.5">
          <div v-if="sec.label" class="inline-block px-2 py-0.5 rounded-md bg-[#f4e5d5] text-[#7a3f1e] text-[11px] font-extrabold">
            {{ sec.label }}
          </div>
          <div
            class="text-[14.5px] leading-[1.95] text-[#241a12] font-serif indent-7"
            v-html="renderCnHtml(sec.text)"
          ></div>
        </div>
        <div class="pt-2.5 border-t border-[#ede0d1] flex flex-wrap items-center justify-between gap-2 text-[11px] text-[#7d695a]">
          <span>💡 点击右侧任意题目的「定位原文 & 看采分点」，左侧自动黄底标出原文依据</span>
          <button v-if="activeEv" type="button" @click="activeEv = ''" class="text-[#8b4c28] hover:underline cursor-pointer">
            清除高亮
          </button>
        </div>
      </div>

      <!-- 右栏：联动多题与阅卷采分点拆解 -->
      <div class="lg:col-span-5 p-3.5 sm:p-4 bg-white space-y-3 max-h-[620px] overflow-y-auto">
        <div
          v-for="sq in subQuestions"
          :key="sq.id"
          class="rounded-xl border p-3 transition"
          :class="activeEv === sq.evidence_id
            ? 'border-[#8b4c28] bg-[#fdf9f4] shadow-xs'
            : 'border-[#eadccf] bg-white hover:border-[#d6b698]'"
        >
          <div class="text-xs font-bold text-[#3d2111] leading-relaxed">
            <span class="inline-block px-1.5 py-0.5 rounded bg-[#faf3ec] text-[#8b4c28] font-extrabold mr-1.5">{{ sq.label }}</span>
            <span>{{ sq.prompt }}</span>
          </div>

          <!-- 选择题选项（如有） -->
          <div v-if="sq.options?.length" class="mt-2 space-y-1.5">
            <button
              v-for="(opt, oi) in sq.options"
              :key="oi"
              type="button"
              @click="selectOption(sq, opt)"
              class="w-full text-left px-2.5 py-1.5 rounded-lg border text-xs transition cursor-pointer"
              :class="(() => {
                const l = String(opt).trim().charAt(0).toUpperCase()
                const ans = String(sq.answer || '').trim().charAt(0).toUpperCase()
                const pick = chosen[sq.id]
                if (pick) {
                  if (l === ans) return 'bg-emerald-50 border-emerald-500 text-emerald-900 font-bold'
                  if (l === pick && pick !== ans) return 'bg-rose-50 border-rose-400 text-rose-800 font-semibold'
                }
                return 'bg-[#fdfbf8] border-[#eadccf] text-[#2e241d] hover:border-[#8b4c28] hover:bg-[#faf3ec]'
              })()"
            >
              {{ opt }}
            </button>
          </div>

          <div class="mt-2 flex items-center justify-between gap-2 text-[11px]">
            <button type="button" @click="toggleReveal(sq)" class="font-bold text-[#8b4c28] hover:underline cursor-pointer">
              {{ revealed[sq.id] ? '收起采分点 ▲' : '定位原文 & 看采分点 ▼' }}
            </button>
            <button
              v-if="sq.kp"
              type="button"
              @click="emit('jump-kp', sq.kp)"
              class="px-1.5 py-0.5 rounded bg-[#faf3ec] text-[#8b4c28] hover:bg-[#f0decb] font-semibold cursor-pointer"
            >
              📖 {{ sq.kp }}
            </button>
          </div>

          <!-- 展开后的阅卷采分点与标准答案 -->
          <div v-if="revealed[sq.id]" class="mt-2.5 pt-2.5 border-t border-[#efe4d7] space-y-2 text-xs">
            <div class="p-2 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-950 leading-relaxed">
              <b class="text-emerald-800">参考满分答案：</b>{{ sq.answer }}
            </div>
            <div v-if="sq.score_points?.length" class="p-2 rounded-lg bg-[#faf3ec] border border-[#e6d0ba] space-y-1">
              <div class="text-[11px] font-extrabold text-[#7a3f1e]">🎯 上海阅卷采分点拆解：</div>
              <div v-for="(sp, si) in sq.score_points" :key="si" class="text-[11.5px] text-[#3d2111] leading-relaxed">
                • {{ sp }}
              </div>
            </div>
            <div v-if="sq.explain" class="text-[#4b3e35] leading-relaxed">
              <b class="text-[#5c2f16]">点拨：</b>{{ sq.explain }}
            </div>
            <div v-if="sq.pitfall" class="p-2 rounded-lg bg-amber-50/90 border border-amber-200 text-amber-950 text-[11px]">
              <b>⚠ 防扣分提醒：</b>{{ sq.pitfall }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部学霸策略 -->
    <div v-if="rich.scholar_tips" class="px-4 py-2.5 bg-[#faf4ed] border-t border-[#ebdac7] flex flex-wrap items-center justify-between gap-2 text-xs">
      <div class="text-[#5c2f16] leading-relaxed">
        <b>💡 语文抢分秘籍：</b>{{ rich.scholar_tips }}
      </div>
      <div v-if="rich.kps_used?.length" class="flex flex-wrap gap-1">
        <button
          v-for="ku in rich.kps_used"
          :key="ku.kp"
          type="button"
          @click="emit('jump-kp', ku.kp)"
          class="px-2 py-0.5 rounded-full bg-white border border-[#dfc5ad] text-[11px] font-semibold text-[#8b4c28] hover:bg-[#8b4c28] hover:text-white transition cursor-pointer"
        >
          {{ ku.kp }} {{ ku.name.slice(0, 12) }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
:deep(.cn-radar-v) {
  background: #fde6d8;
  color: #9a3412;
  border-bottom: 2px solid #c2410c;
  padding: 0 3px;
  border-radius: 3px;
  font-weight: 700;
}
:deep(.cn-radar-t) {
  background: #e0f2fe;
  color: #075985;
  border-bottom: 2px solid #0284c7;
  padding: 0 3px;
  border-radius: 3px;
  font-weight: 700;
}
:deep(.cn-ev-hit) {
  background: #fef3c7;
  box-shadow: 0 0 0 2px #f59e0b;
  border-radius: 4px;
  padding: 1px 4px;
}
:deep(.cn-ev-badge) {
  display: inline-block;
  font-family: -apple-system, "Microsoft YaHei", sans-serif;
  font-size: 10px;
  font-weight: 800;
  background: #d97706;
  color: #fff;
  padding: 0 5px;
  border-radius: 999px;
  margin-right: 4px;
  vertical-align: 1px;
}
</style>
