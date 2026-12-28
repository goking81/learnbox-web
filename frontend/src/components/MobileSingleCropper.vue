<script setup>
/**
 * 手机 / 平板 / 电脑通用全屏「单题白框裁切器」（100% 复刻学习机拍单题手拉白框体验）
 * - 纯黑沉浸式视图 + 顶部「框选单题，识别更精准」胶囊
 * - 四只白色 L 形直角抓手 + 四边拉手（44px 触控大热区，touch-action: none 绝不与滚动冲突）
 * - 底栏三枚大圆钮：↺ 旋转 90° | ✓ 翠绿确认裁切 | ✕ 重拍取消
 * - 点击 ✓ 后按原图高清分辨率（最长边 1800px）直接 Canvas 裁出单题 JPEG File 发给后端单题极速精读
 */
import { ref, computed, watch, onUnmounted } from 'vue'

const props = defineProps({
  open: Boolean,
  file: { type: Object, default: null }, // File
})

const emit = defineEmits(['cancel', 'confirm'])

const stageRef = ref(null)
const loading = ref(false)
const exporting = ref(false)
const rotation = ref(0) // 0 | 90 | 180 | 270 (顺时针)
const displayUrl = ref('')
const srcImgObj = ref(null)
const curBox = ref({ x: 0.06, y: 0.28, w: 0.88, h: 0.34 })

// 拖拽态
const dragMode = ref('')
const dragStartPt = ref({ x: 0, y: 0 })
const dragStartBox = ref({ x: 0, y: 0, w: 0, h: 0 })

function clampBox(b) {
  let x = Math.max(0, Math.min(0.92, Number(b?.x ?? 0.06)))
  let y = Math.max(0, Math.min(0.92, Number(b?.y ?? 0.28)))
  let w = Math.max(0.08, Math.min(1 - x, Number(b?.w ?? 0.88)))
  let h = Math.max(0.06, Math.min(1 - y, Number(b?.h ?? 0.34)))
  return {
    x: Number(x.toFixed(4)),
    y: Number(y.toFixed(4)),
    w: Number(w.toFixed(4)),
    h: Number(h.toFixed(4)),
  }
}

let rawObjUrl = ''

function revokeRaw() {
  if (rawObjUrl) {
    try { URL.revokeObjectURL(rawObjUrl) } catch {}
    rawObjUrl = ''
  }
}

// 将旋转后的整页图渲染到展示 DataURL，保证坐标系与展示完全一致
function renderRotatedDisplay(img, deg) {
  const nw = img.naturalWidth || 1
  const nh = img.naturalHeight || 1
  const maxDim = 1600
  const scale = Math.min(1, maxDim / Math.max(nw, nh))
  const sw = Math.max(1, Math.round(nw * scale))
  const sh = Math.max(1, Math.round(nh * scale))
  const normDeg = ((deg % 360) + 360) % 360
  const swap = normDeg === 90 || normDeg === 270
  const cw = swap ? sh : sw
  const ch = swap ? sw : sh
  const cv = document.createElement('canvas')
  cv.width = cw
  cv.height = ch
  const ctx = cv.getContext('2d')
  if (ctx) {
    ctx.imageSmoothingEnabled = true
    ctx.imageSmoothingQuality = 'high'
    ctx.translate(cw / 2, ch / 2)
    ctx.rotate((normDeg * Math.PI) / 180)
    ctx.drawImage(img, -sw / 2, -sh / 2, sw, sh)
    displayUrl.value = cv.toDataURL('image/jpeg', 0.88)
  }
}

// 极速文字行投影方差检测：如果拍成横躺的卷子，打开瞬间就先自动扶正 90°，省得用户再点旋转
function detectLandscapeTextNeedRotate(img) {
  const nw = img.naturalWidth || 0
  const nh = img.naturalHeight || 0
  if (nw <= nh * 1.12) return 0
  try {
    const sc = 260 / Math.max(nw, nh)
    const sw = Math.max(30, Math.round(nw * sc))
    const sh = Math.max(30, Math.round(nh * sc))
    const cv = document.createElement('canvas')
    cv.width = sw
    cv.height = sh
    const ctx = cv.getContext('2d')
    if (!ctx) return 0
    ctx.drawImage(img, 0, 0, sw, sh)
    const data = ctx.getImageData(0, 0, sw, sh).data
    const grays = new Uint8Array(sw * sh)
    let sum = 0
    for (let i = 0, p = 0; i < grays.length; i++, p += 4) {
      const g = (data[p] * 77 + data[p + 1] * 150 + data[p + 2] * 29) >> 8
      grays[i] = g
      sum += g
    }
    const thr = (sum / grays.length) * 0.82
    const x0 = Math.floor(sw * 0.08), x1 = Math.floor(sw * 0.92)
    const y0 = Math.floor(sh * 0.08), y1 = Math.floor(sh * 0.92)
    const rArr = [], cArr = []
    for (let y = y0; y < y1; y++) {
      let c = 0
      for (let x = x0; x < x1; x++) if (grays[y * sw + x] < thr) c++
      rArr.push(c / Math.max(1, x1 - x0))
    }
    for (let x = x0; x < x1; x++) {
      let c = 0
      for (let y = y0; y < y1; y++) if (grays[y * sw + x] < thr) c++
      cArr.push(c / Math.max(1, y1 - y0))
    }
    const variance = (arr) => {
      const m = arr.reduce((a, b) => a + b, 0) / Math.max(1, arr.length)
      return arr.reduce((a, b) => a + (b - m) * (b - m), 0) / Math.max(1, arr.length)
    }
    return variance(cArr) > variance(rArr) * 1.15 ? 90 : 0
  } catch {
    return 0
  }
}

