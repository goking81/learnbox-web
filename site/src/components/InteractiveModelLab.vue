<script setup>
/**
 * LearnBox · 可拖动动点 SVG 几何与函数微实验室（纯离线零依赖，鼠标 + 触屏通用）
 *
 * 支持 4 大核心压轴模型：
 * - M14: 将军饮马（拖动河岸动点 P 实时看 AP + PB，三点共线自动磁吸变绿锁死最小值 10.00 cm）
 * - M07: 反比例函数面积法（沿双曲线拖动 P 点 + 调节 k 值滑块，直观验证矩形面积恒等于 |k|）
 * - M16: 三条基本轨迹（圆 / 垂直平分线 / 角平分线，自由拖点 P 实时比对距离并留痕描点）
 * - M15: 折叠与旋转（矩形沿折痕翻折 0°→180° + 等腰直角旋转 90° 拖动 E 看 F 沿水平线移动）
 */
import { ref, computed, watch, onBeforeUnmount } from 'vue'

const props = defineProps({
  modelCode: {
    type: String,
    required: true, // 'M14' | 'M07' | 'M16' | 'M15'
  },
  compact: {
    type: Boolean,
    default: false,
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

function rightAnglePath(vx, vy, ax, ay, bx, by, sz = 9) {
  const da = Math.hypot(ax - vx, ay - vy) || 1
  const db = Math.hypot(bx - vx, by - vy) || 1
  const ux = ((ax - vx) / da) * sz
  const uy = ((ay - vy) / da) * sz
  const wx = ((bx - vx) / db) * sz
  const wy = ((by - vy) / db) * sz
  return `${(vx + ux).toFixed(1)},${(vy + uy).toFixed(1)} ${(vx + ux + wx).toFixed(1)},${(vy + uy + wy).toFixed(1)} ${(vx + wx).toFixed(1)},${(vy + wy).toFixed(1)}`
}

// =========================================================================
// 1. M14：将军饮马（A(0,2), B(8,4), B'(8,-4) -> 直线 AB' 精确最小值 = 10.00 cm）
// =========================================================================
const m14Svg = ref(null)
const m14Scale = 28 // 28px = 1 cm
const m14Y = 162
const m14A = { x: 148, y: m14Y - 2 * m14Scale } // hA = 2.0 cm
const m14B = { x: 148 + 8 * m14Scale, y: m14Y - 4 * m14Scale } // hB = 4.0 cm, dx = 8.0 cm
const m14Bp = { x: m14B.x, y: m14Y + 4 * m14Scale } // B' 对称点
const m14OptX = m14A.x + (m14B.x - m14A.x) * (2 / 6) // 222.67 (exact 1:2 division)
const m14Px = ref(326)
const m14ShowMirror = ref(true)
const m14Dragging = ref(false)

const m14Metrics = computed(() => {
  const px = m14Px.value
  const ap = Math.hypot(px - m14A.x, m14Y - m14A.y) / m14Scale
  const pb = Math.hypot(px - m14B.x, m14Y - m14B.y) / m14Scale
  const total = ap + pb
  const minVal = 10.0
  const isOpt = Math.abs(px - m14OptX) < 1.5
  return {
    ap: ap.toFixed(2),
    pb: pb.toFixed(2),
    total: total.toFixed(2),
    diff: Math.max(0, total - minVal).toFixed(2),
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
// 2. M07：反比例函数面积法（沿 y = k/x 拖动 P 点 + 调节 k 值滑块）
// =========================================================================
const m07Svg = ref(null)
const m07Ox = 260
const m07Oy = 160
const m07Sc = 22 // 22px = 1 单位
const m07K = ref(12)
const m07Px = ref(3.0)
const m07ShowSym = ref(false)
const m07Dragging = ref(false)

const m07Py = computed(() => m07K.value / m07Px.value)
const m07ToSvg = (x, y) => ({ x: m07Ox + x * m07Sc, y: m07Oy - y * m07Sc })

function m07CurvePath(sign) {
  const k = m07K.value
  const pts = []
  const xMin = Math.max(0.65, Math.abs(k) / 6.6)
  const xMax = 10.4
  const steps = 60
  for (let i = 0; i <= steps; i++) {
    const x = sign * (xMin + ((xMax - xMin) * i) / steps)
    const y = k / x
    if (Math.abs(y) > 6.8) continue
    const p = m07ToSvg(x, y)
    pts.push(`${p.x.toFixed(1)},${p.y.toFixed(1)}`)
  }
  return pts.join(' ')
}

const m07BranchPos = computed(() => m07CurvePath(1))
const m07BranchNeg = computed(() => m07CurvePath(-1))

const m07Geom = computed(() => {
  const x = m07Px.value
  const y = m07Py.value
  const P = m07ToSvg(x, y)
  const Q = m07ToSvg(x, 0)
  const M = m07ToSvg(0, y)
  const P2 = m07ToSvg(-x, -y)
  const rx = Math.min(m07Ox, P.x)
  const ry = Math.min(m07Oy, P.y)
  const rw = Math.abs(P.x - m07Ox)
  const rh = Math.abs(P.y - m07Oy)
  return {
    P,
    Q,
    M,
    P2,
    rx,
    ry,
    rw,
    rh,
    absX: Math.abs(x).toFixed(2),
    absY: Math.abs(y).toFixed(2),
    xStr: x.toFixed(2),
    yStr: y.toFixed(2),
    rectArea: Math.abs(m07K.value).toFixed(0),
    triArea: (Math.abs(m07K.value) / 2).toFixed(1).replace(/\.0$/, ''),
  }
})

function m07SetK(val) {
  const n = parseInt(val, 10)
  if (!n) return
  m07K.value = n
  // 确保当前 P 点仍落在可视坐标区域内
  const minX = Math.max(1.1, Math.abs(n) / 5.4)
  if (Math.abs(m07Px.value) < minX) {
    m07Px.value = (m07Px.value >= 0 ? 1 : -1) * Math.min(5.5, Math.max(minX, Math.sqrt(Math.abs(n))))
  }
}

function m07StartDrag(ev) {
  m07Dragging.value = true
  ev.currentTarget.setPointerCapture?.(ev.pointerId)
  m07MoveDrag(ev)
}
function m07MoveDrag(ev) {
  if (!m07Dragging.value) return
  const pt = getSvgCoords(ev, m07Svg.value)
  let rawX = (pt.x - m07Ox) / m07Sc
  const minX = Math.max(0.85, Math.abs(m07K.value) / 5.8)
  const maxX = 9.2
  if (Math.abs(rawX) < minX) {
    rawX = (rawX >= 0 ? 1 : -1) * minX
  }
  m07Px.value = Math.max(-maxX, Math.min(maxX, rawX))
}
function m07EndDrag() {
  m07Dragging.value = false
}

// =========================================================================
// 3. M16：三条基本轨迹（圆 / 垂直平分线 / 角平分线）拖点留痕
// =========================================================================
const m16Svg = ref(null)
const m16Mode = ref('circle') // 'circle' | 'perp' | 'bisector'
const m16Pos = ref({ x: 348, y: 155 })
const m16Trail = ref([])
const m16Dragging = ref(false)
let m16Timer = null

const m16CircleO = { x: 260, y: 155 }
const m16CircleR = 88 // 4.00 cm (22px/cm)
const m16PerpA = { x: 145, y: 155 }
const m16PerpB = { x: 375, y: 155 }
const m16BisO = { x: 76, y: 155 }
const m16BisHalf = (30 * Math.PI) / 180 // 半角 30°

function m16ResetMode(mode) {
  m16StopAuto()
  m16Mode.value = mode
  m16Trail.value = []
  if (mode === 'circle') m16Pos.value = { x: 260 + m16CircleR, y: 155 }
  else if (mode === 'perp') m16Pos.value = { x: 260, y: 92 }
  else m16Pos.value = { x: 248, y: 155 }
  m16RecordIfOnLocus()
}

const m16Status = computed(() => {
  const p = m16Pos.value
  const pxPerCm = 22
  if (m16Mode.value === 'circle') {
    const d = Math.hypot(p.x - m16CircleO.x, p.y - m16CircleO.y)
    const on = Math.abs(d - m16CircleR) < 1.8
    return {
      on,
      d1Label: 'PO',
      d1: (d / pxPerCm).toFixed(2),
      d2Label: '定长 r',
      d2: (m16CircleR / pxPerCm).toFixed(2),
      rule: '到定点 O 距离等于定长 r=4.00 的点的轨迹，是以 O 为圆心、r 为半径的圆',
    }
  }
  if (m16Mode.value === 'perp') {
    const da = Math.hypot(p.x - m16PerpA.x, p.y - m16PerpA.y)
    const db = Math.hypot(p.x - m16PerpB.x, p.y - m16PerpB.y)
    const on = Math.abs(p.x - 260) < 1.8
    return {
      on,
      d1Label: 'PA',
      d1: (da / pxPerCm).toFixed(2),
      d2Label: 'PB',
      d2: (db / pxPerCm).toFixed(2),
      rule: '到两定点 A、B 距离相等的点的轨迹，是线段 AB 的垂直平分线',
    }
  }
  // bisector: rays at -30° and +30° from O(76, 155)
  const vx = p.x - m16BisO.x
  const vy = p.y - m16BisO.y
  const c = Math.cos(m16BisHalf)
  const s = Math.sin(m16BisHalf)
  // 上射线单位向量 (c, -s), 下射线单位向量 (c, s)
  const t1 = Math.max(0, vx * c + vy * -s)
  const t2 = Math.max(0, vx * c + vy * s)
  const D = { x: m16BisO.x + t1 * c, y: m16BisO.y - t1 * s }
  const E = { x: m16BisO.x + t2 * c, y: m16BisO.y + t2 * s }
  const d1 = Math.hypot(p.x - D.x, p.y - D.y)
  const d2 = Math.hypot(p.x - E.x, p.y - E.y)
  const on = Math.abs(p.y - m16BisO.y) < 1.8 && p.x > m16BisO.x + 12
  return {
    on,
    D,
    E,
    d1Label: 'PD (⊥OA)',
    d1: (d1 / pxPerCm).toFixed(2),
    d2Label: 'PE (⊥OB)',
    d2: (d2 / pxPerCm).toFixed(2),
    rule: '到角两边 OA、OB 距离相等的点的轨迹，是 ∠AOB 的平分线',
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
  let y = Math.max(26, Math.min(284, pt.y))
  if (m16Mode.value === 'circle') {
    const dx = x - m16CircleO.x
    const dy = y - m16CircleO.y
    const dist = Math.hypot(dx, dy) || 1
    if (Math.abs(dist - m16CircleR) < 16) {
      x = m16CircleO.x + (dx / dist) * m16CircleR
      y = m16CircleO.y + (dy / dist) * m16CircleR
    }
  } else if (m16Mode.value === 'perp') {
    if (Math.abs(x - 260) < 16) x = 260
  } else {
    x = Math.max(m16BisO.x + 28, Math.min(450, x))
    const maxOffset = (x - m16BisO.x) * Math.tan(m16BisHalf) - 8
    y = Math.max(m16BisO.y - maxOffset, Math.min(m16BisO.y + maxOffset, y))
    if (Math.abs(y - m16BisO.y) < 16) y = m16BisO.y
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
    if (m16Mode.value === 'circle') {
      const ang = t * Math.PI * 2
      m16Pos.value = { x: m16CircleO.x + m16CircleR * Math.cos(ang), y: m16CircleO.y + m16CircleR * Math.sin(ang) }
    } else if (m16Mode.value === 'perp') {
      m16Pos.value = { x: 260, y: 36 + t * 238 }
    } else {
      m16Pos.value = { x: 112 + t * 320, y: m16BisO.y }
    }
    m16RecordIfOnLocus()
    step += 1
    if (step > total) m16StopAuto()
  }, 35)
}

// =========================================================================
// 4. M15：折叠 / 旋转双模式实时交互实验
// =========================================================================
const m15Mode = ref('fold') // 'fold' | 'rotate'
const m15FoldPct = ref(100) // 0..100 (0°..180°)
const m15RotDeg = ref(90) // 0..90
const m15ET = ref(0.35) // E 在斜边 AB 上的比例 0..1
const m15Svg = ref(null)
const m15DraggingE = ref(false)
let m15Anim = null

// 折叠几何：矩形 ABCD (AB=6, AD=8 -> 26px/unit): A=(116,44), D=(324,44), C=(324,200), B=(116,200), E=(220,44)
const fA = { x: 116, y: 44 }
const fD = { x: 324, y: 44 }
const fC = { x: 324, y: 200 }
const fB = { x: 116, y: 200 }
const fE = { x: 220, y: 44 }
// A 在折痕 BE 上的垂足 M 与完全翻折后的 F：
// B(0,0), A(0,6), E(4,6) -> M=(36/13, 54/13), F=(72/13, 30/13)
const fM = { x: 116 + (36 / 13) * 26, y: 200 - (54 / 13) * 26 }
const fF = { x: 116 + (72 / 13) * 26, y: 200 - (30 / 13) * 26 }

const m15FoldState = computed(() => {
  // 真实 3D 翻折投影：A'(t) = M + cos(π*t) * (A - M)
  const t = m15FoldPct.value / 100
  const cosA = Math.cos(Math.PI * t)
  const Ap = {
    x: fM.x + cosA * (fA.x - fM.x),
    y: fM.y + cosA * (fA.y - fM.y),
  }
  return {
    Ap,
    angleDeg: Math.round(t * 180),
    isFlat: m15FoldPct.value === 100,
  }
})

// 旋转几何：Rt△ABC (∠C=90°, AC=BC=4 -> 42px/unit): A=(110,236), C=(278,236), B=(278,68), D=(194,236)
const rA = { x: 110, y: 236 }
const rC = { x: 278, y: 236 }
const rB = { x: 278, y: 68 }
const rD = { x: 194, y: 236 }
const rUnit = 42

const m15RotState = computed(() => {
  const t = m15ET.value
  const E = { x: rA.x + t * (rB.x - rA.x), y: rA.y + t * (rB.y - rA.y) }
  // 数学坐标系中（y 向上）：ED = (D.x - E.x, -(D.y - E.y))；逆时针转 θ 度
  const th = (m15RotDeg.value * Math.PI) / 180
  const dx = rD.x - E.x
  const dyMath = -(rD.y - E.y)
  const fx = dx * Math.cos(th) - dyMath * Math.sin(th)
  const fyMath = dx * Math.sin(th) + dyMath * Math.cos(th)
  const F = { x: E.x + fx, y: E.y - fyMath }
  const deLen = Math.hypot(dx, dyMath) / rUnit
  const dfLen = Math.hypot(F.x - rD.x, F.y - rD.y) / rUnit
  const fkHeight = (rC.y - F.y) / rUnit
  return {
    E,
    F,
    K: { x: F.x, y: rC.y },
    de: deLen.toFixed(2),
    df: dfLen.toFixed(2),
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
  m15ET.value = Math.max(0.05, Math.min(0.92, proj))
}
function m15EndDragE() {
  m15DraggingE.value = false
}

function m15TogglePlay() {
  if (m15Anim) {
    clearInterval(m15Anim)
    m15Anim = null
    return
  }
  if (m15Mode.value === 'fold') {
    if (m15FoldPct.value >= 100) m15FoldPct.value = 0
    m15Anim = setInterval(() => {
      m15FoldPct.value = Math.min(100, m15FoldPct.value + 3)
      if (m15FoldPct.value >= 100) {
        clearInterval(m15Anim)
        m15Anim = null
      }
    }, 28)
  } else {
    if (m15RotDeg.value >= 90) m15RotDeg.value = 0
    m15Anim = setInterval(() => {
      m15RotDeg.value = Math.min(90, m15RotDeg.value + 3)
      if (m15RotDeg.value >= 90) {
        clearInterval(m15Anim)
        m15Anim = null
      }
    }, 30)
  }
}

watch(
  () => props.modelCode,
  () => {
    m16StopAuto()
    if (m15Anim) {
      clearInterval(m15Anim)
      m15Anim = null
    }
    if (props.modelCode === 'M16' && !m16Trail.value.length) {
      m16RecordIfOnLocus()
    }
  },
  { immediate: true },
)

onBeforeUnmount(() => {
  m16StopAuto()
  if (m15Anim) clearInterval(m15Anim)
})
</script>

<template>
  <!-- ==================== M14：将军饮马可拖动实验 ==================== -->
  <div v-if="modelCode === 'M14'" class="space-y-3.5">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-xs px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800 font-bold">🖐 动手拖动实验</span>
        <b class="text-sm text-[#17261f]">将军饮马：按住河岸红点 P 左右拖动，找最短路径</b>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <button
          @click="m14ShowMirror = !m14ShowMirror"
          class="px-2.5 py-1 rounded-lg border cursor-pointer transition"
          :class="m14ShowMirror ? 'bg-[#e8f3ee] border-[#1f6f54] text-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1] text-[#607268]'"
        >
          {{ m14ShowMirror ? '👁 已显示对称点 B′' : '👁 显示对称点 B′' }}
        </button>
        <button
          @click="m14Px = m14OptX"
          class="px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer"
        >
          🎯 吸附最短点
        </button>
        <button
          @click="m14Px = 326"
          class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:bg-[#f4f6f4] cursor-pointer"
        >
          ↺ 重置
        </button>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-2xl bg-[#fafaf7] border border-[#dfe6e1] p-2.5 overflow-hidden">
        <svg
          ref="m14Svg"
          viewBox="0 0 520 302"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m14MoveDrag"
          @pointerup="m14EndDrag"
          @pointercancel="m14EndDrag"
        >
          <!-- 河岸背景带 -->
          <rect x="20" y="156" width="480" height="12" rx="6" fill="#dbeafe" fill-opacity="0.7" />
          <line x1="20" y1="162" x2="500" y2="162" stroke="#2563eb" stroke-width="2" />
          <text x="486" y="151" font-size="11.5" font-weight="700" fill="#2563eb" text-anchor="end">河岸直线 l</text>

          <!-- 对称辅助线与 B' -->
          <g v-if="m14ShowMirror">
            <line :x1="m14B.x" :y1="m14B.y" :x2="m14Bp.x" :y2="m14Bp.y" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4,4" />
            <polyline :points="rightAnglePath(m14B.x, m14Y, m14B.x - 20, m14Y, m14B.x, m14B.y, 8)" fill="none" stroke="#64748b" stroke-width="1.3" />
            <!-- 最短基准直线 AB' -->
            <line
              :x1="m14A.x" :y1="m14A.y" :x2="m14Bp.x" :y2="m14Bp.y"
              :stroke="m14Metrics.isOpt ? '#16a34a' : '#cbd5e1'"
              :stroke-width="m14Metrics.isOpt ? 2.6 : 1.6"
              stroke-dasharray="6,4"
            />
            <!-- 对称线段 PB' (= PB) -->
            <line :x1="m14Px" :y1="m14Y" :x2="m14Bp.x" :y2="m14Bp.y" stroke="#16a34a" stroke-width="2" stroke-dasharray="5,3" />
            <circle :cx="m14Bp.x" :cy="m14Bp.y" r="4.5" fill="#16a34a" />
            <text :x="m14Bp.x + 14" :y="m14Bp.y + 4" font-size="13" font-weight="700" fill="#16a34a">B′（对称点）</text>
            <text :x="(m14Px + m14Bp.x) / 2 - 10" :y="(m14Y + m14Bp.y) / 2 + 16" font-size="11" font-weight="700" fill="#16a34a">PB′ = {{ m14Metrics.pb }}</text>
            <!-- 标注最佳交点提示 -->
            <circle :cx="m14OptX" :cy="m14Y" r="3.5" fill="none" stroke="#16a34a" stroke-width="1.5" stroke-dasharray="2,2" />
          </g>

          <!-- 实际路径 AP + PB -->
          <line
            :x1="m14A.x" :y1="m14A.y" :x2="m14Px" :y2="m14Y"
            :stroke="m14Metrics.isOpt ? '#16a34a' : '#dc2626'" stroke-width="2.6"
          />
          <line
            :x1="m14Px" :y1="m14Y" :x2="m14B.x" :y2="m14B.y"
            :stroke="m14Metrics.isOpt ? '#16a34a' : '#d97706'" stroke-width="2.6"
          />

          <!-- 高度标尺 -->
          <line :x1="m14A.x" :y1="m14A.y" :x2="m14A.x" :y2="m14Y" stroke="#cbd5e1" stroke-width="1.1" stroke-dasharray="3,3" />
          <text :x="m14A.x - 16" :y="(m14A.y + m14Y) / 2 + 4" font-size="10.5" fill="#64748b" text-anchor="end">高 2</text>
          <text :x="m14B.x + 12" :y="(m14B.y + m14Y) / 2 + 4" font-size="10.5" fill="#64748b">高 4</text>

          <!-- 线段长度实时标签 -->
          <text :x="(m14A.x + m14Px) / 2 - 8" :y="(m14A.y + m14Y) / 2 - 8" font-size="11.5" font-weight="700" :fill="m14Metrics.isOpt ? '#15803d' : '#b91c1c'" text-anchor="middle">AP = {{ m14Metrics.ap }}</text>
          <text :x="(m14Px + m14B.x) / 2 + 6" :y="(m14Y + m14B.y) / 2 - 8" font-size="11.5" font-weight="700" :fill="m14Metrics.isOpt ? '#15803d' : '#b45309'" text-anchor="middle">PB = {{ m14Metrics.pb }}</text>

          <!-- 顶点 A, B -->
          <circle :cx="m14A.x" :cy="m14A.y" r="5" fill="#17261f" />
          <text :x="m14A.x" :y="m14A.y - 11" font-size="13" font-weight="700" fill="#17261f" text-anchor="middle">A</text>
          <circle :cx="m14B.x" :cy="m14B.y" r="5" fill="#17261f" />
          <text :x="m14B.x" :y="m14B.y - 11" font-size="13" font-weight="700" fill="#17261f" text-anchor="middle">B</text>

          <!-- 可拖动动点 P -->
          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m14StartDrag">
            <circle :cx="m14Px" :cy="m14Y" r="20" fill="transparent" />
            <circle :cx="m14Px" :cy="m14Y" r="13" :fill="m14Metrics.isOpt ? '#16a34a' : '#dc2626'" fill-opacity="0.18" />
            <circle :cx="m14Px" :cy="m14Y" r="6.8" :fill="m14Metrics.isOpt ? '#16a34a' : '#dc2626'" stroke="#ffffff" stroke-width="2" />
            <text :x="m14Px" :y="m14Y + 25" font-size="12" font-weight="700" :fill="m14Metrics.isOpt ? '#15803d' : '#dc2626'" text-anchor="middle">
              {{ m14Metrics.isOpt ? 'P（最短点！）' : '⇆ 拖我 P' }}
            </text>
          </g>
        </svg>
      </div>

      <!-- 右侧实时读数与结论面板 -->
      <div class="space-y-2.5 text-xs">
        <div
          class="p-4 rounded-2xl border transition"
          :class="m14Metrics.isOpt ? 'bg-emerald-50 border-emerald-300' : 'bg-[#f9faf9] border-[#dfe6e1]'"
        >
          <div class="text-[11px] text-[#607268]">当前折线总长 AP + PB（= AP + PB′）</div>
          <div class="flex items-baseline gap-2 mt-1">
            <span class="text-3xl font-extrabold font-mono" :class="m14Metrics.isOpt ? 'text-emerald-700' : 'text-[#dc2626]'">
              {{ m14Metrics.total }}
            </span>
            <span class="text-xs text-[#607268]">cm</span>
            <span
              class="ml-auto px-2 py-0.5 rounded-full text-[11px] font-bold"
              :class="m14Metrics.isOpt ? 'bg-emerald-600 text-white' : 'bg-amber-100 text-amber-800'"
            >
              {{ m14Metrics.isOpt ? '✅ 达到最小值！' : `比最短多 +${m14Metrics.diff}` }}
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
              <div class="text-[10px] text-emerald-700">理论最短 AB′</div>
              <div class="font-mono font-bold text-emerald-800">10.00</div>
            </div>
          </div>
        </div>

        <div class="p-3.5 rounded-xl bg-blue-50/60 border border-blue-200 leading-relaxed text-[#1e293b]">
          <b class="text-blue-900">💡 拖动顿悟：</b>
          无论 P 在哪，由轴对称始终有 <b>PB = PB′</b>。所以折线 <b>AP + PB = AP + PB′</b>。只有当 <b>A、P、B′ 三点共线</b>时，折线拉成一条直线，长度达到最小值 AB′ = 10（由水平距 8 与纵距和 2+4=6 勾股算出）！
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== M07：反比例面积法可拖动实验 ==================== -->
  <div v-else-if="modelCode === 'M07'" class="space-y-3.5">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-xs px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 font-bold">🖐 动手拖动实验</span>
        <b class="text-sm text-[#17261f]">反比例面积法：沿双曲线拖动红点 P，观察矩形与三角形面积</b>
      </div>
      <div class="flex flex-wrap items-center gap-2 text-xs">
        <label class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-[#f9faf9] border border-[#dfe6e1]">
          <span class="font-semibold text-[#607268]">k 值：</span>
          <button
            v-for="kv in [-12, -6, 6, 12]"
            :key="kv"
            @click="m07SetK(kv)"
            class="px-2 py-0.5 rounded font-mono font-bold cursor-pointer transition"
            :class="m07K === kv ? 'bg-[#1f6f54] text-white' : 'bg-white border border-[#dfe6e1] hover:border-[#1f6f54]'"
          >
            {{ kv }}
          </button>
        </label>
        <button
          @click="m07ShowSym = !m07ShowSym"
          class="px-2.5 py-1 rounded-lg border cursor-pointer transition"
          :class="m07ShowSym ? 'bg-[#e8f3ee] border-[#1f6f54] text-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1] text-[#607268]'"
        >
          {{ m07ShowSym ? '👁 隐藏正比例交点' : '👁 显示正比例对称交点' }}
        </button>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-2xl bg-[#fafaf7] border border-[#dfe6e1] p-2.5 overflow-hidden">
        <svg
          ref="m07Svg"
          viewBox="0 0 520 320"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m07MoveDrag"
          @pointerup="m07EndDrag"
          @pointercancel="m07EndDrag"
        >
          <!-- 网格线 -->
          <g stroke="#e2e8f0" stroke-width="0.8">
            <line v-for="i in 19" :key="'gx' + i" :x1="m07Ox + (i - 10) * m07Sc" y1="16" :x2="m07Ox + (i - 10) * m07Sc" y2="304" />
            <line v-for="j in 13" :key="'gy' + j" x1="24" :y1="m07Oy + (j - 7) * m07Sc" x2="496" :y2="m07Oy + (j - 7) * m07Sc" />
          </g>

          <!-- 坐标轴 -->
          <line x1="20" :y1="m07Oy" x2="500" :y2="m07Oy" stroke="#475569" stroke-width="1.6" />
          <line :x1="m07Ox" y1="12" :x2="m07Ox" y2="308" stroke="#475569" stroke-width="1.6" />
          <text x="504" :y="m07Oy + 4" font-size="12" font-weight="700" fill="#475569">x</text>
          <text :x="m07Ox + 10" y="20" font-size="12" font-weight="700" fill="#475569">y</text>
          <text :x="m07Ox - 10" :y="m07Oy + 13" font-size="11" fill="#475569">O</text>

          <!-- 动态等积矩形 OPMQ 与直角三角形 OPQ -->
          <rect
            :x="m07Geom.rx" :y="m07Geom.ry" :width="m07Geom.rw" :height="m07Geom.rh"
            fill="#10b981" fill-opacity="0.16" stroke="#1f6f54" stroke-width="1.6" stroke-dasharray="4,3"
          />
          <polygon
            :points="`${m07Ox},${m07Oy} ${m07Geom.Q.x},${m07Geom.Q.y} ${m07Geom.P.x},${m07Geom.P.y}`"
            fill="#f59e0b" fill-opacity="0.22" stroke="#d97706" stroke-width="1.5"
          />
          <polyline :points="rightAnglePath(m07Geom.Q.x, m07Geom.Q.y, m07Ox, m07Oy, m07Geom.P.x, m07Geom.P.y, 7)" fill="none" stroke="#1f6f54" stroke-width="1.3" />

          <!-- 正比例中心对称演示线 -->
          <g v-if="m07ShowSym">
            <line
              :x1="m07Geom.P.x" :y1="m07Geom.P.y" :x2="m07Geom.P2.x" :y2="m07Geom.P2.y"
              stroke="#7c3aed" stroke-width="1.7" stroke-dasharray="5,3"
            />
            <circle :cx="m07Geom.P2.x" :cy="m07Geom.P2.y" r="4.5" fill="#7c3aed" />
            <text :x="m07Geom.P2.x" :y="m07Geom.P2.y - 10" font-size="11" font-weight="700" fill="#7c3aed" text-anchor="middle">
              P′({{ (-m07Px).toFixed(1) }}, {{ (-m07Py).toFixed(1) }})
            </text>
          </g>

          <!-- 双曲线两支 -->
          <polyline :points="m07BranchPos" fill="none" stroke="#2563eb" stroke-width="2.4" />
          <polyline :points="m07BranchNeg" fill="none" stroke="#2563eb" stroke-width="2.4" />
          <!-- 印刷级分式标签 y = k/x -->
          <g fill="#2563eb" font-weight="700">
            <text x="458" y="34" font-size="12.5" text-anchor="end">y =</text>
            <text x="474" y="25" font-size="11.5" text-anchor="middle">{{ m07K }}</text>
            <line x1="463" y1="29" x2="485" y2="29" stroke="#2563eb" stroke-width="1.3" />
            <text x="474" y="40" font-size="11.5" text-anchor="middle">x</text>
          </g>

          <!-- 矩形中心面积锁死标签 -->
          <text
            :x="m07Geom.rx + m07Geom.rw / 2"
            :y="m07Geom.ry + m07Geom.rh / 2 + 4"
            font-size="12" font-weight="800" fill="#065f46" text-anchor="middle"
          >
            S = {{ m07Geom.rectArea }}
          </text>

          <!-- 垂足 Q、M -->
          <circle :cx="m07Geom.Q.x" :cy="m07Geom.Q.y" r="3" fill="#1f6f54" />
          <text :x="m07Geom.Q.x" :y="m07Oy + (m07Py >= 0 ? 15 : -8)" font-size="11" font-weight="700" fill="#1f6f54" text-anchor="middle">Q</text>
          <circle :cx="m07Geom.M.x" :cy="m07Geom.M.y" r="3" fill="#1f6f54" />
          <text :x="m07Ox + (m07Px >= 0 ? -12 : 12)" :y="m07Geom.M.y + 4" font-size="11" font-weight="700" fill="#1f6f54" text-anchor="middle">M</text>

          <!-- 可拖动点 P -->
          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m07StartDrag">
            <circle :cx="m07Geom.P.x" :cy="m07Geom.P.y" r="22" fill="transparent" />
            <circle :cx="m07Geom.P.x" :cy="m07Geom.P.y" r="13" fill="#dc2626" fill-opacity="0.2" />
            <circle :cx="m07Geom.P.x" :cy="m07Geom.P.y" r="6.8" fill="#dc2626" stroke="#ffffff" stroke-width="2" />
            <text
              :x="m07Geom.P.x + (m07Px >= 0 ? 12 : -12)"
              :y="m07Geom.P.y + (m07Py >= 0 ? -10 : 18)"
              font-size="11.5" font-weight="700" fill="#dc2626"
              :text-anchor="m07Px >= 0 ? 'start' : 'end'"
            >
              P({{ m07Geom.xStr }}, {{ m07Geom.yStr }})
            </text>
          </g>
        </svg>
      </div>

      <div class="space-y-2.5 text-xs">
        <div class="p-4 rounded-2xl bg-emerald-50/70 border border-emerald-200 space-y-2.5">
          <div class="text-[11px] font-bold text-emerald-800">矩形面积实时验算（无论 P 拖到哪，乘积锁死！）</div>
          <div class="font-mono text-base md:text-lg font-extrabold text-[#17261f] flex flex-wrap items-center gap-1.5">
            <span>|x| × |y| =</span>
            <span class="px-1.5 py-0.5 rounded bg-white border border-emerald-200 text-blue-700">{{ m07Geom.absX }}</span>
            <span>×</span>
            <span class="px-1.5 py-0.5 rounded bg-white border border-emerald-200 text-amber-700">{{ m07Geom.absY }}</span>
            <span>=</span>
            <span class="px-2 py-0.5 rounded bg-emerald-600 text-white">{{ m07Geom.rectArea }}</span>
          </div>
          <div class="grid grid-cols-2 gap-2 pt-1">
            <div class="p-2 rounded-xl bg-white border border-emerald-200">
              <div class="text-[10px] text-[#607268]">矩形 OPMQ 面积</div>
              <div class="font-mono text-sm font-bold text-emerald-700">|k| = {{ m07Geom.rectArea }}（恒定）</div>
            </div>
            <div class="p-2 rounded-xl bg-white border border-amber-200">
              <div class="text-[10px] text-[#607268]">直角 △OPQ 面积</div>
              <div class="font-mono text-sm font-bold text-amber-700 flex items-center gap-0.5">
                <span class="inline-flex flex-col items-center leading-none text-[10px] mx-0.5"><span class="border-b border-current px-0.5 pb-[1px]">1</span><span class="pt-[1px]">2</span></span>
                <span>|k| = {{ m07Geom.triArea }}（恒定）</span>
              </div>
            </div>
          </div>
        </div>

        <div class="p-3.5 rounded-xl bg-blue-50/60 border border-blue-200 leading-relaxed text-[#1e293b]">
          <b class="text-blue-900">💡 拖动顿悟：</b>
          试着把红点 P 拖成「又细又高」或「又扁又长」——甚至拖过 y 轴跳到另一支！矩形形状剧烈变形，但 <b>长 × 宽 = |k|</b> 与 <b>△OPQ 面积 = <span class="inline-flex flex-col items-center leading-none align-middle text-[10px] mx-0.5"><span class="border-b border-current px-0.5">1</span><span>2</span></span>|k|</b> 纹丝不动。考场遇到反比例求面积，直接找 k 就出答案！
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== M16：三条基本轨迹拖点留痕实验 ==================== -->
  <div v-else-if="modelCode === 'M16'" class="space-y-3.5">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-xs px-2.5 py-0.5 rounded-full bg-purple-100 text-purple-800 font-bold">🖐 动手拖动实验</span>
        <b class="text-sm text-[#17261f]">三条基本轨迹：自由拖动红点 P，满足等距条件自动留红点成线</b>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <button
          v-for="[id, label] in [['circle', '① 圆（到定点等距）'], ['perp', '② 中垂线（到两点等距）'], ['bisector', '③ 角平分线（到两边等距）']]"
          :key="id"
          @click="m16ResetMode(id)"
          class="px-2.5 py-1 rounded-lg border cursor-pointer transition"
          :class="m16Mode === id ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1] hover:border-[#1f6f54]'"
        >
          {{ label }}
        </button>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <div class="rounded-2xl bg-[#fafaf7] border border-[#dfe6e1] p-2.5 overflow-hidden">
        <svg
          ref="m16Svg"
          viewBox="0 0 520 310"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m16MoveDrag"
          @pointerup="m16EndDrag"
          @pointercancel="m16EndDrag"
        >
          <!-- 模式 1：圆 -->
          <g v-if="m16Mode === 'circle'">
            <circle :cx="m16CircleO.x" :cy="m16CircleO.y" :r="m16CircleR" fill="none" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="5,5" />
            <line :x1="m16CircleO.x" :y1="m16CircleO.y" :x2="m16Pos.x" :y2="m16Pos.y" :stroke="m16Status.on ? '#16a34a' : '#2563eb'" stroke-width="2" />
            <circle :cx="m16CircleO.x" :cy="m16CircleO.y" r="4.5" fill="#17261f" />
            <text :x="m16CircleO.x - 12" :y="m16CircleO.y + 15" font-size="12" font-weight="700" fill="#17261f">定点 O</text>
          </g>

          <!-- 模式 2：垂直平分线 -->
          <g v-else-if="m16Mode === 'perp'">
            <line x1="260" y1="24" x2="260" y2="286" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="5,5" />
            <line :x1="m16PerpA.x" :y1="m16PerpA.y" :x2="m16PerpB.x" :y2="m16PerpB.y" stroke="#17261f" stroke-width="2" />
            <line :x1="m16Pos.x" :y1="m16Pos.y" :x2="m16PerpA.x" :y2="m16PerpA.y" :stroke="m16Status.on ? '#16a34a' : '#2563eb'" stroke-width="2" />
            <line :x1="m16Pos.x" :y1="m16Pos.y" :x2="m16PerpB.x" :y2="m16PerpB.y" :stroke="m16Status.on ? '#16a34a' : '#d97706'" stroke-width="2" />
            <circle :cx="m16PerpA.x" :cy="m16PerpA.y" r="4.5" fill="#17261f" />
            <text :x="m16PerpA.x" :y="m16PerpA.y + 18" font-size="12" font-weight="700" fill="#17261f" text-anchor="middle">定点 A</text>
            <circle :cx="m16PerpB.x" :cy="m16PerpB.y" r="4.5" fill="#17261f" />
            <text :x="m16PerpB.x" :y="m16PerpB.y + 18" font-size="12" font-weight="700" fill="#17261f" text-anchor="middle">定点 B</text>
          </g>

          <!-- 模式 3：角平分线 -->
          <g v-else>
            <line :x1="m16BisO.x" :y1="m16BisO.y" x2="465" y2="155" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="5,5" />
            <line :x1="m16BisO.x" :y1="m16BisO.y" :x2="m16BisO.x + 390 * Math.cos(m16BisHalf)" :y2="m16BisO.y - 390 * Math.sin(m16BisHalf)" stroke="#17261f" stroke-width="2" />
            <line :x1="m16BisO.x" :y1="m16BisO.y" :x2="m16BisO.x + 390 * Math.cos(m16BisHalf)" :y2="m16BisO.y + 390 * Math.sin(m16BisHalf)" stroke="#17261f" stroke-width="2" />
            <text x="432" y="42" font-size="12" font-weight="700" fill="#17261f">A</text>
            <text x="432" y="276" font-size="12" font-weight="700" fill="#17261f">B</text>
            <circle :cx="m16BisO.x" :cy="m16BisO.y" r="4.5" fill="#17261f" />
            <text :x="m16BisO.x - 14" :y="m16BisO.y + 4" font-size="12" font-weight="700" fill="#17261f">O</text>
            <line v-if="m16Status.D" :x1="m16Pos.x" :y1="m16Pos.y" :x2="m16Status.D.x" :y2="m16Status.D.y" :stroke="m16Status.on ? '#16a34a' : '#2563eb'" stroke-width="1.8" stroke-dasharray="4,3" />
            <line v-if="m16Status.E" :x1="m16Pos.x" :y1="m16Pos.y" :x2="m16Status.E.x" :y2="m16Status.E.y" :stroke="m16Status.on ? '#16a34a' : '#d97706'" stroke-width="1.8" stroke-dasharray="4,3" />
            <polyline v-if="m16Status.D" :points="rightAnglePath(m16Status.D.x, m16Status.D.y, m16BisO.x, m16BisO.y, m16Pos.x, m16Pos.y, 7)" fill="none" stroke="#64748b" stroke-width="1.2" />
            <polyline v-if="m16Status.E" :points="rightAnglePath(m16Status.E.x, m16Status.E.y, m16BisO.x, m16BisO.y, m16Pos.x, m16Pos.y, 7)" fill="none" stroke="#64748b" stroke-width="1.2" />
          </g>

          <!-- 满足轨迹条件的红点留痕 -->
          <circle v-for="(pt, idx) in m16Trail" :key="idx" :cx="pt.x" :cy="pt.y" r="3.4" fill="#16a34a" fill-opacity="0.85" />

          <!-- 可自由拖动红点 P -->
          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m16StartDrag">
            <circle :cx="m16Pos.x" :cy="m16Pos.y" r="22" fill="transparent" />
            <circle :cx="m16Pos.x" :cy="m16Pos.y" r="13" :fill="m16Status.on ? '#16a34a' : '#dc2626'" fill-opacity="0.2" />
            <circle :cx="m16Pos.x" :cy="m16Pos.y" r="6.8" :fill="m16Status.on ? '#16a34a' : '#dc2626'" stroke="#ffffff" stroke-width="2" />
            <text :x="m16Pos.x + 12" :y="m16Pos.y - 10" font-size="12" font-weight="700" :fill="m16Status.on ? '#15803d' : '#dc2626'">P</text>
          </g>
        </svg>
      </div>

      <div class="space-y-2.5 text-xs">
        <div
          class="p-4 rounded-2xl border space-y-2.5"
          :class="m16Status.on ? 'bg-emerald-50 border-emerald-300' : 'bg-[#f9faf9] border-[#dfe6e1]'"
        >
          <div class="flex items-center justify-between">
            <span class="font-bold text-[#17261f]">实时距离校验</span>
            <span
              class="px-2 py-0.5 rounded-full text-[11px] font-bold"
              :class="m16Status.on ? 'bg-emerald-600 text-white' : 'bg-amber-100 text-amber-800'"
            >
              {{ m16Status.on ? '✅ 落在轨迹上（已留痕）' : '偏离轨迹（继续靠近）' }}
            </span>
          </div>
          <div class="grid grid-cols-2 gap-2 text-center">
            <div class="p-2 rounded-xl bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">{{ m16Status.d1Label }}</div>
              <div class="font-mono text-base font-extrabold text-blue-700">{{ m16Status.d1 }}</div>
            </div>
            <div class="p-2 rounded-xl bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">{{ m16Status.d2Label }}</div>
              <div class="font-mono text-base font-extrabold text-amber-700">{{ m16Status.d2 }}</div>
            </div>
          </div>
          <div class="flex gap-2">
            <button @click="m16PlayAuto" class="flex-1 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer">
              ✨ 一键沿轨迹自动描点
            </button>
            <button @click="m16Trail = []" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white hover:bg-[#f4f6f4] cursor-pointer">
              清空
            </button>
          </div>
        </div>

        <div class="p-3.5 rounded-xl bg-purple-50/60 border border-purple-200 leading-relaxed text-[#1e293b]">
          <b class="text-purple-900">💡 轨迹口诀：</b>{{ m16Status.rule }}。当前已记录 <b>{{ m16Trail.length }}</b> 个满足条件的轨迹点！
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== M15：折叠 / 旋转双模式交互实验 ==================== -->
  <div v-else-if="modelCode === 'M15'" class="space-y-3.5">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="text-xs px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-900 font-bold">🖐 动手拖动实验</span>
        <b class="text-sm text-[#17261f]">折叠翻折与 90° 旋转：拖动滑块或动点，看对应边角如何重合</b>
      </div>
      <div class="flex items-center gap-1.5 text-xs">
        <button
          @click="m15Mode = 'fold'"
          class="px-2.5 py-1 rounded-lg border cursor-pointer transition"
          :class="m15Mode === 'fold' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1]'"
        >
          ① 矩形沿折痕翻折
        </button>
        <button
          @click="m15Mode = 'rotate'"
          class="px-2.5 py-1 rounded-lg border cursor-pointer transition"
          :class="m15Mode === 'rotate' ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1]'"
        >
          ② 旋转 90°（拖点 E 看 F）
        </button>
      </div>
    </div>

    <div class="grid lg:grid-cols-[1.35fr_1fr] gap-4 items-center">
      <!-- 模式 1：折叠 -->
      <div v-if="m15Mode === 'fold'" class="rounded-2xl bg-[#fafaf7] border border-[#dfe6e1] p-2.5 overflow-hidden">
        <svg viewBox="0 0 440 245" class="w-full h-auto block select-none">
          <rect x="116" y="44" width="208" height="156" fill="#ffffff" stroke="#17261f" stroke-width="1.8" />
          <!-- 原始 △ABE 虚线轮廓 -->
          <polygon :points="`${fA.x},${fA.y} ${fB.x},${fB.y} ${fE.x},${fE.y}`" fill="#e2e8f0" fill-opacity="0.35" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4,3" />
          <!-- 折痕 BE -->
          <line :x1="fB.x" :y1="fB.y" :x2="fE.x" :y2="fE.y" stroke="#dc2626" stroke-width="2.2" stroke-dasharray="6,3" />
          <!-- 翻折中三角形 △A'BE -->
          <polygon
            :points="`${m15FoldState.Ap.x.toFixed(1)},${m15FoldState.Ap.y.toFixed(1)} ${fB.x},${fB.y} ${fE.x},${fE.y}`"
            fill="#fde68a" fill-opacity="0.65" stroke="#d97706" stroke-width="2"
          />
          <!-- 垂直平分路径 A - M - F -->
          <line :x1="fA.x" :y1="fA.y" :x2="m15FoldState.Ap.x" :y2="m15FoldState.Ap.y" stroke="#1f6f54" stroke-width="1.5" stroke-dasharray="3,3" />
          <polyline v-if="m15FoldPct > 15" :points="rightAnglePath(fM.x, fM.y, fE.x, fE.y, fF.x, fF.y, 7)" fill="none" stroke="#1f6f54" stroke-width="1.3" />
          <polyline v-if="m15FoldState.isFlat" :points="rightAnglePath(fF.x, fF.y, fB.x, fB.y, fE.x, fE.y, 8)" fill="none" stroke="#d97706" stroke-width="1.6" />

          <circle :cx="fA.x" :cy="fA.y" r="3.5" fill="#64748b" /><text x="104" y="42" font-size="12" font-weight="700" fill="#64748b">A</text>
          <circle :cx="fD.x" :cy="fD.y" r="3.5" fill="#17261f" /><text x="336" y="42" font-size="12" font-weight="700" fill="#17261f">D</text>
          <circle :cx="fC.x" :cy="fC.y" r="3.5" fill="#17261f" /><text x="336" y="206" font-size="12" font-weight="700" fill="#17261f">C</text>
          <circle :cx="fB.x" :cy="fB.y" r="4" fill="#17261f" /><text x="104" y="206" font-size="12" font-weight="700" fill="#17261f">B</text>
          <circle :cx="fE.x" :cy="fE.y" r="4" fill="#dc2626" /><text x="220" y="34" font-size="12" font-weight="700" fill="#dc2626" text-anchor="middle">E（折痕端点）</text>
          <circle :cx="m15FoldState.Ap.x" :cy="m15FoldState.Ap.y" r="5.5" fill="#d97706" stroke="#ffffff" stroke-width="1.8" />
          <text :x="m15FoldState.Ap.x + 12" :y="m15FoldState.Ap.y + 5" font-size="12.5" font-weight="800" fill="#b45309">
            {{ m15FoldState.isFlat ? 'F（重合点）' : 'A′' }}
          </text>
          <text x="220" y="230" font-size="11" fill="#475569" text-anchor="middle">翻折进度：{{ m15FoldState.angleDeg }}° ｜ 折痕 BE 始终垂直平分 AF</text>
        </svg>
      </div>

      <!-- 模式 2：旋转 90° + 拖点 E -->
      <div v-else class="rounded-2xl bg-[#fafaf7] border border-[#dfe6e1] p-2.5 overflow-hidden">
        <svg
          ref="m15Svg"
          viewBox="0 0 440 272"
          class="w-full h-auto block touch-none select-none"
          @pointermove="m15MoveDragE"
          @pointerup="m15EndDragE"
          @pointercancel="m15EndDragE"
        >
          <!-- 水平轨道 y = C.y - 2*42 = 152（90° 时 F 永远在这条直线上！） -->
          <line v-if="m15RotState.is90" x1="80" :y1="rC.y - 2 * rUnit" x2="395" :y2="rC.y - 2 * rUnit" stroke="#16a34a" stroke-width="1.4" stroke-dasharray="5,4" />
          <text v-if="m15RotState.is90" x="392" :y="rC.y - 2 * rUnit - 6" font-size="10.5" font-weight="700" fill="#15803d" text-anchor="end">F 恒在高度 FK = 2 的水平线上！</text>

          <polygon :points="`${rA.x},${rA.y} ${rC.x},${rC.y} ${rB.x},${rB.y}`" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.8" />
          <polyline :points="rightAnglePath(rC.x, rC.y, rA.x, rA.y, rB.x, rB.y, 9)" fill="none" stroke="#1f6f54" stroke-width="1.4" />

          <!-- 旋转生成的 △DEF -->
          <polygon
            :points="`${rD.x},${rD.y} ${m15RotState.E.x.toFixed(1)},${m15RotState.E.y.toFixed(1)} ${m15RotState.F.x.toFixed(1)},${m15RotState.F.y.toFixed(1)}`"
            fill="#fef3c7" fill-opacity="0.65" stroke="#d97706" stroke-width="1.9"
          />
          <line :x1="m15RotState.F.x" :y1="m15RotState.F.y" :x2="m15RotState.K.x" :y2="m15RotState.K.y" stroke="#16a34a" stroke-width="1.4" stroke-dasharray="3,3" />
          <polyline v-if="m15RotState.is90" :points="rightAnglePath(m15RotState.E.x, m15RotState.E.y, rD.x, rD.y, m15RotState.F.x, m15RotState.F.y, 8)" fill="none" stroke="#d97706" stroke-width="1.6" />

          <circle :cx="rA.x" :cy="rA.y" r="4" fill="#17261f" /><text x="98" y="242" font-size="12" font-weight="700" fill="#17261f">A</text>
          <circle :cx="rC.x" :cy="rC.y" r="4" fill="#17261f" /><text x="290" y="242" font-size="12" font-weight="700" fill="#17261f">C</text>
          <circle :cx="rB.x" :cy="rB.y" r="4" fill="#17261f" /><text x="290" y="68" font-size="12" font-weight="700" fill="#17261f">B</text>
          <circle :cx="rD.x" :cy="rD.y" r="4.5" fill="#1f6f54" /><text x="194" y="254" font-size="12" font-weight="700" fill="#1f6f54" text-anchor="middle">D（AC中点）</text>
          <circle :cx="m15RotState.F.x" :cy="m15RotState.F.y" r="5" fill="#16a34a" stroke="#ffffff" stroke-width="1.6" />
          <text :x="m15RotState.F.x + 10" :y="m15RotState.F.y - 8" font-size="12" font-weight="800" fill="#15803d">F</text>

          <!-- 可拖动动点 E（沿斜边 AB 滑动） -->
          <g class="cursor-grab active:cursor-grabbing" @pointerdown="m15StartDragE">
            <circle :cx="m15RotState.E.x" :cy="m15RotState.E.y" r="20" fill="transparent" />
            <circle :cx="m15RotState.E.x" :cy="m15RotState.E.y" r="12" fill="#dc2626" fill-opacity="0.2" />
            <circle :cx="m15RotState.E.x" :cy="m15RotState.E.y" r="6.5" fill="#dc2626" stroke="#ffffff" stroke-width="1.8" />
            <text :x="m15RotState.E.x - 16" :y="m15RotState.E.y - 8" font-size="11.5" font-weight="700" fill="#dc2626" text-anchor="end">拖我 E</text>
          </g>
        </svg>
      </div>

      <!-- 右侧控制面板 -->
      <div class="space-y-3 text-xs">
        <div class="p-4 rounded-2xl bg-[#f9faf9] border border-[#dfe6e1] space-y-3">
          <template v-if="m15Mode === 'fold'">
            <div class="flex items-center justify-between">
              <span class="font-bold text-[#17261f]">翻折进度滑块</span>
              <span class="font-mono font-bold text-[#1f6f54]">{{ m15FoldState.angleDeg }}° / 180°</span>
            </div>
            <input type="range" min="0" max="100" v-model.number="m15FoldPct" class="w-full accent-[#1f6f54] cursor-pointer" />
            <div class="flex gap-2">
              <button @click="m15TogglePlay" class="flex-1 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">▶ 自动翻折演示</button>
              <button @click="m15FoldPct = 0" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white cursor-pointer">展开</button>
              <button @click="m15FoldPct = 100" class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white cursor-pointer">贴合</button>
            </div>
            <div class="p-2.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-950 leading-relaxed">
              <b>核心不变量：</b>无论翻到哪里，<b>BA′ = BA = 6</b>、<b>EA′ = EA = 4</b>，且折痕 BE 永远垂直平分连接线 AA′！
            </div>
          </template>
          <template v-else>
            <div class="flex items-center justify-between">
              <span class="font-bold text-[#17261f]">旋转角 ∠DEF</span>
              <span class="font-mono font-bold text-[#1f6f54]">{{ m15RotDeg }}°</span>
            </div>
            <input type="range" min="0" max="90" v-model.number="m15RotDeg" class="w-full accent-[#1f6f54] cursor-pointer" />
            <button @click="m15TogglePlay" class="w-full py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">▶ 演示 0° → 90° 旋转</button>
            <div class="grid grid-cols-3 gap-1.5 text-center">
              <div class="p-1.5 rounded-lg bg-white border border-[#e6ece8]"><div class="text-[10px] text-[#607268]">DE = EF</div><div class="font-mono font-bold">{{ m15RotState.de }}</div></div>
              <div class="p-1.5 rounded-lg bg-white border border-[#e6ece8]"><div class="text-[10px] text-[#607268]">DF</div><div class="font-mono font-bold">{{ m15RotState.df }}</div></div>
              <div class="p-1.5 rounded-lg bg-emerald-50 border border-emerald-200"><div class="text-[10px] text-emerald-700">高度 FK</div><div class="font-mono font-bold text-emerald-800">{{ m15RotState.fk }}</div></div>
            </div>
            <div class="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-950 leading-relaxed">
              <b>🔥 拖红点 E 试试！</b>当旋转角锁在 90° 时，无论把 E 沿斜边拖到哪，点 F 离底边 AC 的高度 <b>FK 永远恒等于 AD = 2.00</b>！
            </div>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>
