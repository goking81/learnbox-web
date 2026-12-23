<script setup>
/**
 * LearnBox · 上海新教材八上「可拖动动点 SVG 交互微实验室」（纯离线零依赖，鼠标 + 触屏通用）
 *
 * 支持内嵌到对应例题卡片或官网演示的精确模式：
 * - 'M14'        : 将军饮马（AC=2, BD=4, CD=8，拖动河岸红点 P，三点共线自动磁吸变绿锁死最小值 10.00）
 * - 'M15_rotate' : 等腰 Rt△ABC 旋转 90°（拖动斜边红点 E + 旋转角滑块，亲眼看 F 恒在高度 FK=2 的水平线上）
 * - 'M15_fold'   : 矩形 ABCD (6×8) 沿折痕 BE 翻折 0°→180°（实时翻折 + 延长 BF 交 CD 于 G）
 * - 'M16_perp'   : 到两定点等距 → 垂直平分线（拖点 P 实时比对 PB 与 PC 并留痕描点）
 * - 'M16_circle' : 到定点等距 → 圆轨迹（拖点 P 保持 PO = 6.00 自动留痕画圆）
 * - 'M16_bisector': 到角两边等距 → 角平分线（拖点 P 实时比对 PD 与 PE 并留痕）
 */
import { ref, computed, watch, onBeforeUnmount } from 'vue'

const props = defineProps({
  modelCode: {
    type: String,
    required: true,
  },
})

function getSvgCoords(ev, svgEl) {
  if (!svgEl) return { x: 0, y: 0 }
  const rect = svgEl.getBoundingClientRect()
  const vb = svgEl.viewBox.baseVal
  return {
    x: ((ev.clientX - rect.left) / rect.width) * vb.width,
    y: ((ev.clientY - rect.top) / rect.height) * vb.height,
  }
}

function rightAnglePath(vx, vy, ax, ay, bx, by, sz = 8.5) {
  const da = Math.hypot(ax - vx, ay - vy) || 1
  const db = Math.hypot(bx - vx, by - vy) || 1
  const ux = ((ax - vx) / da) * sz
  const uy = ((ay - vy) / da) * sz
  const wx = ((bx - vx) / db) * sz
  const wy = ((by - vy) / db) * sz
  return `${(vx + ux).toFixed(1)},${(vy + uy).toFixed(1)} ${(vx + ux + wx).toFixed(1)},${(vy + uy + wy).toFixed(1)} ${(vx + wx).toFixed(1)},${(vy + wy).toFixed(1)}`
}

// =========================================================================
// 1. M14：将军饮马（AC=2, BD=4, CD=8 -> 直线 AB' 精确最小值 = 10.00）
// =========================================================================
const m14Svg = ref(null)
const m14Scale = 28
const m14Y = 162
const m14A = { x: 148, y: m14Y - 2 * m14Scale }
const m14B = { x: 148 + 8 * m14Scale, y: m14Y - 4 * m14Scale }
const m14Bp = { x: m14B.x, y: m14Y + 4 * m14Scale }
const m14OptX = m14A.x + (m14B.x - m14A.x) * (2 / 6) // CP = 8/3
const m14Px = ref(326)
const m14ShowMirror = ref(true)
const m14Dragging = ref(false)

const m14Metrics = computed(() => {
  const px = m14Px.value
  const ap = Math.hypot(px - m14A.x, m14Y - m14A.y) / m14Scale
  const pb = Math.hypot(px - m14B.x, m14Y - m14B.y) / m14Scale
  const cp = (px - m14A.x) / m14Scale
  const total = ap + pb
  const isOpt = Math.abs(px - m14OptX) < 1.5
  return {
    ap: ap.toFixed(2),
    pb: pb.toFixed(2),
    cp: cp.toFixed(2),
    total: total.toFixed(2),
    diff: Math.max(0, total - 10.0).toFixed(2),
    isOpt,
  }
})

function m14StartDrag(ev) {
  m14Dragging.value = true
  ev.currentTarget.setPointerCapture?.(ev.pointerId)
  m14MoveDrag(ev)
}
function m14MoveDrag(ev) {
  if (!m14Dragging.value) return
  const pt = getSvgCoords(ev, m14Svg.value)
  let x = Math.max(66, Math.min(454, pt.x))
  if (Math.abs(x - m14OptX) < 8) x = m14OptX
  m14Px.value = x
}
function m14EndDrag() {
  m14Dragging.value = false
}

// =========================================================================
// 2. M15_fold：矩形 ABCD (AB=6, AD=8, E为AD中点) 沿 BE 翻折 0°→180°
// =========================================================================
const m15FoldPct = ref(100)
let m15FoldAnim = null

const fA = { x: 112, y: 42 }
const fD = { x: 320, y: 42 }
const fC = { x: 320, y: 198 }
const fB = { x: 112, y: 198 }
const fE = { x: 216, y: 42 } // AE = ED = 4 (26px/unit)
const fM = { x: 112 + (36 / 13) * 26, y: 198 - (54 / 13) * 26 }
const fF = { x: 112 + (72 / 13) * 26, y: 198 - (30 / 13) * 26 }
const fG = { x: 320, y: 198 - (10 / 3) * 26 } // 延长 BF 交 CD 于 G (DG = 8/3)

const m15FoldState = computed(() => {
  const t = m15FoldPct.value / 100
  const cosA = Math.cos(Math.PI * t)
  return {
    Ap: { x: fM.x + cosA * (fA.x - fM.x), y: fM.y + cosA * (fA.y - fM.y) },
    angleDeg: Math.round(t * 180),
    isFlat: m15FoldPct.value === 100,
  }
})

function m15PlayFold() {
  if (m15FoldAnim) {
    clearInterval(m15FoldAnim)
    m15FoldAnim = null
    return
  }
  if (m15FoldPct.value >= 100) m15FoldPct.value = 0
  m15FoldAnim = setInterval(() => {
    m15FoldPct.value = Math.min(100, m15FoldPct.value + 3)
    if (m15FoldPct.value >= 100) {
      clearInterval(m15FoldAnim)
      m15FoldAnim = null
    }
  }, 26)
}

// =========================================================================
// 3. M15_rotate：等腰 Rt△ABC (AC=BC=4, D为AC中点) 拖点 E + 旋转 90° 看 F 轨迹
// =========================================================================
const m15RotDeg = ref(90)
const m15ET = ref(0.35)
const m15Svg = ref(null)
const m15DraggingE = ref(false)
let m15RotAnim = null