watch(
  () => [props.open, props.file],
  ([isOpen, f]) => {
    revokeRaw()
    if (!isOpen || !f) {
      displayUrl.value = ''
      srcImgObj.value = null
      return
    }
    loading.value = true
    curBox.value = { x: 0.06, y: 0.28, w: 0.88, h: 0.34 }
    rawObjUrl = URL.createObjectURL(f)
    const img = new Image()
    img.onload = () => {
      srcImgObj.value = img
      const autoDeg = detectLandscapeTextNeedRotate(img)
      rotation.value = autoDeg
      renderRotatedDisplay(img, autoDeg)
      loading.value = false
    }
    img.onerror = () => {
      loading.value = false
    }
    img.src = rawObjUrl
  },
  { immediate: true },
)

function rotate90() {
  if (!srcImgObj.value) return
  rotation.value = (rotation.value + 90) % 360
  renderRotatedDisplay(srcImgObj.value, rotation.value)
}

function getNormPoint(ev) {
  const el = stageRef.value
  if (!el) return { x: 0, y: 0 }
  const rect = el.getBoundingClientRect()
  return {
    x: Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(1, rect.width))),
    y: Math.max(0, Math.min(1, (ev.clientY - rect.top) / Math.max(1, rect.height))),
  }
}

function startDrag(mode, ev) {
  ev.preventDefault()
  ev.stopPropagation()
  dragMode.value = mode
  dragStartPt.value = getNormPoint(ev)
  dragStartBox.value = { ...curBox.value }
  window.addEventListener('pointermove', onPointerMove, { passive: false })
  window.addEventListener('pointerup', onPointerUp)
  window.addEventListener('pointercancel', onPointerUp)
}

function onPointerMove(ev) {
  if (!dragMode.value) return
  ev.preventDefault()
  const pt = getNormPoint(ev)
  const s = dragStartBox.value
  const dx = pt.x - dragStartPt.value.x
  const dy = pt.y - dragStartPt.value.y

  if (dragMode.value === 'draw') {
    const x1 = Math.min(dragStartPt.value.x, pt.x)
    const y1 = Math.min(dragStartPt.value.y, pt.y)
    const x2 = Math.max(dragStartPt.value.x, pt.x)
    const y2 = Math.max(dragStartPt.value.y, pt.y)
    curBox.value = clampBox({ x: x1, y: y1, w: Math.max(0.08, x2 - x1), h: Math.max(0.06, y2 - y1) })
    return
  }

  if (dragMode.value === 'move') {
    const nx = Math.max(0, Math.min(1 - s.w, s.x + dx))
    const ny = Math.max(0, Math.min(1 - s.h, s.y + dy))
    curBox.value = clampBox({ x: nx, y: ny, w: s.w, h: s.h })
    return
  }

  let x1 = s.x
  let y1 = s.y
  let x2 = s.x + s.w
  let y2 = s.y + s.h
  if (dragMode.value.includes('w')) x1 = Math.max(0, Math.min(x2 - 0.08, s.x + dx))
  if (dragMode.value.includes('e')) x2 = Math.min(1, Math.max(x1 + 0.08, s.x + s.w + dx))
  if (dragMode.value.includes('n')) y1 = Math.max(0, Math.min(y2 - 0.06, s.y + dy))
  if (dragMode.value.includes('s')) y2 = Math.min(1, Math.max(y1 + 0.06, s.y + s.h + dy))
  curBox.value = clampBox({ x: x1, y: y1, w: x2 - x1, h: y2 - y1 })
}

function onPointerUp() {
  dragMode.value = ''
  window.removeEventListener('pointermove', onPointerMove)
  window.removeEventListener('pointerup', onPointerUp)
  window.removeEventListener('pointercancel', onPointerUp)
}

