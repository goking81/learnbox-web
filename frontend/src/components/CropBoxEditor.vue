<script setup>
/**
 * 近全屏高清可视化整页试卷拖拽框选微调弹窗（鼠标 + 触屏通用，纯 Pointer Events，零第三方依赖）
 * 核心优化：
 * 1. 近全屏宽视野（96vw × 94vh），默认「高清铺宽」让卷面印刷字清晰如纸质原卷
 * 2. 支持多档缩放（适屏 / 100% 高清铺宽 / 140% / 180% + Ctrl+滚轮缩放），任何倍率拖拽 100% 精准
 * 3. 打开弹窗或换页时自动滚动把当前选框居中送到眼前，免去满卷找题
 * 4. 边角拖拽手柄置于框线外侧，绝不遮挡题干与公式文字
 * 5. 右侧实时高清大图预览 + 四向微调按钮
 */
import { ref, computed, watch, nextTick, onUnmounted } from 'vue'
import CropThumb from './CropThumb.vue'

const props = defineProps({
  open: Boolean,
  title: { type: String, default: '框选调整原卷裁剪区' },
  pages: { type: Array, default: () => [] }, // [{ page, path, url, w, h }]
  activePagePath: { type: String, default: '' },
  box: { type: Object, default: () => ({ x: 0.02, y: 0.05, w: 0.96, h: 0.25 }) },
  saving: Boolean,
  errMsg: { type: String, default: '' },
})

const emit = defineEmits(['close', 'confirm'])

const curPagePath = ref('')
const curBox = ref({ x: 0.02, y: 0.05, w: 0.96, h: 0.25 })
const stageRef = ref(null)
const scrollWrapRef = ref(null)

// 缩放模式：'fit' 整页适屏 | 数字百分比（100 = 铺满左侧画布宽度，140 = 1.4x，180 = 1.8x）
const zoomMode = ref(100)
const ZOOM_STEPS = [100, 140, 180, 220]

// 拖拽状态
const dragMode = ref('') // '' | 'draw' | 'move' | 'nw'|'n'|'ne'|'e'|'se'|'s'|'sw'|'w'
const dragStartPt = ref({ x: 0, y: 0 })
const dragStartBox = ref({ x: 0, y: 0, w: 0, h: 0 })

const curPageObj = computed(() => {
  if (!props.pages?.length) return null
  return props.pages.find((p) => p.path === curPagePath.value) || props.pages[0]
})

function clampBox(b) {
  let x = Math.max(0, Math.min(0.96, Number(b?.x ?? 0.02)))
  let y = Math.max(0, Math.min(0.96, Number(b?.y ?? 0.05)))
  let w = Math.max(0.04, Math.min(1 - x, Number(b?.w ?? 0.96)))
  let h = Math.max(0.03, Math.min(1 - y, Number(b?.h ?? 0.25)))
  return {
    x: Number(x.toFixed(4)),
    y: Number(y.toFixed(4)),
    w: Number(w.toFixed(4)),
    h: Number(h.toFixed(4)),
  }
}

function scrollToBoxCenter() {
  nextTick(() => {
    const wrap = scrollWrapRef.value
    const stage = stageRef.value
    if (!wrap || !stage) return
    const sh = stage.offsetHeight
    const sw = stage.offsetWidth
    if (sh <= 0) return
    const boxCenterY = (curBox.value.y + curBox.value.h / 2) * sh
    const boxCenterX = (curBox.value.x + curBox.value.w / 2) * sw
    wrap.scrollTo({
      top: Math.max(0, boxCenterY - wrap.clientHeight / 2 + 12),
      left: Math.max(0, boxCenterX - wrap.clientWidth / 2 + 12),
      behavior: 'smooth',
    })
  })
}

function onImgLoad() {
  if (zoomMode.value !== 'fit') {
    scrollToBoxCenter()
  }
}

