<script setup>
/**
 * 可视化整页试卷拖拽框选微调弹窗（鼠标 + 触屏通用，纯 Pointer Events，零第三方依赖）
 * 支持：
 * 1. 框外任意位置按下拖拽 -> 1 秒重画新框
 * 2. 框内拖拽 -> 平移选框
 * 3. 拖拽 8 个边角手柄 -> 精细缩放
 * 4. 快捷一键按钮：上扩半行 / 下扩半行 / 横向全宽
 * 5. 多页试卷随时切换原卷页 + 右侧实时裁剪结果预览
 */
import { ref, computed, watch, onUnmounted } from 'vue'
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

watch(
  () => [props.open, props.activePagePath, props.box, props.pages],
  () => {
    if (!props.open) return
    curBox.value = clampBox(props.box)
    if (props.activePagePath && props.pages?.some((p) => p.path === props.activePagePath)) {
      curPagePath.value = props.activePagePath
    } else if (props.pages?.length) {
      curPagePath.value = props.pages[0].path
    } else {
      curPagePath.value = props.activePagePath || ''
    }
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
  const ny = Math.max(0, b.y - 0.035)
  const nh = Math.min(1 - ny, b.h + (b.y - ny))
  curBox.value = clampBox({ ...b, y: ny, h: nh })
}

function nudgeBottomDown() {
  const b = curBox.value
  const nh = Math.min(1 - b.y, b.h + 0.035)
  curBox.value = clampBox({ ...b, h: nh })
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
</script>

<template>
  <div v-if="open" class="no-print fixed inset-0 z-[70] flex items-center justify-center p-3 sm:p-4 bg-black/65 backdrop-blur-xs" @click.self="emit('close')">
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-full max-w-5xl max-h-[92vh] flex flex-col overflow-hidden">
      <!-- 顶栏 -->
      <div class="px-5 py-3 border-b border-[#e6ece8] flex items-center justify-between gap-3">
        <div>
          <div class="font-bold text-sm text-[#17261f]">✂️ {{ title }}</div>
          <div class="text-[11px] text-[#607268]">操作提示：在图上<b>直接拖出新框</b>，或拖拽绿框移动、拉四角缩放（务必把印刷题号与题干全框进去）</div>
        </div>
        <button @click="emit('close')" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer shrink-0">×</button>
      </div>

      <!-- 主体：左大图框选 + 右实时裁图预览 -->
      <div class="p-4 overflow-y-auto flex-1 grid lg:grid-cols-[1.45fr_0.95fr] gap-4 items-start">
        <div class="space-y-2.5">
          <!-- 多页切换 + 快捷微调条 -->
          <div class="flex flex-wrap items-center gap-1.5 text-xs">
            <template v-if="pages.length > 1">
              <span class="text-[#607268] font-semibold">切换原卷页：</span>
              <button
                v-for="(p, pi) in pages"
                :key="p.path"
                type="button"
                @click="curPagePath = p.path"
                class="px-2.5 py-1 rounded-lg border cursor-pointer transition"
                :class="curPageObj?.path === p.path ? 'bg-[#1f6f54] text-white border-[#1f6f54] font-semibold' : 'bg-white border-[#dfe6e1] hover:border-[#1f6f54]'"
              >
                第 {{ p.page || pi + 1 }} 页
              </button>
            </template>
            <div class="flex flex-wrap gap-1.5 ml-auto text-[11px]">
              <button type="button" @click="nudgeTopUp" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] cursor-pointer">
                ↑ 上扩半行
              </button>
              <button type="button" @click="nudgeBottomDown" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] cursor-pointer">
                ↓ 下扩半行
              </button>
              <button type="button" @click="fullWidth" class="px-2 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] cursor-pointer">
                ↔ 横向全宽
              </button>
            </div>
          </div>

          <!-- 整页试卷交互区 -->
          <div class="rounded-xl border border-[#cbd5e1] bg-[#1e293b] p-2 flex justify-center overflow-auto max-h-[64vh]">
            <div
              v-if="curPageObj?.url"
              ref="stageRef"
              class="relative inline-block select-none touch-none overflow-hidden cursor-crosshair max-w-full"
              @pointerdown="startDrag('draw', $event)"
            >
              <img
                :src="curPageObj.url"
                draggable="false"
                class="block max-w-full max-h-[60vh] w-auto h-auto pointer-events-none"
                alt="整页试卷原图"
              />
              <!-- 选中裁切框（外侧用大阴影做半透明遮罩） -->
              <div
                class="absolute border-2 border-[#10b981] cursor-move"
                :style="{ ...boxStyle, boxShadow: '0 0 0 9999px rgba(15, 23, 42, 0.45)' }"
                @pointerdown="startDrag('move', $event)"
              >
                <!-- 三分辅助细线 -->
                <div class="absolute inset-0 pointer-events-none border border-white/50"></div>
                <!-- 8 个缩放手柄 -->
                <span @pointerdown="startDrag('nw', $event)" class="absolute -left-2 -top-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nwse-resize shadow"></span>
                <span @pointerdown="startDrag('ne', $event)" class="absolute -right-2 -top-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nesw-resize shadow"></span>
                <span @pointerdown="startDrag('sw', $event)" class="absolute -left-2 -bottom-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nesw-resize shadow"></span>
                <span @pointerdown="startDrag('se', $event)" class="absolute -right-2 -bottom-2 w-4 h-4 rounded-full bg-white border-2 border-[#10b981] cursor-nwse-resize shadow"></span>
                <span @pointerdown="startDrag('n', $event)" class="absolute left-1/2 -translate-x-1/2 -top-1.5 w-8 h-3 rounded-full bg-[#10b981] border border-white cursor-ns-resize"></span>
                <span @pointerdown="startDrag('s', $event)" class="absolute left-1/2 -translate-x-1/2 -bottom-1.5 w-8 h-3 rounded-full bg-[#10b981] border border-white cursor-ns-resize"></span>
                <span @pointerdown="startDrag('w', $event)" class="absolute top-1/2 -translate-y-1/2 -left-1.5 w-3 h-8 rounded-full bg-[#10b981] border border-white cursor-ew-resize"></span>
                <span @pointerdown="startDrag('e', $event)" class="absolute top-1/2 -translate-y-1/2 -right-1.5 w-3 h-8 rounded-full bg-[#10b981] border border-white cursor-ew-resize"></span>
              </div>
            </div>
            <div v-else class="py-12 text-xs text-white/80">未找到原卷整页照片</div>
          </div>
        </div>

        <!-- 右侧实时裁剪效果预览 -->
        <div class="space-y-3">
          <div class="rounded-xl border border-[#dfe6e1] bg-[#f9faf9] p-3.5 space-y-2.5">
            <div class="flex items-center justify-between text-xs">
              <b class="text-[#1f6f54]">实时裁剪效果预览</b>
              <span class="font-mono text-[10.5px] text-[#607268]">
                Y: {{ Math.round(curBox.y * 100) }}% ~ {{ Math.round((curBox.y + curBox.h) * 100) }}%
              </span>
            </div>
            <div class="min-h-[140px] flex items-center justify-center rounded-xl bg-white border border-[#e6ece8] p-2">
              <CropThumb :src="curPageObj?.url || ''" :box="curBox" :max-width="560" :max-height="320" />
            </div>
            <div class="text-[11px] text-[#607268] leading-relaxed">
              确认预览里已完整包含<b>题号、印刷题干与对应配图</b>，且未把下一道题框进来，即可点击下方保存。
            </div>
          </div>

          <div v-if="errMsg" class="p-2.5 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs">
            ⚠️ {{ errMsg }}
          </div>
        </div>
      </div>

      <!-- 底部确认栏 -->
      <div class="px-5 py-3 border-t border-[#e6ece8] flex items-center justify-end gap-2 bg-[#f9faf9]">
        <button type="button" @click="emit('close')" class="px-4 py-2 rounded-xl border border-[#dfe6e1] bg-white text-xs cursor-pointer">
          取消
        </button>
        <button
          type="button"
          @click="confirmCrop"
          :disabled="saving || !curPageObj?.url"
          class="px-5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:opacity-95 disabled:opacity-45 cursor-pointer"
        >
          {{ saving ? '重新裁剪保存中…' : '✓ 确认使用此框' }}
        </button>
      </div>
    </div>
  </div>
</template>