const rA = { x: 108, y: 236 }
const rC = { x: 276, y: 236 }
const rB = { x: 276, y: 68 }
const rD = { x: 192, y: 236 }
const rUnit = 42

const m15RotState = computed(() => {
  const t = m15ET.value
  const E = { x: rA.x + t * (rB.x - rA.x), y: rA.y + t * (rB.y - rA.y) }
  const th = (m15RotDeg.value * Math.PI) / 180
  const dx = rD.x - E.x
  const dyMath = -(rD.y - E.y)
  const fx = dx * Math.cos(th) - dyMath * Math.sin(th)
  const fyMath = dx * Math.sin(th) + dyMath * Math.cos(th)
  const F = { x: E.x + fx, y: E.y - fyMath }
  const deLen = Math.hypot(dx, dyMath) / rUnit
  const dfLen = Math.hypot(F.x - rD.x, F.y - rD.y) / rUnit
  const cfLen = Math.hypot(F.x - rC.x, F.y - rC.y) / rUnit
  const fkHeight = (rC.y - F.y) / rUnit
  return {
    E,
    F,
    K: { x: F.x, y: rC.y },
    de: deLen.toFixed(2),
    df: dfLen.toFixed(2),
    cf: cfLen.toFixed(2),
    fk: fkHeight.toFixed(2),
    is90: m15RotDeg.value === 90,
  }
})

function m15StartDragE(ev) {
  m15DraggingE.value = true
  ev.currentTarget.setPointerCapture?.(ev.pointerId)
  m15MoveDragE(ev)
}
function m15MoveDragE(ev) {
  if (!m15DraggingE.value) return
  const pt = getSvgCoords(ev, m15Svg.value)
  const vx = rB.x - rA.x
  const vy = rB.y - rA.y
  const proj = ((pt.x - rA.x) * vx + (pt.y - rA.y) * vy) / (vx * vx + vy * vy)
  m15ET.value = Math.max(0.0, Math.min(0.92, proj))
}
function m15EndDragE() {
  m15DraggingE.value = false
}

function m15PlayRot() {
  if (m15RotAnim) {
    clearInterval(m15RotAnim)
    m15RotAnim = null
    return
  }
  if (m15RotDeg.value >= 90) m15RotDeg.value = 0
  m15RotAnim = setInterval(() => {
    m15RotDeg.value = Math.min(90, m15RotDeg.value + 3)
    if (m15RotDeg.value >= 90) {
      clearInterval(m15RotAnim)
      m15RotAnim = null
    }
  }, 28)
}

// =========================================================================
// 4. M16_circle / M16_perp / M16_bisector：三条基本轨迹拖点留痕
// =========================================================================
const m16Svg = ref(null)
const m16SubMode = computed(() => {
  if (props.modelCode === 'M16_circle') return 'circle'
  if (props.modelCode === 'M16_perp') return 'perp'
  if (props.modelCode === 'M16_bisector') return 'bisector'
  return 'circle'
})
const m16Pos = ref({ x: 344, y: 155 })
const m16Trail = ref([])
const m16Dragging = ref(false)
let m16Timer = null

const m16CircleO = { x: 260, y: 155 }
const m16CircleR = 84 // 14px = 1 单位 -> 对应 r = 6.00！
const m16PerpB = { x: 148, y: 188 }
const m16PerpC = { x: 372, y: 188 } // BC = 4 (56px = 1 单位 -> 224px)

function m16InitPos() {
  m16StopAuto()
  m16Trail.value = []
  if (m16SubMode.value === 'circle') {
    m16Pos.value = { x: m16CircleO.x + m16CircleR, y: m16CircleO.y }
  } else if (m16SubMode.value === 'perp') {
    m16Pos.value = { x: 260, y: 123.3 } // 恰好落在 ∠B=30° 射线与 BC 中垂线交点！
  }
  m16RecordIfOnLocus()
}

const m16Status = computed(() => {
  const p = m16Pos.value
  if (m16SubMode.value === 'circle') {
    const d = Math.hypot(p.x - m16CircleO.x, p.y - m16CircleO.y)
    const on = Math.abs(d - m16CircleR) < 1.8
    return {
      on,
      d1Label: 'PO 实时长',
      d1: (d / 14).toFixed(2),
      d2Label: '定半径 r',
      d2: '6.00',
      rule: '圆心 P 到定点 O 的距离始终等于半径 6，所以 P 的轨迹是以 O 为圆心、6 为半径的圆',
    }
  }
  const db = Math.hypot(p.x - m16PerpB.x, p.y - m16PerpB.y)
  const dc = Math.hypot(p.x - m16PerpC.x, p.y - m16PerpC.y)
  const on = Math.abs(p.x - 260) < 1.8
  return {
    on,
    d1Label: 'PB 实时长',
    d1: (db / 56).toFixed(2),
    d2Label: 'PC 实时长',
    d2: (dc / 56).toFixed(2),
    rule: '到两定点 B、C 距离相等的点 P 必落在 BC 的垂直平分线上；当 P 同时落在 AB 上时，PB ≈ 2.31',
  }
})

function m16RecordIfOnLocus() {
  if (!m16Status.value.on) return
  const p = m16Pos.value
  const exists = m16Trail.value.some((q) => Math.hypot(q.x - p.x, q.y - p.y) < 10)
  if (!exists && m16Trail.value.length < 90) {
    m16Trail.value.push({ x: p.x, y: p.y })
  }
}

function m16StartDrag(ev) {
  m16StopAuto()
  m16Dragging.value = true
  ev.currentTarget.setPointerCapture?.(ev.pointerId)
  m16MoveDrag(ev)
}
function m16MoveDrag(ev) {
  if (!m16Dragging.value) return
  const pt = getSvgCoords(ev, m16Svg.value)
  let x = Math.max(32, Math.min(488, pt.x))
  let y = Math.max(26, Math.min(280, pt.y))
  if (m16SubMode.value === 'circle') {
    const dx = x - m16CircleO.x
    const dy = y - m16CircleO.y
    const dist = Math.hypot(dx, dy) || 1
    if (Math.abs(dist - m16CircleR) < 16) {
      x = m16CircleO.x + (dx / dist) * m16CircleR
      y = m16CircleO.y + (dy / dist) * m16CircleR
    }
  } else {
    if (Math.abs(x - 260) < 16) x = 260
  }
  m16Pos.value = { x, y }
  m16RecordIfOnLocus()
}
function m16EndDrag() {
  m16Dragging.value = false
}