function setZoom(mode) {
  zoomMode.value = mode
  if (mode !== 'fit') {
    setTimeout(scrollToBoxCenter, 60)
  }
}

function zoomStep(delta) {
  if (zoomMode.value === 'fit') {
    setZoom(delta > 0 ? 100 : 'fit')
    return
  }
  const cur = Number(zoomMode.value) || 100
  const next = Math.max(80, Math.min(240, cur + delta * 25))
  setZoom(next)
}

function onWheelZoom(ev) {
  if (!ev.ctrlKey) return
  ev.preventDefault()
  zoomStep(ev.deltaY < 0 ? 1 : -1)
}

watch(
  () => [props.open, props.activePagePath, props.box, props.pages],
  () => {
    if (!props.open) return
    curBox.value = clampBox(props.box)
    zoomMode.value = 100
    if (props.activePagePath && props.pages?.some((p) => p.path === props.activePagePath)) {
      curPagePath.value = props.activePagePath
    } else if (props.pages?.length) {
      curPagePath.value = props.pages[0].path
    } else {
      curPagePath.value = props.activePagePath || ''
    }
    setTimeout(scrollToBoxCenter, 120)
  },
  { immediate: true },
)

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
  window.addEventListener('pointermove', onPointerMove)
  window.addEventListener('pointerup', onPointerUp)
  window.addEventListener('pointercancel', onPointerUp)
}

