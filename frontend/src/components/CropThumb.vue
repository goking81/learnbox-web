<script setup>
/**
 * 轻量实时裁剪缩略图（纯 Canvas，复用了浏览器已缓存的原卷图，支持 Retina/高分屏清晰渲染）
 */
import { ref, watch, onMounted } from 'vue'

const props = defineProps({
  src: { type: String, default: '' },
  box: { type: Object, default: () => ({ x: 0.02, y: 0.05, w: 0.96, h: 0.25 }) },
  maxWidth: { type: Number, default: 640 },
  maxHeight: { type: Number, default: 200 },
  fillWidth: { type: Boolean, default: false },
})

const canvasRef = ref(null)
const loadedImg = ref(null)
const hasError = ref(false)

function draw() {
  const cv = canvasRef.value
  const img = loadedImg.value
  if (!cv || !img || !img.naturalWidth || !img.naturalHeight) return

  const W = img.naturalWidth
  const H = img.naturalHeight
  const bx = Math.max(0, Math.min(0.98, Number(props.box?.x ?? 0)))
  const by = Math.max(0, Math.min(0.98, Number(props.box?.y ?? 0)))
  const bw = Math.max(0.02, Math.min(1 - bx, Number(props.box?.w ?? 1)))
  const bh = Math.max(0.02, Math.min(1 - by, Number(props.box?.h ?? 0.25)))

  const sx = Math.round(bx * W)
  const sy = Math.round(by * H)
  const sw = Math.max(4, Math.round(bw * W))
  const sh = Math.max(4, Math.round(bh * H))

  const scale = Math.min(props.maxWidth / sw, props.maxHeight / sh, 2.0)
  const dw = Math.max(24, Math.round(sw * scale))
  const dh = Math.max(20, Math.round(sh * scale))

  cv.width = dw
  cv.height = dh
  const ctx = cv.getContext('2d')
  ctx.imageSmoothingEnabled = true
  ctx.imageSmoothingQuality = 'high'
  ctx.clearRect(0, 0, dw, dh)
  ctx.drawImage(img, sx, sy, sw, sh, 0, 0, dw, dh)
}

function loadImage(url) {
  hasError.value = false
  if (!url) {
    loadedImg.value = null
    return
  }
  const img = new Image()
  img.onload = () => {
    loadedImg.value = img
    draw()
  }
  img.onerror = () => {
    hasError.value = true
  }
  img.src = url
}

watch(() => props.src, (u) => loadImage(u), { immediate: true })
watch(() => [props.box?.x, props.box?.y, props.box?.w, props.box?.h, props.maxWidth, props.maxHeight], draw)
onMounted(() => {
  if (loadedImg.value) draw()
})
</script>

<template>
  <div class="inline-flex items-center justify-center max-w-full overflow-hidden" :class="fillWidth ? 'w-full' : ''">
    <canvas
      v-if="src && !hasError"
      ref="canvasRef"
      class="h-auto block rounded-lg border border-[#e6ece8] bg-white"
      :class="fillWidth ? 'w-full max-w-full' : 'max-w-full'"
    />
    <div v-else class="text-[11px] text-[#607268] py-4 px-3">暂无原图预览</div>
  </div>
</template>