function m16StopAuto() {
  if (m16Timer) {
    clearInterval(m16Timer)
    m16Timer = null
  }
}

function m16PlayAuto() {
  m16StopAuto()
  m16Trail.value = []
  let step = 0
  const total = 36
  m16Timer = setInterval(() => {
    const t = step / total
    if (m16SubMode.value === 'circle') {
      const ang = t * Math.PI * 2
      m16Pos.value = { x: m16CircleO.x + m16CircleR * Math.cos(ang), y: m16CircleO.y + m16CircleR * Math.sin(ang) }
    } else {
      m16Pos.value = { x: 260, y: 42 + t * 224 }
    }
    m16RecordIfOnLocus()
    step += 1
    if (step > total) m16StopAuto()
  }, 34)
}

watch(
  () => props.modelCode,
  () => {
    m16StopAuto()
    if (m15FoldAnim) {
      clearInterval(m15FoldAnim)
      m15FoldAnim = null
    }
    if (m15RotAnim) {
      clearInterval(m15RotAnim)
      m15RotAnim = null
    }
    if (props.modelCode.startsWith('M16')) {
      m16InitPos()
    }
  },
  { immediate: true },
)

onBeforeUnmount(() => {
  m16StopAuto()
  if (m15FoldAnim) clearInterval(m15FoldAnim)
  if (m15RotAnim) clearInterval(m15RotAnim)
})
</script>