function onPointerMove(ev) {
  if (!dragMode.value) return
  const pt = getNormPoint(ev)
  const s = dragStartBox.value
  const dx = pt.x - dragStartPt.value.x
  const dy = pt.y - dragStartPt.value.y

  if (dragMode.value === 'draw') {
    const x1 = Math.min(dragStartPt.value.x, pt.x)
    const y1 = Math.min(dragStartPt.value.y, pt.y)
    const x2 = Math.max(dragStartPt.value.x, pt.x)
    const y2 = Math.max(dragStartPt.value.y, pt.y)
    curBox.value = clampBox({ x: x1, y: y1, w: Math.max(0.04, x2 - x1), h: Math.max(0.03, y2 - y1) })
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
  if (dragMode.value.includes('w')) x1 = Math.max(0, Math.min(x2 - 0.04, s.x + dx))
  if (dragMode.value.includes('e')) x2 = Math.min(1, Math.max(x1 + 0.04, s.x + s.w + dx))
  if (dragMode.value.includes('n')) y1 = Math.max(0, Math.min(y2 - 0.03, s.y + dy))
  if (dragMode.value.includes('s')) y2 = Math.min(1, Math.max(y1 + 0.03, s.y + s.h + dy))
  curBox.value = clampBox({ x: x1, y: y1, w: x2 - x1, h: y2 - y1 })
}

function onPointerUp() {
  dragMode.value = ''
  window.removeEventListener('pointermove', onPointerMove)
  window.removeEventListener('pointerup', onPointerUp)
  window.removeEventListener('pointercancel', onPointerUp)
}

onUnmounted(onPointerUp)

function nudgeTopUp() {
  const b = curBox.value
  const ny = Math.max(0, b.y - 0.025)
  const nh = Math.min(1 - ny, b.h + (b.y - ny))
  curBox.value = clampBox({ ...b, y: ny, h: nh })
}

function nudgeBottomDown() {
  const b = curBox.value
  const nh = Math.min(1 - b.y, b.h + 0.025)
  curBox.value = clampBox({ ...b, h: nh })
}

function nudgeLeft() {
  const b = curBox.value
  const nx = Math.max(0, b.x - 0.03)
  const nw = Math.min(1 - nx, b.w + (b.x - nx))
  curBox.value = clampBox({ ...b, x: nx, w: nw })
}

function nudgeRight() {
  const b = curBox.value
  const nw = Math.min(1 - b.x, b.w + 0.03)
  curBox.value = clampBox({ ...b, w: nw })
}

function fullWidth() {
  curBox.value = clampBox({ ...curBox.value, x: 0.02, w: 0.96 })
}

function confirmCrop() {
  const p = curPageObj.value
  emit('confirm', {
    box: clampBox(curBox.value),
    pagePath: p?.path || curPagePath.value,
    pageUrl: p?.url || '',
    page: p?.page || 1,
  })
}

const boxStyle = computed(() => ({
  left: `${curBox.value.x * 100}%`,
  top: `${curBox.value.y * 100}%`,
  width: `${curBox.value.w * 100}%`,
  height: `${curBox.value.h * 100}%`,
}))

const stageWrapStyle = computed(() => {
  if (zoomMode.value === 'fit') return {}
  return { width: `${zoomMode.value}%`, minWidth: `${zoomMode.value}%` }
})
</script>

<template>
  <div v-if="open" class="no-print fixed inset-0 z-[70] flex items-center justify-center p-1.5 sm:p-3 bg-black/70 backdrop-blur-xs" @click.self="emit('close')">
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-[97vw] max-w-[1680px] h-[94vh] flex flex-col overflow-hidden">
      <!-- 顶栏 -->
      <div class="px-4 sm:px-5 py-2.5 border-b border-[#e6ece8] flex items-center justify-between gap-3 shrink-0 bg-white">
        <div class="min-w-0 flex-1">
          <div class="font-bold text-sm sm:text-base text-[#17261f] truncate">✂️ {{ title }}</div>
          <div class="text-[11px] sm:text-xs text-[#607268] truncate">
            已默认放大铺满画布看清每个字：在图上<b>直接拖出新框</b>，或拖动绿框/拉四角边线微调（支持 Ctrl + 滚轮缩放）
          </div>
        </div>
        <button @click="emit('close')" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer shrink-0 flex items-center justify-center">×</button>
      </div>

      <!-- 工具条：原卷页切换 + 缩放倍率 + 四向微调 -->
      <div class="px-4 sm:px-5 py-2 border-b border-[#e6ece8] bg-[#f8faf9] flex flex-wrap items-center gap-2 text-xs shrink-0">
        <div v-if="pages.length > 1" class="flex items-center gap-1 pr-2 border-r border-[#dfe6e1]">
          <span class="text-[#607268] font-semibold mr-0.5">原卷页：</span>
          <button
            v-for="(p, pi) in pages"
            :key="p.path"
            type="button"
            @click="curPagePath = p.path; setTimeout(scrollToBoxCenter, 100)"
            class="px-2.5 py-1 rounded-lg border cursor-pointer transition font-semibold"
            :class="curPageObj?.path === p.path ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dfe6e1] hover:border-[#1f6f54]'"
          >
            第 {{ p.page || pi + 1 }} 页
          </button>
        </div>

        <!-- 缩放控制 -->
        <div class="flex flex-wrap items-center gap-1 pr-2 border-r border-[#dfe6e1]">
          <span class="text-[#607268] font-semibold mr-0.5">🔍 视图：</span>
          <button
            type="button"
            @click="setZoom('fit')"
            class="px-2 py-1 rounded-lg border cursor-pointer transition text-[11px] font-semibold"
            :class="zoomMode === 'fit' ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dfe6e1] hover:border-[#1f6f54]'"
          >
            整页总览
          </button>
          <button
            v-for="z in [100, 140, 180]"
            :key="z"
            type="button"
            @click="setZoom(z)"
            class="px-2 py-1 rounded-lg border cursor-pointer transition text-[11px] font-semibold"
            :class="zoomMode === z ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dfe6e1] hover:border-[#1f6f54]'"
          >
            {{ z === 100 ? '高清铺宽' : `${(z / 100).toFixed(1)}×` }}
          </button>
          <button type="button" @click="zoomStep(-1)" class="w-6 h-6 rounded border border-[#dfe6e1] bg-white hover:border-[#1f6f54] font-bold cursor-pointer" title="缩小">−</button>
          <button type="button" @click="zoomStep(1)" class="w-6 h-6 rounded border border-[#dfe6e1] bg-white hover:border-[#1f6f54] font-bold cursor-pointer" title="放大">+</button>
          <button
            type="button"
            @click="scrollToBoxCenter"
            class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[11px] font-semibold text-[#1f6f54] cursor-pointer"
            title="滚动定位到当前选框位置"
          >
            🎯 定位到框
          </button>
        </div>

        <!-- 四向快捷扩框 -->
        <div class="flex flex-wrap items-center gap-1 ml-auto text-[11px]">
          <button type="button" @click="nudgeTopUp" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] cursor-pointer font-semibold">
            ↑ 上扩
          </button>
          <button type="button" @click="nudgeBottomDown" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] cursor-pointer font-semibold">
            ↓ 下扩
          </button>
          <button type="button" @click="nudgeLeft" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] cursor-pointer font-semibold">
            ← 左扩
          </button>
          <button type="button" @click="nudgeRight" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] cursor-pointer font-semibold">
            → 右扩
          </button>
          <button type="button" @click="fullWidth" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] cursor-pointer font-semibold text-[#1f6f54]">
            ↔ 横向全宽
          </button>
        </div>
      </div>

      <!-- 主体：左 65% 超大高清原卷画布 + 右 35% 放大实时预览 -->
      <div class="flex-1 min-h-0 p-3 sm:p-4 grid lg:grid-cols-[1.85fr_1fr] gap-4 overflow-hidden">
        <!-- 左侧高清原卷画布（铺满垂直高度，滚轮流畅上下翻看） -->
        <div
          ref="scrollWrapRef"
          @wheel="onWheelZoom"
          class="rounded-xl border border-[#cbd5e1] bg-[#1e293b] p-3 overflow-auto h-full min-h-[320px] flex"
          :class="zoomMode === 'fit' ? 'items-center justify-center' : 'items-start justify-start'"
        >
          <div
            v-if="curPageObj?.url"
            ref="stageRef"
            class="relative inline-block select-none touch-none overflow-hidden cursor-crosshair shrink-0"
            :class="zoomMode === 'fit' ? 'max-w-full max-h-full' : ''"
            :style="stageWrapStyle"
            @pointerdown="startDrag('draw', $event)"
          >
            <img
              :src="curPageObj.url"
              draggable="false"
              @load="onImgLoad"
              class="block pointer-events-none"
              :class="zoomMode === 'fit' ? 'max-w-full max-h-[calc(94vh-195px)] w-auto h-auto' : 'w-full h-auto'"
              alt="整页试卷原图"
            />
            <!-- 选中裁切框（半透明外罩 + 精致外挂手柄，绝不遮挡题干文字！） -->
            <div
              class="absolute border-2 border-[#10b981] cursor-move"
              :style="{ ...boxStyle, boxShadow: '0 0 0 9999px rgba(15, 23, 42, 0.42)' }"
              @pointerdown="startDrag('move', $event)"
            >
              <!-- 4 个角缩放圆点（挂在外角） -->
              <span @pointerdown="startDrag('nw', $event)" class="absolute -left-2 -top-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nwse-resize shadow"></span>
              <span @pointerdown="startDrag('ne', $event)" class="absolute -right-2 -top-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nesw-resize shadow"></span>
              <span @pointerdown="startDrag('sw', $event)" class="absolute -left-2 -bottom-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nesw-resize shadow"></span>
              <span @pointerdown="startDrag('se', $event)" class="absolute -right-2 -bottom-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nwse-resize shadow"></span>
              <!-- 4 条边纤细外挂抓手（贴在框线外侧，不遮挡一行文字，同时保留大热区好拖拽） -->
              <span @pointerdown="startDrag('n', $event)" class="absolute left-1/2 -translate-x-1/2 -top-2.5 w-14 h-4 flex items-center justify-center cursor-ns-resize">
                <span class="w-10 h-1.5 rounded-full bg-[#10b981] border border-white shadow-xs"></span>
              </span>
              <span @pointerdown="startDrag('s', $event)" class="absolute left-1/2 -translate-x-1/2 -bottom-2.5 w-14 h-4 flex items-center justify-center cursor-ns-resize">
                <span class="w-10 h-1.5 rounded-full bg-[#10b981] border border-white shadow-xs"></span>
              </span>
              <span @pointerdown="startDrag('w', $event)" class="absolute top-1/2 -translate-y-1/2 -left-2.5 w-4 h-12 flex items-center justify-center cursor-ew-resize">
                <span class="w-1.5 h-8 rounded-full bg-[#10b981] border border-white shadow-xs"></span>
              </span>
              <span @pointerdown="startDrag('e', $event)" class="absolute top-1/2 -translate-y-1/2 -right-2.5 w-4 h-12 flex items-center justify-center cursor-ew-resize">
                <span class="w-1.5 h-8 rounded-full bg-[#10b981] border border-white shadow-xs"></span>
              </span>
            </div>
          </div>
          <div v-else class="m-auto py-12 text-xs text-white/80">未找到原卷整页照片</div>
        </div>

        <!-- 右侧高清实时裁剪预览 -->
        <div class="flex flex-col gap-3 min-h-0 overflow-y-auto">
          <div class="rounded-xl border border-[#dfe6e1] bg-[#f9faf9] p-3.5 space-y-2.5 flex flex-col flex-1 min-h-0">
            <div class="flex items-center justify-between text-xs shrink-0">
              <b class="text-[#1f6f54] text-sm">📷 实时裁剪高清预览</b>
              <span class="font-mono text-[11px] text-[#607268]">
                Y: {{ Math.round(curBox.y * 100) }}% ~ {{ Math.round((curBox.y + curBox.h) * 100) }}%
              </span>
            </div>
            <div class="flex-1 min-h-[220px] max-h-[62vh] overflow-auto flex items-center justify-center rounded-xl bg-white border border-[#dfe6e1] p-2.5 shadow-inner">
              <CropThumb :src="curPageObj?.url || ''" :box="curBox" :max-width="960" :max-height="560" fill-width />
            </div>
            <div class="text-xs text-[#475569] leading-relaxed bg-white rounded-lg border border-[#e6ece8] p-2.5 shrink-0">
              ✅ 核对右侧放大图已完整包含<b>印刷题号、全部题干与配图</b>，且未把上下相邻题框进来，点右下角保存即可。
            </div>
          </div>

          <div v-if="errMsg" class="p-2.5 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs shrink-0">
            ⚠️ {{ errMsg }}
          </div>
        </div>
      </div>

      <!-- 底部确认栏 -->
      <div class="px-5 py-3 border-t border-[#e6ece8] flex items-center justify-between gap-2 bg-[#f9faf9] shrink-0">
        <span class="hidden sm:inline text-xs text-[#607268]">
          💡 小技巧：框外任意处直接拖动可 1 秒重画新框；按住 <kbd class="px-1.5 py-0.5 rounded bg-white border border-[#dfe6e1] font-mono text-[10px]">Ctrl</kbd> + 滚轮可继续放大看清小字
        </span>
        <div class="flex items-center gap-2 ml-auto">
          <button type="button" @click="emit('close')" class="px-4 py-2 rounded-xl border border-[#dfe6e1] bg-white text-xs font-semibold cursor-pointer">
            取消
          </button>
          <button
            type="button"
            @click="confirmCrop"
            :disabled="saving || !curPageObj?.url"
            class="px-6 py-2.5 rounded-xl bg-[#1f6f54] text-white text-xs sm:text-sm font-bold hover:opacity-95 disabled:opacity-45 cursor-pointer shadow-xs"
          >
            {{ saving ? '重新裁剪保存中…' : '✓ 确认使用此框' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