onUnmounted(() => {
  onPointerUp()
  revokeRaw()
})

async function confirmCrop() {
  if (!srcImgObj.value || exporting.value) return
  exporting.value = true
  try {
    const img = srcImgObj.value
    const nw = img.naturalWidth || 1
    const nh = img.naturalHeight || 1
    const deg = ((rotation.value % 360) + 360) % 360
    const swap = deg === 90 || deg === 270
    const rotW = swap ? nh : nw
    const rotH = swap ? nw : nh

    // 先在离屏 Canvas 上还原全分辨率（上限 2400px 防低端手机内存溢出）旋正整图
    const preScale = Math.min(1, 2400 / Math.max(rotW, rotH))
    const fullW = Math.max(1, Math.round(rotW * preScale))
    const fullH = Math.max(1, Math.round(rotH * preScale))
    const fullCv = document.createElement('canvas')
    fullCv.width = fullW
    fullCv.height = fullH
    const fctx = fullCv.getContext('2d')
    fctx.imageSmoothingEnabled = true
    fctx.imageSmoothingQuality = 'high'
    fctx.translate(fullW / 2, fullH / 2)
    fctx.rotate((deg * Math.PI) / 180)
    const drawW = Math.round(nw * preScale)
    const drawH = Math.round(nh * preScale)
    fctx.drawImage(img, -drawW / 2, -drawH / 2, drawW, drawH)

    // 按当前白框精准裁切单题区域（最长边控在 1800px，印刷小字极清且上传秒传）
    const b = clampBox(curBox.value)
    const sx = Math.round(b.x * fullW)
    const sy = Math.round(b.y * fullH)
    const sw = Math.max(16, Math.round(b.w * fullW))
    const sh = Math.max(16, Math.round(b.h * fullH))
    const outScale = Math.min(1, 1800 / Math.max(sw, sh))
    const ow = Math.max(16, Math.round(sw * outScale))
    const oh = Math.max(16, Math.round(sh * outScale))

    const outCv = document.createElement('canvas')
    outCv.width = ow
    outCv.height = oh
    const octx = outCv.getContext('2d')
    octx.imageSmoothingEnabled = true
    octx.imageSmoothingQuality = 'high'
    octx.drawImage(fullCv, sx, sy, sw, sh, 0, 0, ow, oh)

    const blob = await new Promise((resolve) => outCv.toBlob(resolve, 'image/jpeg', 0.9))
    if (!blob) throw new Error('单题裁切失败，请重试')
    const croppedFile = new File([blob], `single_q_${Date.now()}.jpg`, { type: 'image/jpeg' })
    const previewUrl = outCv.toDataURL('image/jpeg', 0.85)
    emit('confirm', { file: croppedFile, previewUrl, w: ow, h: oh })
  } finally {
    exporting.value = false
  }
}

const boxStyle = computed(() => ({
  left: `${curBox.value.x * 100}%`,
  top: `${curBox.value.y * 100}%`,
  width: `${curBox.value.w * 100}%`,
  height: `${curBox.value.h * 100}%`,
}))
</script>