<template>
  <!-- ==================== M14：将军饮马可拖动实验（带原题题干 + 触发信号 + 折叠思路） ==================== -->
  <div v-if="modelCode === 'M14'" class="space-y-3 rounded-2xl bg-white border border-emerald-200/80 p-3 sm:p-3.5">
    <!-- 对应上海新八上原题题干卡 -->
    <div class="rounded-xl bg-[#fafaf7] border border-[#dce4df] p-3 sm:p-3.5 space-y-2">
      <div class="flex flex-wrap items-center gap-1.5 text-[11px]">
        <span class="px-2 py-0.5 rounded-full bg-[#1f6f54] text-white font-bold">对应例题 · 将军饮马</span>
        <span class="px-2 py-0.5 rounded-full bg-amber-50 border border-amber-200 text-amber-900 font-semibold">题型识别：两定点同侧 + 直线动点 P + 求 AP + PB 最短</span>
        <span class="sm:ml-auto text-[#5a6b62] font-medium">上海新八上 · 第 22 章（0 超纲）</span>
      </div>
      <div class="exam-paper text-xs sm:text-[13px] math-rich">
        如图（“将军饮马”经典模型），<span class="cond cond-teal">点 A、B 位于河岸直线 l 的同一侧<span class="cond-sup">1</span></span>，过 A、B 分别作直线 l 的垂线，垂足为 C、D，测得 <span class="cond cond-blue">AC = 2，BD = 4，CD = 8<span class="cond-sup">2</span></span>。动点 P 在河岸直线 l 上移动。<br />
        （1）求折线路径 <span class="cond cond-red">AP + PB 的最小值<span class="cond-sup">3</span></span>（可直接在下方拖动红点 P 亲手验证）；<br />
        （2）当 AP + PB 取得最小值时，求垂足间距 CP 的长。
      </div>
      <details class="text-xs">
        <summary class="cursor-pointer text-[#1f6f54] font-bold hover:underline select-none">展开【零超纲答案与关键思路】</summary>
        <div class="exam-sol space-y-1 text-xs math-rich">
          <div><span class="sol-tag">【答案】</span><b>（1）最小值为 10；（2）CP = <span class="m-frac"><span class="m-num">8</span><span class="m-den">3</span></span></b>（约 2.67）。</div>
          <div><span class="sol-tag">【思路】</span>作 B 关于直线 l 的对称点 B′（B′D = BD = 4），由垂直平分线性质恒有 PB = PB′，故 AP + PB = AP + PB′ ≥ AB′；当 A、P、B′ 三点共线时最短。过 A 作 AE ⊥ BB′ 构成 Rt△AEB′（横距 8、纵距 2+4=6），勾股得 AB′ = 10；连 CB′ 用面积法：S<sub>△ACB′</sub> = <span class="m-frac"><span class="m-num">1</span><span class="m-den">2</span></span>×2×8 = 8，又 S<sub>△ACP</sub> + S<sub>△B′CP</sub> = CP + 2CP = 3CP，故 CP = <span class="m-frac"><span class="m-num">8</span><span class="m-den">3</span></span>（0 相似）。</div>
        </div>
      </details>
    </div>

    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-[11px] px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800 font-bold">🖐 可直接拖动本题动点</span>
        <span class="text-xs font-bold text-[#17261f]">按住河岸红点 P 左右拖动，观察 AP + PB 变化</span>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <button
          @click="m14ShowMirror = !m14ShowMirror"
          class="px-2.5 py-1.5 rounded-lg border cursor-pointer transition"
          :class="m14ShowMirror ? 'bg-[#e8f3ee] border-[#1f6f54] text-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1] text-[#607268]'"
        >
          {{ m14ShowMirror ? '👁 已显示对称点 B′' : '👁 显示对称点 B′' }}
        </button>
        <button
          @click="m14Px = m14OptX"
          class="px-2.5 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer"
        >
          🎯 吸附最短点
        </button>
        <button
          @click="m14Px = 326"
          class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-white hover:bg-[#f4f6f4] cursor-pointer"
        >
          ↺ 重置
        </button>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-xl bg-[#fafaf7] border border-[#dfe6e1] p-2 overflow-hidden">
        <svg
          ref="m14Svg"
          viewBox="0 0 520 302"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m14MoveDrag"
          @pointerup="m14EndDrag"
          @pointercancel="m14EndDrag"
        >
          <rect x="20" y="156" width="480" height="12" rx="6" fill="#dbeafe" fill-opacity="0.7" />
          <line x1="20" y1="162" x2="500" y2="162" stroke="#2563eb" stroke-width="2" />
          <text x="486" y="151" font-size="11.5" font-weight="700" fill="#2563eb" text-anchor="end">河岸直线 l</text>

          <g v-if="m14ShowMirror">
            <line :x1="m14B.x" :y1="m14B.y" :x2="m14Bp.x" :y2="m14Bp.y" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4,4" />
            <polyline :points="rightAnglePath(m14B.x, m14Y, m14B.x - 20, m14Y, m14B.x, m14B.y, 8)" fill="none" stroke="#64748b" stroke-width="1.3" />
            <line
              :x1="m14A.x" :y1="m14A.y" :x2="m14Bp.x" :y2="m14Bp.y"
              :stroke="m14Metrics.isOpt ? '#16a34a' : '#cbd5e1'"
              :stroke-width="m14Metrics.isOpt ? 2.6 : 1.6"
              stroke-dasharray="6,4"
            />
            <line :x1="m14Px" :y1="m14Y" :x2="m14Bp.x" :y2="m14Bp.y" stroke="#16a34a" stroke-width="2" stroke-dasharray="5,3" />
            <circle :cx="m14Bp.x" :cy="m14Bp.y" r="4.5" fill="#16a34a" />
            <text :x="m14Bp.x + 14" :y="m14Bp.y + 4" font-size="13" font-weight="700" fill="#16a34a">B′（对称点）</text>
            <text :x="(m14Px + m14Bp.x) / 2 - 10" :y="(m14Y + m14Bp.y) / 2 + 16" font-size="11" font-weight="700" fill="#16a34a">PB′ = {{ m14Metrics.pb }}</text>
            <circle :cx="m14OptX" :cy="m14Y" r="3.5" fill="none" stroke="#16a34a" stroke-width="1.5" stroke-dasharray="2,2" />
          </g>

          <line :x1="m14A.x" :y1="m14A.y" :x2="m14Px" :y2="m14Y" :stroke="m14Metrics.isOpt ? '#16a34a' : '#dc2626'" stroke-width="2.6" />
          <line :x1="m14Px" :y1="m14Y" :x2="m14B.x" :y2="m14B.y" :stroke="m14Metrics.isOpt ? '#16a34a' : '#d97706'" stroke-width="2.6" />

          <line :x1="m14A.x" :y1="m14A.y" :x2="m14A.x" :y2="m14Y" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="3,3" />
          <circle :cx="m14A.x" :cy="m14Y" r="3" fill="#475569" /><text :x="m14A.x" :y="m14Y + 16" font-size="11" font-weight="700" fill="#475569" text-anchor="middle">C</text>
          <circle :cx="m14B.x" :cy="m14Y" r="3" fill="#475569" /><text :x="m14B.x + 11" :y="m14Y + 15" font-size="11" font-weight="700" fill="#475569">D</text>
          <text :x="m14A.x - 14" :y="(m14A.y + m14Y) / 2 + 4" font-size="10.5" fill="#64748b" text-anchor="end">AC=2</text>
          <text :x="m14B.x + 12" :y="(m14B.y + m14Y) / 2 + 4" font-size="10.5" fill="#64748b">BD=4</text>

          <text :x="(m14A.x + m14Px) / 2 - 8" :y="(m14A.y + m14Y) / 2 - 8" font-size="11.5" font-weight="700" :fill="m14Metrics.isOpt ? '#15803d' : '#b91c1c'" text-anchor="middle">AP = {{ m14Metrics.ap }}</text>
          <text :x="(m14Px + m14B.x) / 2 + 6" :y="(m14Y + m14B.y) / 2 - 8" font-size="11.5" font-weight="700" :fill="m14Metrics.isOpt ? '#15803d' : '#b45309'" text-anchor="middle">PB = {{ m14Metrics.pb }}</text>

          <circle :cx="m14A.x" :cy="m14A.y" r="5" fill="#17261f" /><text :x="m14A.x" :y="m14A.y - 11" font-size="13" font-weight="700" fill="#17261f" text-anchor="middle">A</text>
          <circle :cx="m14B.x" :cy="m14B.y" r="5" fill="#17261f" /><text :x="m14B.x" :y="m14B.y - 11" font-size="13" font-weight="700" fill="#17261f" text-anchor="middle">B</text>

          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m14StartDrag">
            <circle :cx="m14Px" :cy="m14Y" r="28" fill="transparent" />
            <circle :cx="m14Px" :cy="m14Y" r="14" :fill="m14Metrics.isOpt ? '#16a34a' : '#dc2626'" fill-opacity="0.18" />
            <circle :cx="m14Px" :cy="m14Y" r="6.8" :fill="m14Metrics.isOpt ? '#16a34a' : '#dc2626'" stroke="#ffffff" stroke-width="2" />
            <text :x="m14Px" :y="m14Y + 25" font-size="12" font-weight="700" :fill="m14Metrics.isOpt ? '#15803d' : '#dc2626'" text-anchor="middle">
              {{ m14Metrics.isOpt ? 'P（最短点！）' : '⇆ 拖我 P' }}
            </text>
          </g>
        </svg>
      </div>

      <div class="space-y-2.5 text-xs">
        <div
          class="p-3.5 rounded-xl border transition"
          :class="m14Metrics.isOpt ? 'bg-emerald-50 border-emerald-300' : 'bg-[#f9faf9] border-[#dfe6e1]'"
        >
          <div class="text-[11px] text-[#607268]">当前折线总长 AP + PB（= AP + PB′）</div>
          <div class="flex items-baseline gap-2 mt-1">
            <span class="text-3xl font-extrabold font-mono" :class="m14Metrics.isOpt ? 'text-emerald-700' : 'text-[#dc2626]'">
              {{ m14Metrics.total }}
            </span>
            <span
              class="ml-auto px-2 py-0.5 rounded-full text-[11px] font-bold"
              :class="m14Metrics.isOpt ? 'bg-emerald-600 text-white' : 'bg-amber-100 text-amber-800'"
            >
              {{ m14Metrics.isOpt ? '✅ 三点共线最小值！' : `比最短多 +${m14Metrics.diff}` }}
            </span>
          </div>
          <div class="grid grid-cols-3 gap-2 mt-3 pt-2.5 border-t border-[#e6ece8] text-center">
            <div class="p-1.5 rounded-lg bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">AP</div>
              <div class="font-mono font-bold text-[#17261f]">{{ m14Metrics.ap }}</div>
            </div>
            <div class="p-1.5 rounded-lg bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">PB = PB′</div>
              <div class="font-mono font-bold text-[#17261f]">{{ m14Metrics.pb }}</div>
            </div>
            <div class="p-1.5 rounded-lg bg-emerald-50 border border-emerald-200">
              <div class="text-[10px] text-emerald-700">当前 CP</div>
              <div class="font-mono font-bold text-emerald-800">{{ m14Metrics.cp }}</div>
            </div>
          </div>
        </div>
        <div class="p-3 rounded-xl bg-blue-50/60 border border-blue-200 leading-relaxed text-[#1e293b]">
          <b class="text-blue-900">💡 拖动顿悟：</b>
          作 B 关于河岸 l 的对称点 B′，始终有 <b>PB = PB′</b>。当 <b>A、P、B′ 三点共线</b>时拉直取最小值 <b>10.00</b>（横距 8、纵距和 2+4=6，勾股 6-8-10），此时 CP = 2.67（即 <span class="inline-flex flex-col items-center leading-none align-middle text-[10px] mx-0.5"><span class="border-b border-current px-0.5">8</span><span>3</span></span>）。
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== M15_rotate：等腰 Rt△ABC 旋转 90°（带原题题干 + 触发信号 + 折叠思路） ==================== -->
  <div v-else-if="modelCode === 'M15_rotate'" class="space-y-3 rounded-2xl bg-white border border-amber-200 p-3 sm:p-3.5">
    <!-- 对应上海新八上原题题干卡 -->
    <div class="rounded-xl bg-[#fafaf7] border border-[#dce4df] p-3 sm:p-3.5 space-y-2">
      <div class="flex flex-wrap items-center gap-1.5 text-[11px]">
        <span class="px-2 py-0.5 rounded-full bg-[#1f6f54] text-white font-bold">对应例题 · 90° 旋转构造</span>
        <span class="px-2 py-0.5 rounded-full bg-amber-50 border border-amber-200 text-amber-900 font-semibold">题型识别：等腰直角三角形 + 动点绕点旋转 90° → 触发一线三垂直（K 字全等）</span>
        <span class="sm:ml-auto text-[#5a6b62] font-medium">上海新八上 · 第 22 章（0 超纲）</span>
      </div>
      <div class="exam-paper text-xs sm:text-[13px] math-rich">
        如图，在 Rt△ABC 中，<span class="cond cond-teal">∠C = 90°，∠A = 45°，AC = 4<span class="cond-sup">1</span></span>，<span class="cond cond-blue">点 D 是 AC 的中点<span class="cond-sup">2</span></span>，点 E 是斜边 AB 上的动点（设 AE = a），<span class="cond cond-red">将线段 ED 绕点 E 逆时针旋转 90° 得到线段 EF<span class="cond-sup">3</span></span>，连接 DF、CF。<br />
        （1）当点 E 与点 A 重合时，求线段 CF 的长；<br />
        （2）沿斜边 AB 拖动动点 E，观察并说明：点 F 到直线 AC 的距离 FK 是否为定值？
      </div>
      <details class="text-xs">
        <summary class="cursor-pointer text-[#1f6f54] font-bold hover:underline select-none">展开【零超纲答案与关键思路】</summary>
        <div class="exam-sol space-y-1 text-xs math-rich">
          <div><span class="sol-tag">【答案】</span><b>（1）CF = 2<span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">5</span></span></b>（约 4.47）；<b>（2）恒为定值 FK = AD = 2</b>。</div>
          <div><span class="sol-tag">【思路】</span>（1）E 与 A 重合时，AF = AD = 2 且 AF ⊥ AC，在 Rt△FAC 中由勾股得 CF = <span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">2<sup>2</sup> + 4<sup>2</sup></span></span> = 2<span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">5</span></span>；（2）过 E 作水平/竖直垂线构造“一线三垂直（AAS）”全等，立刻得竖直高度差与水平距互换，进而得出 FK 恒等于 AD = 2（可点下方「第(1)问 E=A」或拖红点 E 亲眼验证）。</div>
        </div>
      </details>
    </div>

    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-[11px] px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800 font-bold">🖐 可直接拖动本题动点 E</span>
        <span class="text-xs font-bold text-[#17261f]">沿斜边 AB 拖动红点 E，或拖旋转角滑块观察点 F 轨迹</span>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-xl bg-[#fafaf7] border border-[#dfe6e1] p-2 overflow-hidden">
        <svg
          ref="m15Svg"
          viewBox="0 0 440 272"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m15MoveDragE"
          @pointerup="m15EndDragE"
          @pointercancel="m15EndDragE"
        >
          <line v-if="m15RotState.is90" x1="70" :y1="rC.y - 2 * rUnit" x2="405" :y2="rC.y - 2 * rUnit" stroke="#16a34a" stroke-width="1.4" stroke-dasharray="5,4" />
          <text v-if="m15RotState.is90" x="402" :y="rC.y - 2 * rUnit - 6" font-size="10.5" font-weight="700" fill="#15803d" text-anchor="end">F 恒在高度 FK = AD = 2 的水平线上！</text>

          <polygon :points="`${rA.x},${rA.y} ${rC.x},${rC.y} ${rB.x},${rB.y}`" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.8" />
          <polyline :points="rightAnglePath(rC.x, rC.y, rA.x, rA.y, rB.x, rB.y, 9)" fill="none" stroke="#1f6f54" stroke-width="1.4" />

          <polygon
            :points="`${rD.x},${rD.y} ${m15RotState.E.x.toFixed(1)},${m15RotState.E.y.toFixed(1)} ${m15RotState.F.x.toFixed(1)},${m15RotState.F.y.toFixed(1)}`"
            fill="#fef3c7" fill-opacity="0.65" stroke="#d97706" stroke-width="1.9"
          />
          <line :x1="m15RotState.F.x" :y1="m15RotState.F.y" :x2="rC.x" :y2="rC.y" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="4,3" />
          <line :x1="m15RotState.F.x" :y1="m15RotState.F.y" :x2="m15RotState.K.x" :y2="m15RotState.K.y" stroke="#16a34a" stroke-width="1.4" stroke-dasharray="3,3" />
          <polyline v-if="m15RotState.is90" :points="rightAnglePath(m15RotState.E.x, m15RotState.E.y, rD.x, rD.y, m15RotState.F.x, m15RotState.F.y, 8)" fill="none" stroke="#d97706" stroke-width="1.6" />

          <circle :cx="rA.x" :cy="rA.y" r="4" fill="#17261f" /><text x="96" y="242" font-size="12" font-weight="700" fill="#17261f">A</text>
          <circle :cx="rC.x" :cy="rC.y" r="4" fill="#17261f" /><text x="288" y="242" font-size="12" font-weight="700" fill="#17261f">C</text>
          <circle :cx="rB.x" :cy="rB.y" r="4" fill="#17261f" /><text x="288" y="68" font-size="12" font-weight="700" fill="#17261f">B</text>
          <circle :cx="rD.x" :cy="rD.y" r="4.5" fill="#1f6f54" /><text x="192" y="255" font-size="11.5" font-weight="700" fill="#1f6f54" text-anchor="middle">D（AD=DC=2）</text>
          <circle :cx="m15RotState.F.x" :cy="m15RotState.F.y" r="5" fill="#16a34a" stroke="#ffffff" stroke-width="1.6" />
          <text :x="m15RotState.F.x + 10" :y="m15RotState.F.y - 8" font-size="12" font-weight="800" fill="#15803d">F</text>
          <text :x="m15RotState.K.x" :y="rC.y + 15" font-size="10.5" font-weight="700" fill="#16a34a" text-anchor="middle">K</text>

          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m15StartDragE">
            <circle :cx="m15RotState.E.x" :cy="m15RotState.E.y" r="28" fill="transparent" />
            <circle :cx="m15RotState.E.x" :cy="m15RotState.E.y" r="13" fill="#dc2626" fill-opacity="0.2" />
            <circle :cx="m15RotState.E.x" :cy="m15RotState.E.y" r="6.5" fill="#dc2626" stroke="#ffffff" stroke-width="1.8" />
            <text :x="m15RotState.E.x - 16" :y="m15RotState.E.y - 8" font-size="11.5" font-weight="700" fill="#dc2626" text-anchor="end">拖我 E</text>
          </g>
        </svg>
      </div>

      <div class="space-y-2.5 text-xs">
        <div class="p-3.5 rounded-xl bg-[#f9faf9] border border-[#dfe6e1] space-y-2.5">
          <div class="flex items-center justify-between">
            <span class="font-bold text-[#17261f]">旋转角 ∠DEF</span>
            <span class="font-mono font-bold text-[#1f6f54]">{{ m15RotDeg }}°</span>
          </div>
          <input type="range" min="0" max="90" v-model.number="m15RotDeg" class="w-full h-3 py-1 accent-[#1f6f54] cursor-pointer touch-none" />
          <div class="flex gap-2">
            <button @click="m15PlayRot" class="flex-1 py-2 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">▶ 演示 0° → 90° 旋转</button>
            <button @click="m15ET = 0; m15RotDeg = 90" class="px-3 py-2 rounded-lg border border-[#dfe6e1] bg-white hover:bg-[#e8f3ee] cursor-pointer" title="查看第(1)问：E与A重合">第(1)问 E=A</button>
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-center">
            <div class="p-1.5 rounded-lg bg-white border border-[#e6ece8]"><div class="text-[10px] text-[#607268]">DF</div><div class="font-mono font-bold">{{ m15RotState.df }}</div></div>
            <div class="p-1.5 rounded-lg bg-white border border-[#e6ece8]"><div class="text-[10px] text-[#607268]">CF</div><div class="font-mono font-bold text-rose-700">{{ m15RotState.cf }}</div></div>
            <div class="p-1.5 rounded-lg bg-emerald-50 border border-emerald-200"><div class="text-[10px] text-emerald-700">高度 FK</div><div class="font-mono font-bold text-emerald-800">{{ m15RotState.fk }}</div></div>
          </div>
        </div>
        <div class="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-950 leading-relaxed">
          <b>🔥 拖动顿悟：</b>把红点 E 拖到 A 处看第 (1) 问（CF ≈ 4.47，即 2<span class="inline-flex items-baseline"><svg class="w-[10px] h-[15px] inline-block align-[-2px]" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="border-t-[1.3px] border-current px-0.5 leading-tight">5</span></span>）；再沿斜边来回拖动 E，当旋转 90° 时，点 F 离底边 AC 的高度 <b>FK 永远恒等于 AD = 2.00</b>！
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== M15_fold：矩形 ABCD 沿 BE 翻折（带原题题干 + 触发信号 + 折叠思路） ==================== -->
  <div v-else-if="modelCode === 'M15_fold'" class="space-y-3 rounded-2xl bg-white border border-amber-200 p-3 sm:p-3.5">
    <!-- 对应上海新八上原题题干卡 -->
    <div class="rounded-xl bg-[#fafaf7] border border-[#dce4df] p-3 sm:p-3.5 space-y-2">
      <div class="flex flex-wrap items-center gap-1.5 text-[11px]">
        <span class="px-2 py-0.5 rounded-full bg-[#1f6f54] text-white font-bold">对应例题 · 矩形翻折</span>
        <span class="px-2 py-0.5 rounded-full bg-amber-50 border border-amber-200 text-amber-900 font-semibold">题型识别：矩形翻折 + 中点 → 触发轴对称等边/直角 + HL 全等 + 勾股方程</span>
        <span class="sm:ml-auto text-[#5a6b62] font-medium">上海新八上 · 第 22 章（0 超纲）</span>
      </div>
      <div class="exam-paper text-xs sm:text-[13px] math-rich">
        如图，在矩形 ABCD 中，<span class="cond cond-teal">AB = 6，AD = 8<span class="cond-sup">1</span></span>，<span class="cond cond-blue">点 E 是边 AD 的中点<span class="cond-sup">2</span></span>，<span class="cond cond-red">将 △ABE 沿折痕 BE 翻折，使点 A 落在矩形内部的点 F 处<span class="cond-sup">3</span></span>，延长 BF 交边 CD 于点 G。<br />
        （1）求证：DG = FG，并求线段 DG 的长；<br />
        （2）连接 AF，求线段 AF 的长。
      </div>
      <details class="text-xs">
        <summary class="cursor-pointer text-[#1f6f54] font-bold hover:underline select-none">展开【零超纲答案与关键思路】</summary>
        <div class="exam-sol space-y-1 text-xs math-rich">
          <div><span class="sol-tag">【答案】</span><b>（1）DG = <span class="m-frac"><span class="m-num">8</span><span class="m-den">3</span></span>；（2）AF = <span class="m-frac"><span class="m-num">24<span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">13</span></span></span><span class="m-den">13</span></span></b>。</div>
          <div><span class="sol-tag">【思路】</span>（1）由翻折得 EF = EA = ED = 4、∠EFG = ∠D = 90°、BF = AB = 6；连 EG，在 Rt△EFG 与 Rt△EDG 中由 HL（斜边、直角边）证全等 ⇒ DG = FG。设 DG = x，则 CG = 6 − x、BG = 6 + x，在 Rt△BCG 中列勾股方程 (6 − x)<sup>2</sup> + 8<sup>2</sup> = (6 + x)<sup>2</sup> ⇒ 24x = 64 ⇒ x = <span class="m-frac"><span class="m-num">8</span><span class="m-den">3</span></span>；（2）折痕 BE 垂直平分 AF，在 Rt△ABE 中 BE = 2<span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">13</span></span>，等面积法得半长 = <span class="m-frac"><span class="m-num">6 × 4</span><span class="m-den">2<span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">13</span></span></span></span>，翻倍有理化即得 AF = <span class="m-frac"><span class="m-num">24<span class="m-sqrt"><svg class="m-sqrt-svg" viewBox="0 0 11 24" preserveAspectRatio="none"><path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="m-sqrt-body">13</span></span></span><span class="m-den">13</span></span>。</div>
        </div>
      </details>
    </div>

    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-[11px] px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800 font-bold">🖐 可直接演示本题翻折</span>
        <span class="text-xs font-bold text-[#17261f]">拖动翻折滑块 0° → 180°，观察重合边与垂直平分线</span>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-xl bg-[#fafaf7] border border-[#dfe6e1] p-2 overflow-hidden">
        <svg viewBox="0 0 440 245" class="w-full h-auto block select-none">
          <rect x="112" y="42" width="208" height="156" fill="#ffffff" stroke="#17261f" stroke-width="1.8" />
          <polygon :points="`${fA.x},${fA.y} ${fB.x},${fB.y} ${fE.x},${fE.y}`" fill="#e2e8f0" fill-opacity="0.35" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4,3" />
          <line :x1="fB.x" :y1="fB.y" :x2="fE.x" :y2="fE.y" stroke="#dc2626" stroke-width="2.2" stroke-dasharray="6,3" />
          <polygon
            :points="`${m15FoldState.Ap.x.toFixed(1)},${m15FoldState.Ap.y.toFixed(1)} ${fB.x},${fB.y} ${fE.x},${fE.y}`"
            fill="#fde68a" fill-opacity="0.65" stroke="#d97706" stroke-width="2"
          />
          <!-- 贴合后延长 BF 交 CD 于 G -->
          <g v-if="m15FoldState.isFlat">
            <line :x1="fB.x" :y1="fB.y" :x2="fG.x" :y2="fG.y" stroke="#dc2626" stroke-width="1.8" />
            <line :x1="fE.x" :y1="fE.y" :x2="fG.x" :y2="fG.y" stroke="#2563eb" stroke-width="1.5" stroke-dasharray="4,3" />
            <circle :cx="fG.x" :cy="fG.y" r="4.2" fill="#dc2626" />
            <text :x="fG.x + 12" :y="fG.y + 4" font-size="12" font-weight="700" fill="#dc2626">G</text>
          </g>
          <line :x1="fA.x" :y1="fA.y" :x2="m15FoldState.Ap.x" :y2="m15FoldState.Ap.y" stroke="#1f6f54" stroke-width="1.5" stroke-dasharray="3,3" />
          <polyline v-if="m15FoldPct > 15" :points="rightAnglePath(fM.x, fM.y, fE.x, fE.y, fF.x, fF.y, 7)" fill="none" stroke="#1f6f54" stroke-width="1.3" />
          <polyline v-if="m15FoldState.isFlat" :points="rightAnglePath(fF.x, fF.y, fB.x, fB.y, fE.x, fE.y, 8)" fill="none" stroke="#d97706" stroke-width="1.6" />

          <circle :cx="fA.x" :cy="fA.y" r="3.5" fill="#64748b" /><text x="100" y="40" font-size="12" font-weight="700" fill="#64748b">A</text>
          <circle :cx="fD.x" :cy="fD.y" r="3.5" fill="#17261f" /><text x="332" y="40" font-size="12" font-weight="700" fill="#17261f">D</text>
          <circle :cx="fC.x" :cy="fC.y" r="3.5" fill="#17261f" /><text x="332" y="204" font-size="12" font-weight="700" fill="#17261f">C</text>
          <circle :cx="fB.x" :cy="fB.y" r="4" fill="#17261f" /><text x="100" y="204" font-size="12" font-weight="700" fill="#17261f">B</text>
          <circle :cx="fE.x" :cy="fE.y" r="4" fill="#2563eb" /><text x="216" y="32" font-size="12" font-weight="700" fill="#2563eb" text-anchor="middle">E（AD 中点）</text>
          <text x="96" y="122" font-size="11" font-weight="700" fill="#17261f">6</text>
          <text x="164" y="34" font-size="10.5" font-weight="700" fill="#2563eb">4</text>
          <text x="268" y="34" font-size="10.5" font-weight="700" fill="#2563eb">4</text>

          <circle :cx="m15FoldState.Ap.x" :cy="m15FoldState.Ap.y" r="5.5" fill="#d97706" stroke="#ffffff" stroke-width="1.8" />
          <text :x="m15FoldState.Ap.x + 8" :y="m15FoldState.Ap.y + 15" font-size="12" font-weight="800" fill="#b45309">
            {{ m15FoldState.isFlat ? 'F' : 'A′' }}
          </text>
          <text x="216" y="229" font-size="11" fill="#475569" text-anchor="middle">翻折进度：{{ m15FoldState.angleDeg }}° ｜ 折痕 BE 垂直平分 AF</text>
        </svg>
      </div>

      <div class="space-y-2.5 text-xs">
        <div class="p-3.5 rounded-xl bg-[#f9faf9] border border-[#dfe6e1] space-y-2.5">
          <div class="flex items-center justify-between">
            <span class="font-bold text-[#17261f]">翻折进度滑块</span>
            <span class="font-mono font-bold text-[#1f6f54]">{{ m15FoldState.angleDeg }}° / 180°</span>
          </div>
          <input type="range" min="0" max="100" v-model.number="m15FoldPct" class="w-full h-3 py-1 accent-[#1f6f54] cursor-pointer touch-none" />
          <div class="flex gap-2">
            <button @click="m15PlayFold" class="flex-1 py-2 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">▶ 自动翻折演示</button>
            <button @click="m15FoldPct = 0" class="px-3 py-2 rounded-lg border border-[#dfe6e1] bg-white cursor-pointer">展开</button>
            <button @click="m15FoldPct = 100" class="px-3 py-2 rounded-lg border border-[#dfe6e1] bg-white cursor-pointer">贴合</button>
          </div>
        </div>
        <div class="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-950 leading-relaxed">
          <b>💡 折叠不变量：</b>重合边 <b>BF = BA = 6</b>、<b>EF = EA = ED = 4</b>，直角 <b>∠BFE = ∠A = 90°</b>，立刻由 HL 推出 <b>DG = FG</b>！
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== M16_perp / M16_circle：轨迹拖点留痕（内嵌至 M16 跟练 1 & 跟练 2） ==================== -->
  <div v-else-if="modelCode === 'M16_perp' || modelCode === 'M16_circle'" class="space-y-3 rounded-2xl bg-white border border-purple-200 p-3 sm:p-3.5">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-[11px] px-2.5 py-0.5 rounded-full bg-purple-100 text-purple-800 font-bold">🖐 可直接拖动红点 P 留痕验证轨迹</span>
        <span class="text-xs font-bold text-[#17261f]">
          {{ modelCode === 'M16_circle' ? '拖点 P 保持 PO = 6.00，看看所有圆心连成什么图形' : '拖点 P 保持 PB = PC，看看等距点都落在哪条直线上' }}
        </span>
      </div>
      <div class="flex gap-1.5 text-xs">
        <button @click="m16PlayAuto" class="px-2.5 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">✨ 自动描出完整轨迹</button>
        <button @click="m16Trail = []" class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-white cursor-pointer">清空留痕</button>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-xl bg-[#fafaf7] border border-[#dfe6e1] p-2 overflow-hidden">
        <svg
          ref="m16Svg"
          viewBox="0 0 520 296"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m16MoveDrag"
          @pointerup="m16EndDrag"
          @pointercancel="m16EndDrag"
        >
          <g v-if="modelCode === 'M16_circle'">
            <circle :cx="m16CircleO.x" :cy="m16CircleO.y" :r="m16CircleR" fill="none" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="5,5" />
            <!-- 以当前 P 为圆心、r=6 的动态圆（经过定点 O！） -->
            <circle :cx="m16Pos.x" :cy="m16Pos.y" :r="m16CircleR" fill="none" stroke="#93c5fd" stroke-width="1.6" stroke-dasharray="4,3" />
            <line :x1="m16CircleO.x" :y1="m16CircleO.y" :x2="m16Pos.x" :y2="m16Pos.y" :stroke="m16Status.on ? '#16a34a' : '#2563eb'" stroke-width="2" />
            <circle :cx="m16CircleO.x" :cy="m16CircleO.y" r="4.5" fill="#17261f" />
            <text :x="m16CircleO.x - 14" :y="m16CircleO.y + 16" font-size="12" font-weight="700" fill="#17261f">定点 O</text>
          </g>

          <g v-else>
            <!-- 30° 射线 BA 辅助背景 + BC 中垂线 -->
            <line x1="260" y1="24" x2="260" y2="274" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="5,5" />
            <line :x1="m16PerpB.x" :y1="m16PerpB.y" :x2="m16PerpC.x" :y2="m16PerpC.y" stroke="#17261f" stroke-width="2.1" />
            <line :x1="m16PerpB.x" :y1="m16PerpB.y" x2="368" y2="61" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4,3" />
            <text x="374" y="58" font-size="11.5" font-weight="700" fill="#64748b">射线 BA（∠B=30°）</text>
            <line :x1="m16Pos.x" :y1="m16Pos.y" :x2="m16PerpB.x" :y2="m16PerpB.y" :stroke="m16Status.on ? '#16a34a' : '#2563eb'" stroke-width="2" />
            <line :x1="m16Pos.x" :y1="m16Pos.y" :x2="m16PerpC.x" :y2="m16PerpC.y" :stroke="m16Status.on ? '#16a34a' : '#d97706'" stroke-width="2" />
            <circle :cx="m16PerpB.x" :cy="m16PerpB.y" r="4.5" fill="#17261f" /><text :x="m16PerpB.x" :y="m16PerpB.y + 18" font-size="12" font-weight="700" fill="#17261f" text-anchor="middle">B</text>
            <circle :cx="m16PerpC.x" :cy="m16PerpC.y" r="4.5" fill="#17261f" /><text :x="m16PerpC.x" :y="m16PerpC.y + 18" font-size="12" font-weight="700" fill="#17261f" text-anchor="middle">C</text>
            <text x="260" y="206" font-size="11" fill="#475569" text-anchor="middle">BC = 4</text>
          </g>

          <circle v-for="(pt, idx) in m16Trail" :key="idx" :cx="pt.x" :cy="pt.y" r="3.4" fill="#16a34a" fill-opacity="0.85" />

          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m16StartDrag">
            <circle :cx="m16Pos.x" :cy="m16Pos.y" r="28" fill="transparent" />
            <circle :cx="m16Pos.x" :cy="m16Pos.y" r="14" :fill="m16Status.on ? '#16a34a' : '#dc2626'" fill-opacity="0.2" />
            <circle :cx="m16Pos.x" :cy="m16Pos.y" r="6.8" :fill="m16Status.on ? '#16a34a' : '#dc2626'" stroke="#ffffff" stroke-width="2" />
            <text :x="m16Pos.x + 12" :y="m16Pos.y - 10" font-size="12" font-weight="700" :fill="m16Status.on ? '#15803d' : '#dc2626'">拖我 P</text>
          </g>
        </svg>
      </div>

      <div class="space-y-2.5 text-xs">
        <div class="p-3.5 rounded-xl border space-y-2.5" :class="m16Status.on ? 'bg-emerald-50 border-emerald-300' : 'bg-[#f9faf9] border-[#dfe6e1]'">
          <div class="flex items-center justify-between">
            <span class="font-bold text-[#17261f]">实时距离校验</span>
            <span class="px-2 py-0.5 rounded-full text-[11px] font-bold" :class="m16Status.on ? 'bg-emerald-600 text-white' : 'bg-amber-100 text-amber-800'">
              {{ m16Status.on ? '✅ 满足条件（已留痕）' : '偏离轨迹（继续靠近）' }}
            </span>
          </div>
          <div class="grid grid-cols-2 gap-2 text-center">
            <div class="p-2 rounded-lg bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">{{ m16Status.d1Label }}</div>
              <div class="font-mono text-base font-extrabold text-blue-700">{{ m16Status.d1 }}</div>
            </div>
            <div class="p-2 rounded-lg bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">{{ m16Status.d2Label }}</div>
              <div class="font-mono text-base font-extrabold text-amber-700">{{ m16Status.d2 }}</div>
            </div>
          </div>
        </div>
        <div class="p-3 rounded-xl bg-purple-50/60 border border-purple-200 leading-relaxed text-[#1e293b]">
          <b class="text-purple-900">💡 轨迹结论：</b>{{ m16Status.rule }}。（已记录 <b>{{ m16Trail.length }}</b> 个轨迹点）
        </div>
      </div>
    </div>
  </div>
</template>
