<script setup>
import { ref, computed, watch } from 'vue'
import QRCode from 'qrcode'
import { api } from '../api'

const props = defineProps({
  open: Boolean,
  studentId: { type: Number, default: 1 },
  subject: { type: String, default: '数学' },
  cloudMode: { type: Boolean, default: false },
})
const emit = defineEmits(['close'])

const mode = ref('tablet') // 'tablet' 平板大屏复习 | 'snap' 手机直拍传卷
const lanIps = ref([])
const selectedIp = ref('')
const cloudOrigin = ref('')
const cloudQrToken = ref('')
const detectedCloudMode = ref(false)
const qrDataUrl = ref('')
const loading = ref(false)
const copyTip = ref('')

const isCloud = computed(() => props.cloudMode || detectedCloudMode.value)

const port = computed(() => {
  if (typeof window !== 'undefined' && window.location.port) return window.location.port
  return '8000'
})

const targetUrl = computed(() => {
  const subQ = `&subject=${encodeURIComponent(props.subject || '数学')}`
  if (isCloud.value && typeof window !== 'undefined') {
    const origin = cloudOrigin.value || window.location.origin
    const qtQ = cloudQrToken.value ? `&qt=${encodeURIComponent(cloudQrToken.value)}` : ''
    if (mode.value === 'snap') {
      return `${origin}/?snap=1&student=${props.studentId}${subQ}${qtQ}`
    }
    return `${origin}/?student=${props.studentId}${subQ}${qtQ}`
  }
  const host = selectedIp.value || '127.0.0.1'
  if (mode.value === 'snap') {
    return `http://${host}:${port.value}/?snap=1&student=${props.studentId}${subQ}`
  }
  return `http://${host}:${port.value}/?student=${props.studentId}${subQ}`
})

const displayUrl = computed(() => {
  const subQ = `&subject=${encodeURIComponent(props.subject || '数学')}`
  if (isCloud.value && typeof window !== 'undefined') {
    const origin = cloudOrigin.value || window.location.origin
    return mode.value === 'snap'
      ? `${origin}/?snap=1&student=${props.studentId}${subQ}`
      : `${origin}/?student=${props.studentId}${subQ}`
  }
  return targetUrl.value
})

async function renderQr() {
  if (!isCloud.value && !selectedIp.value) {
    qrDataUrl.value = ''
    return
  }
  try {
    qrDataUrl.value = await QRCode.toDataURL(targetUrl.value, {
      width: 224,
      margin: 1,
      color: { dark: '#14261e', light: '#ffffff' },
    })
  } catch {
    qrDataUrl.value = ''
  }
}

async function initLan() {
  loading.value = true
  try {
    const pNum = parseInt(port.value, 10) || 8000
    const info = await api.getLanInfo(props.studentId, pNum)
    if (info.cloud_mode || props.cloudMode) {
      detectedCloudMode.value = true
      cloudOrigin.value = info.public_origin || (typeof window !== 'undefined' ? window.location.origin : 'https://app.learnbox.cc')
      cloudQrToken.value = info.qr_token || ''
      lanIps.value = []
      selectedIp.value = ''
      await renderQr()
      return
    }
    lanIps.value = info.all_ips || (info.lan_ip ? [info.lan_ip] : [])
    const prefer =
      lanIps.value.find((ip) => ip.startsWith('192.168.') || ip.startsWith('10.')) ||
      lanIps.value[0] ||
      '127.0.0.1'
    selectedIp.value = prefer
    await renderQr()
  } catch {
    if (props.cloudMode) {
      cloudOrigin.value = typeof window !== 'undefined' ? window.location.origin : 'https://app.learnbox.cc'
      await renderQr()
    } else {
      selectedIp.value = '127.0.0.1'
      lanIps.value = ['127.0.0.1']
      await renderQr()
    }
  } finally {
    loading.value = false
  }
}

async function copyUrl() {
  try {
    await navigator.clipboard.writeText(targetUrl.value)
    copyTip.value = '已复制 ✓'
    setTimeout(() => (copyTip.value = ''), 1800)
  } catch {
    window.prompt('复制下方局域网地址到平板浏览器打开：', targetUrl.value)
  }
}