<template>
  <div
    v-if="open"
    class="no-print fixed inset-0 z-[90] bg-black flex flex-col select-none overflow-hidden"
    style="padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px);"
  >
    <!-- 顶部提示胶囊（复刻学习机拍单题极简风格） -->
    <div class="px-4 py-3 flex items-center justify-center relative shrink-0 z-20">
      <div class="px-4 py-1.5 rounded-full bg-white/15 backdrop-blur-xs text-white text-xs sm:text-sm font-semibold tracking-wide shadow">
        🎯 拖动白框四角框住单题，识别更快更准
      </div>
    </div>

    <!-- 中央全屏试卷裁切舞台 -->
    <div class="flex-1 min-h-0 flex items-center justify-center px-3 py-1 overflow-hidden">
      <div v-if="loading" class="text-white/80 text-xs">正在加载高清原图…</div>
      <div
        v-else-if="displayUrl"
        ref="stageRef"
        class="relative inline-block touch-none overflow-hidden cursor-crosshair max-w-full max-h-full"
        @pointerdown="startDrag('draw', $event)"
      >
        <img
          :src="displayUrl"
          draggable="false"
          class="block max-w-[94vw] max-h-[calc(100dvh-165px)] w-auto h-auto pointer-events-none"
          alt="框选单题"
        />
        <!-- 白色经典单题选框 + 深色外罩 -->
        <div
          class="absolute border-[1.5px] border-white/90 cursor-move"
          :style="{ ...boxStyle, boxShadow: '0 0 0 9999px rgba(0, 0, 0, 0.56)' }"
          @pointerdown="startDrag('move', $event)"
        >
          <!-- 极淡三分参考线 -->
          <div class="absolute inset-x-0 top-1/3 h-px bg-white/25 pointer-events-none"></div>
          <div class="absolute inset-x-0 top-2/3 h-px bg-white/25 pointer-events-none"></div>

          <!-- 四只醒目白色粗 L 形直角抓手（44x44px 触控大热区） -->
          <span @pointerdown="startDrag('nw', $event)" class="absolute -left-4 -top-4 w-11 h-11 flex items-center justify-center cursor-nwse-resize">
            <span class="w-6 h-6 border-t-[4px] border-l-[4px] border-white rounded-tl-xs translate-x-1 translate-y-1 shadow"></span>
          </span>
          <span @pointerdown="startDrag('ne', $event)" class="absolute -right-4 -top-4 w-11 h-11 flex items-center justify-center cursor-nesw-resize">
            <span class="w-6 h-6 border-t-[4px] border-r-[4px] border-white rounded-tr-xs -translate-x-1 translate-y-1 shadow"></span>
          </span>
          <span @pointerdown="startDrag('sw', $event)" class="absolute -left-4 -bottom-4 w-11 h-11 flex items-center justify-center cursor-nesw-resize">
            <span class="w-6 h-6 border-b-[4px] border-l-[4px] border-white rounded-bl-xs translate-x-1 -translate-y-1 shadow"></span>
          </span>
          <span @pointerdown="startDrag('se', $event)" class="absolute -right-4 -bottom-4 w-11 h-11 flex items-center justify-center cursor-nwse-resize">
            <span class="w-6 h-6 border-b-[4px] border-r-[4px] border-white rounded-br-xs -translate-x-1 -translate-y-1 shadow"></span>
          </span>

          <!-- 四条边中点抓手（单独拉宽/拉高） -->
          <span @pointerdown="startDrag('n', $event)" class="absolute left-1/2 -translate-x-1/2 -top-4 w-16 h-8 flex items-center justify-center cursor-ns-resize">
            <span class="w-9 h-1 rounded-full bg-white shadow"></span>
          </span>
          <span @pointerdown="startDrag('s', $event)" class="absolute left-1/2 -translate-x-1/2 -bottom-4 w-16 h-8 flex items-center justify-center cursor-ns-resize">
            <span class="w-9 h-1 rounded-full bg-white shadow"></span>
          </span>
          <span @pointerdown="startDrag('w', $event)" class="absolute top-1/2 -translate-y-1/2 -left-4 w-8 h-16 flex items-center justify-center cursor-ew-resize">
            <span class="w-1 h-9 rounded-full bg-white shadow"></span>
          </span>
          <span @pointerdown="startDrag('e', $event)" class="absolute top-1/2 -translate-y-1/2 -right-4 w-8 h-16 flex items-center justify-center cursor-ew-resize">
            <span class="w-1 h-9 rounded-full bg-white shadow"></span>
          </span>
        </div>
      </div>
    </div>

    <!-- 底部三枚经典圆形操作钮（旋转 · 绿色大勾确认 · 重拍取消） -->
    <div class="px-6 py-4 flex items-center justify-center gap-10 sm:gap-14 shrink-0 z-20 bg-gradient-to-t from-black/90 to-transparent">
      <button
        type="button"
        @click="rotate90"
        :disabled="exporting"
        class="flex flex-col items-center gap-1 text-white/85 hover:text-white cursor-pointer disabled:opacity-40"
        aria-label="旋转 90 度"
      >
        <span class="w-12 h-12 rounded-full bg-white/15 hover:bg-white/25 flex items-center justify-center text-xl">↻</span>
        <span class="text-[11px]">旋转</span>
      </button>

      <button
        type="button"
        @click="confirmCrop"
        :disabled="exporting || loading"
        class="flex flex-col items-center gap-1 cursor-pointer disabled:opacity-50"
        aria-label="确认裁切并开始识别"
      >
        <span class="w-16 h-16 rounded-full bg-[#10b981] hover:bg-[#059669] active:scale-95 transition text-white flex items-center justify-center text-3xl font-bold shadow-lg shadow-emerald-900/50">
          {{ exporting ? '…' : '✓' }}
        </span>
        <span class="text-[11px] text-emerald-300 font-semibold">{{ exporting ? '裁切中' : '框好识别' }}</span>
      </button>

      <button
        type="button"
        @click="emit('cancel')"
        :disabled="exporting"
        class="flex flex-col items-center gap-1 text-white/85 hover:text-white cursor-pointer disabled:opacity-40"
        aria-label="取消重拍"
      >
        <span class="w-12 h-12 rounded-full bg-white/15 hover:bg-white/25 flex items-center justify-center text-xl">✕</span>
        <span class="text-[11px]">重拍</span>
      </button>
    </div>
  </div>
</template>
