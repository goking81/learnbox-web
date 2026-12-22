<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import { api } from '../api'

const props = defineProps({
  open: Boolean,
  info: Object, // check_remote_updates() 返回结构
})
const emit = defineEmits(['close', 'dismiss', 'reloaded'])

const st = ref({
  phase: 'idle',
  mode: '',
  progress: 0,
  downloaded_bytes: 0,
  total_bytes: 0,
  message: '',
  error: '',
})
const applying = ref(false)
let pollTimer = null

const hasAppUpdate = computed(() => !!props.info?.app_update_available)
const packOnlyUpdates = computed(() =>
  !hasAppUpdate.value
    ? (props.info?.pack_updates || []).filter((p) => p.url && p.url.endsWith('.db'))
    : [],
)
const sizeMbText = computed(() => {
  const b = props.info?.app_size_bytes || 0
  return b > 0 ? `约 ${(b / (1024 * 1024)).toFixed(1)} MB` : '约 29 MB'
})
const isBusy = computed(() => ['downloading', 'verifying', 'extracting', 'applying'].includes(st.value.phase))

function stopPoll() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

function startPoll() {
  stopPoll()
  pollTimer = setInterval(async () => {
    try {
      const res = await api.getUpdateStatus()
      st.value = res
      if (['ready', 'done', 'error', 'idle'].includes(res.phase)) {
        stopPoll()
        if (res.phase === 'ready' && res.mode === 'app' && props.info?.is_desktop) {
          await triggerApply()
        } else if (res.phase === 'done' && res.mode === 'pack') {
          emit('reloaded')
        }
      }
    } catch {
      // 若应用正在重启退出阶段，轮询断连属正常现象
      if (st.value.phase === 'applying') stopPoll()
    }
  }, 400)
}

async function startAppUpgrade() {
  if (!props.info?.app_download_url) return
  try {
    st.value = await api.startUpdateDownload({
      mode: 'app',
      download_url: props.info.app_download_url,
      target_version: props.info.latest_app_version || '',
      expected_sha256: props.info.app_sha256 || '',
    })
    startPoll()
  } catch (err) {
    st.value = { ...st.value, phase: 'error', error: err.message, message: err.message }
  }
}

async function startPackHotUpgrade(pk) {
  try {
    st.value = await api.startUpdateDownload({
      mode: 'pack',
      pack_id: pk.pack_id,
      download_url: pk.url,
      target_version: pk.latest_version || '',
      expected_sha256: pk.sha256 || '',
    })
    startPoll()
  } catch (err) {
    st.value = { ...st.value, phase: 'error', error: err.message, message: err.message }
  }
}

async function triggerApply() {
  if (applying.value) return
  applying.value = true
  try {
    const res = await api.applyStagedUpdate()
    st.value = {
      ...st.value,
      phase: 'applying',
      progress: 100,
      message: res.message || '正在安全关闭旧版并原地升级，几秒后将自动重启新版 LearnBox…',
    }
  } catch (err) {
    st.value = { ...st.value, phase: 'error', error: err.message, message: err.message }
  } finally {
    applying.value = false
  }
}

watch(
  () => props.open,
  (isOpen) => {
    if (!isOpen) {
      stopPoll()
      if (!isBusy.value) {
        st.value = { phase: 'idle', mode: '', progress: 0, downloaded_bytes: 0, total_bytes: 0, message: '', error: '' }
      }
    }
  },
)

onUnmounted(stopPoll)
</script>