watch(
  () => props.open,
  (v) => {
    if (v) {
      copyTip.value = ''
      initLan()
    }
  },
)

watch([mode, selectedIp, () => props.subject, () => props.studentId], () => {
  if (props.open) renderQr()
})
</script>

<template>
  <div
    v-if="open"
    class="no-print fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-xs"
    @click.self="emit('close')"
  >
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-full max-w-2xl max-h-[92vh] flex flex-col overflow-hidden">
      <!-- 弹窗头 -->
      <div class="px-5 py-4 border-b border-[#e6ece8] flex items-center justify-between shrink-0">
        <div>
          <div class="font-bold text-base text-[#17261f] flex items-center gap-2">
            <span>{{ isCloud ? '📱 平板 / 手机扫码直连云端' : '📱 平板 / 手机同 Wi-Fi 连屏' }}</span>
            <span class="text-[11px] px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
              {{ isCloud ? '10 分钟免重输激活码 · 不限网络' : '免安装 · 不占激活名额' }}
            </span>
          </div>
          <div class="text-xs text-[#607268] mt-0.5">
            {{ isCloud
              ? '手机或 iPad 微信/相机扫一下即可免输激活码直接进入同家庭空间（4G/5G/任意 Wi-Fi 均可）'
              : '电脑开着 LearnBox，孩子拿 iPad / 安卓平板扫一下即可大屏看精讲、拖几何动图、刷错题（数据全存电脑本地）' }}
          </div>
        </div>
        <button
          type="button"
          @click="emit('close')"
          class="w-9 h-9 rounded-lg hover:bg-[#e8f3ee] text-xl cursor-pointer flex items-center justify-center shrink-0"
          aria-label="关闭"
        >
          ×
        </button>
      </div>

      <!-- 主体 -->
      <div class="p-5 overflow-y-auto flex-1 min-h-0 space-y-4 text-xs">
        <!-- 模式切换 -->
        <div class="inline-flex p-1 rounded-xl border border-[#dfe6e1] bg-[#f4f7f6] gap-1">
          <button
            type="button"
            @click="mode = 'tablet'"
            class="px-3.5 py-1.5 rounded-lg font-bold transition cursor-pointer"
            :class="mode === 'tablet' ? 'bg-white text-[#1f6f54] shadow-xs ring-1 ring-[#1f6f54]/20' : 'text-[#55675e] hover:text-[#17261f]'"
          >
            📱 平板 / iPad 大屏完整复习
          </button>
          <button
            type="button"
            @click="mode = 'snap'"
            class="px-3.5 py-1.5 rounded-lg font-bold transition cursor-pointer"
            :class="mode === 'snap' ? 'bg-white text-[#1f6f54] shadow-xs ring-1 ring-[#1f6f54]/20' : 'text-[#55675e] hover:text-[#17261f]'"
          >
            📷 手机快速拍卷直传
          </button>
        </div>

        <div class="grid sm:grid-cols-[240px_1fr] gap-5 items-start">
          <!-- 左侧二维码区 -->
          <div class="p-4 rounded-2xl border border-[#dfe6e1] bg-[#fafcf9] flex flex-col items-center gap-3">
            <div class="w-52 h-52 rounded-xl bg-white border border-[#e6ece8] flex items-center justify-center p-2 shadow-xs">
              <img v-if="qrDataUrl" :src="qrDataUrl" alt="局域网连屏二维码" class="w-full h-full object-contain" />
              <span v-else class="text-[#607268]">{{ loading ? '正在生成二维码…' : '暂无局域网 IP' }}</span>
            </div>
            <div class="w-full space-y-1.5">
              <div class="text-[11px] text-[#607268] text-center">
                {{ mode === 'tablet' ? `扫码直接进入「八上${subject}」完整工作台` : `扫码直接打开「八上${subject}」拍卷上传` }}
              </div>
              <div class="flex items-center gap-1.5">
                <input
                  :value="displayUrl"
                  readonly
                  class="flex-1 min-w-0 px-2 py-1.5 rounded-lg border border-[#dfe6e1] bg-white font-mono text-[10.5px] text-[#17261f]"
                />
                <button
                  type="button"
                  @click="copyUrl"
                  class="px-2.5 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer shrink-0"
                >
                  {{ copyTip || '复制' }}
                </button>
              </div>
              <!-- 多网卡切换 -->
              <div v-if="lanIps.length > 1" class="pt-1 flex flex-wrap items-center gap-1 justify-center">
                <span class="text-[10px] text-[#607268]">切换网卡：</span>
                <button
                  v-for="ip in lanIps"
                  :key="ip"
                  type="button"
                  @click="selectedIp = ip"
                  class="px-1.5 py-0.5 rounded font-mono text-[10px] border cursor-pointer"
                  :class="selectedIp === ip ? 'bg-[#1f6f54] text-white border-[#1f6f54]' : 'bg-white border-[#dfe6e1] text-[#55675e]'"
                >
                  {{ ip }}
                </button>
              </div>
            </div>
          </div>

          <!-- 右侧：全屏 PWA 添加到主屏幕 + 防火墙放行指引 -->
          <div class="space-y-3">
            <div class="p-3.5 rounded-xl bg-[#eef6f2] border border-[#cde3d7] space-y-1.5">
              <div class="font-bold text-[#14533c] text-xs">✨ 推荐：2 步把平板变成「全屏独立 App」（无地址栏防分心）</div>
              <div class="text-[#244236] leading-relaxed space-y-1">
                <div><b>• iPad / iPhone（Safari）：</b>扫码打开后，点右上角 <b>分享图标 ⎙</b> → 选 <b>「添加到主屏幕」</b> → 以后直接点桌面绿色 <b>学径LearnBox</b> 图标全屏进入！</div>
                <div><b>• 安卓平板（Chrome / Edge / 华为浏览器）：</b>点右上角 <b>⋮ 菜单</b> → 选 <b>「添加到主屏幕 / 安装应用」</b>。</div>
              </div>
            </div>

            <div class="p-3.5 rounded-xl bg-white border border-[#dfe6e1] space-y-1.5">
              <div class="font-bold text-[#17261f] text-xs">✋ 平板专属手势与触控</div>
              <ul class="list-disc pl-4 text-[#475569] space-y-1 leading-relaxed">
                <li><b>手绘真卷翻页</b>：直接在真卷上<b>左右滑动手指</b>即可像翻纸质卷一样翻页；</li>
                <li><b>动图与实验</b>：几何动点、物理光学反射、化学实验装置均支持直接手指拖动；</li>
                <li><b>自动腾出大屏</b>：iPad 竖屏/横屏打开时自动折叠左侧栏，把最大视野留给题目。</li>
              </ul>
            </div>

            <div v-if="!isCloud" class="p-3 rounded-xl bg-amber-50/75 border border-amber-200/80 text-amber-950 space-y-1">
              <div class="font-bold text-xs">🛡️ 平板扫不开 / 提示「服务器已停止响应」怎么办？</div>
              <div class="leading-relaxed text-[11.5px]">
                1. <b>改 Wi-Fi 为专用网络（最常见）</b>：电脑打开「设置 → 网络和 Internet → WLAN → 点正在连的 Wi-Fi 名称」，把网络类型从「公用网络」改成<b>「专用网络」</b>，改完平板刷新即可；<br />
                2. <b>确认同一家庭 Wi-Fi</b>：不要连访客网络，也不要在平板/电脑开拦截局域网的全局 VPN；如装有 360 卫士/火绒可把 <code>LearnBox.exe</code> 加入信任区。
              </div>
            </div>
            <div v-else class="p-3 rounded-xl bg-emerald-50/75 border border-emerald-200/80 text-emerald-950 space-y-1">
              <div class="font-bold text-xs">☁️ 云端独立家庭空间 · 扫码免重登</div>
              <div class="leading-relaxed text-[11.5px]">
                无需开电脑、不限同一 Wi-Fi：另一台平板或手机 10 分钟内扫码即可<b>自动免输激活码</b>进入同一家庭空间并记住 30 天，多设备实时同步错题与进度。
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