<template>
  <div
    v-if="open && info"
    class="no-print fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/55 backdrop-blur-xs"
    @click.self="!isBusy && emit('close')"
  >
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden">
      <!-- 顶栏 -->
      <div class="px-5 py-4 border-b border-[#e6ece8] flex items-center justify-between bg-[#f4faf7]">
        <div class="flex items-center gap-2.5">
          <span class="w-8 h-8 rounded-xl bg-[#1f6f54] text-white flex items-center justify-center text-base">🚀</span>
          <div>
            <div class="font-bold text-sm text-[#17261f]">
              {{ hasAppUpdate ? `发现新版本 v${info.latest_app_version}` : '发现学科资料包热更新' }}
            </div>
            <div class="text-[11px] text-[#607268]">
              当前版本 v{{ info.app_version }} → 最新版本 v{{ info.latest_app_version }} · {{ sizeMbText }}
            </div>
          </div>
        </div>
        <button v-if="!isBusy" @click="emit('close')" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer">×</button>
      </div>

      <div class="p-5 space-y-4 text-xs">
        <!-- 更新内容清单 -->
        <div v-if="info.app_changelog?.length" class="p-3.5 rounded-xl bg-[#f9faf9] border border-[#e6ece8] space-y-1.5">
          <div class="font-bold text-[#17261f]">✨ 本次更新亮点：</div>
          <ul class="list-disc pl-4 space-y-1 text-[#334155] leading-relaxed">
            <li v-for="(line, i) in info.app_changelog" :key="i">{{ line }}</li>
          </ul>
        </div>

        <!-- 数据安全承诺 -->
        <div class="p-3 rounded-xl bg-emerald-50/70 border border-emerald-200 text-emerald-900 leading-relaxed flex items-start gap-2">
          <span class="shrink-0">🛡️</span>
          <span>
            <b>原目录无损升级：</b>仅替换程序文件与题库，<b>绝不触碰 <code class="bg-white px-1 rounded">user_data/</code></b>，升级前自动备份数据库，孩子的错题、照片、进度与永久激活状态 100% 保留。
          </span>
        </div>

        <!-- 实时进度区 -->
        <div v-if="st.phase !== 'idle'" class="p-3.5 rounded-xl border space-y-2"
          :class="st.phase === 'error' ? 'bg-red-50 border-red-200 text-red-800' : st.phase === 'done' || st.phase === 'applying' ? 'bg-emerald-50 border-emerald-200 text-emerald-900' : 'bg-blue-50/60 border-blue-200 text-[#17261f]'"
        >
          <div class="flex items-center justify-between font-semibold">
            <span>{{ st.message }}</span>
            <span v-if="st.phase !== 'error'" class="font-mono">{{ st.progress }}%</span>
          </div>
          <div v-if="st.phase !== 'error'" class="w-full h-2.5 rounded-full bg-white/80 border border-[#dfe6e1] overflow-hidden">
            <div
              class="h-full bg-[#1f6f54] transition-all duration-300"
              :style="{ width: Math.max(3, st.progress) + '%' }"
            ></div>
          </div>
          <div v-if="st.phase === 'applying'" class="text-[11px] text-emerald-800">
            ⏳ 窗口即将自动关闭并在几秒后重新打开新版 LearnBox，请勿手动强关电脑。
          </div>
        </div>

        <!-- 轨道 1：仅题库热更新（无需重启） -->
        <div v-if="packOnlyUpdates.length" class="space-y-2">
          <div
            v-for="pk in packOnlyUpdates"
            :key="pk.pack_id"
            class="p-3 rounded-xl border border-[#dfe6e1] bg-white flex flex-wrap items-center justify-between gap-2"
          >
            <div>
              <div class="font-bold text-[#17261f]">{{ pk.title }}（v{{ pk.current_version }} → v{{ pk.latest_version }}）</div>
              <div class="text-[11px] text-[#607268]">{{ pk.notes }}</div>
            </div>
            <button
              @click="startPackHotUpgrade(pk)"
              :disabled="isBusy"
              class="px-3.5 py-2 rounded-xl bg-[#1f6f54] text-white font-semibold hover:opacity-95 disabled:opacity-50 cursor-pointer"
            >
              ⚡ 秒级热更新（免重启）
            </button>
          </div>
        </div>

        <!-- 轨道 2：主程序一键原地升级操作条 -->
        <div v-if="hasAppUpdate" class="space-y-2.5 pt-1">
          <div class="flex flex-wrap items-center gap-2">
            <button
              v-if="info.is_desktop && st.phase !== 'ready'"
              @click="startAppUpgrade"
              :disabled="isBusy"
              class="flex-1 py-2.5 px-4 rounded-xl bg-[#1f6f54] text-white font-bold text-xs shadow-sm hover:opacity-95 disabled:opacity-50 cursor-pointer"
            >
              {{ isBusy ? '正在升级处理中…' : (st.phase === 'error' ? '🔄 重新一键升级并重启' : '🚀 一键自动升级并重启') }}
            </button>
            <button
              v-else-if="info.is_desktop && st.phase === 'ready'"
              @click="triggerApply"
              :disabled="applying"
              class="flex-1 py-2.5 px-4 rounded-xl bg-emerald-600 text-white font-bold text-xs shadow-sm hover:bg-emerald-700 cursor-pointer"
            >
              ✅ 校验通过 · 立即替换并重启
            </button>
            <a
              v-if="info.app_download_url"
              :href="info.app_download_url"
              download
              class="px-3.5 py-2.5 rounded-xl border border-[#dfe6e1] bg-white text-[#17261f] hover:border-[#1f6f54] font-semibold text-center transition"
              :class="!info.is_desktop ? 'flex-1 bg-[#1f6f54]! text-white! border-[#1f6f54]!' : ''"
            >
              ⬇ 手动下载绿色包
            </a>
          </div>

          <div class="flex items-center justify-between text-[11px] text-[#607268]">
            <span>如遇杀软拦截自替换，点右侧手动下载后解压覆盖（保留 user_data/）即可</span>
            <button
              v-if="!isBusy"
              @click="emit('dismiss', info.latest_app_version)"
              class="text-[#607268] hover:text-[#17261f] underline cursor-pointer shrink-0 ml-2"
            >
              本次暂不提醒
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
