<script setup>
import { ref, computed, watch } from 'vue'
import { api } from '../api'

const props = defineProps({
  open: Boolean,
  license: Object,
  installedPacks: Object,
})
const emit = defineEmits(['close', 'updated', 'open-update'])

const codeInput = ref('')
const busy = ref(false)
const feedback = ref({ type: '', text: '' })
const copyTip = ref('')

// 热更新与离线资料包状态
const checkingUpd = ref(false)
const updateInfo = ref(null)
const importingPack = ref(false)
const packTip = ref({ type: '', text: '' })

const lic = computed(() => props.license || {})
const PACK_SORT_ORDER = ['pack_sh_8a_chinese', 'pack_sh_8a_math', 'pack_sh_8a_english', 'pack_sh_8a_physics', 'pack_sh_8a_chemistry']
const packsList = computed(() =>
  Object.entries(props.installedPacks || {})
    .map(([id, info]) => ({ id, ...info }))
    .sort((a, b) => {
      const ia = PACK_SORT_ORDER.indexOf(a.id)
      const ib = PACK_SORT_ORDER.indexOf(b.id)
      return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib)
    }),
)

watch(() => props.open, (v) => {
  if (v) {
    feedback.value = { type: '', text: '' }
    packTip.value = { type: '', text: '' }
  }
})

async function copyDeviceId() {
  const did = lic.value.device_id || ''
  if (!did) return
  try {
    await navigator.clipboard.writeText(did)
    copyTip.value = '已复制'
    setTimeout(() => (copyTip.value = ''), 1800)
  } catch {
    window.prompt('复制本机匿名设备码：', did)
  }
}

function normalizeCodeOrToken(raw) {
  const trimmed = String(raw || '').trim()
  if (!trimmed) return ''
  // LBX1. 离线签名凭证的 Base64 载荷区分大小写，保持原样
  if (trimmed.startsWith('LBX1.')) return trimmed
  let s = trimmed.replace(/[\uFF01-\uFF5E]/g, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0))
  s = s.replace(/\u3000/g, ' ').toUpperCase().replace(/[\s\u200B\uFEFF]+/g, '')
  s = s.replace(/[—–－−﹣_]/g, '-').replace(/-{2,}/g, '-').replace(/^-+|-+$/g, '')
  if (!s.includes('-') && /^LBX[0-9A-Z]{2}[0-9A-Z]{12}$/.test(s)) {
    s = `${s.slice(0, 5)}-${s.slice(5, 9)}-${s.slice(9, 13)}-${s.slice(13, 17)}`
  }
  return s
}

async function doActivate() {
  const val = normalizeCodeOrToken(codeInput.value)
  if (!val) {
    feedback.value = { type: 'err', text: '请先输入激活码（如 LBX8A-XXXX-XXXX-XXXX）或 LBX1 离线签名凭证。' }
    return
  }
  busy.value = true
  feedback.value = { type: '', text: '' }
  try {
    const res = await api.activateLicense(val)
    if (res.ok) {
      feedback.value = { type: 'ok', text: res.message || '激活成功，已解锁完整版！' }
      codeInput.value = ''
      emit('updated')
    } else {
      feedback.value = { type: 'err', text: res.message || '激活未通过，请检查激活码或凭证。' }
    }
  } catch (err) {
    feedback.value = { type: 'err', text: err.message }
  } finally {
    busy.value = false
  }
}

async function doRenew() {
  busy.value = true
  feedback.value = { type: '', text: '' }
  try {
    const res = await api.renewLicense()
    feedback.value = {
      type: res.ok ? 'ok' : 'err',
      text: res.message || (res.ok ? '已刷新 30 天离线凭证！' : '续期未成功'),
    }
    if (res.ok) emit('updated')
  } catch (err) {
    feedback.value = { type: 'err', text: err.message }
  } finally {
    busy.value = false
  }
}

async function doDeactivate() {
  if (!window.confirm('确认清除本机离线授权凭证？清除后将回到免费体验版（错题与做题记录完全保留，可随时重新输入激活码恢复）。')) {
    return
  }
  busy.value = true
  try {
    const res = await api.deactivateLicense()
    feedback.value = { type: 'ok', text: res.message || '已解除本机授权，数据完全保留。' }
    emit('updated')
  } catch (err) {
    feedback.value = { type: 'err', text: err.message }
  } finally {
    busy.value = false
  }
}

async function doCheckUpdate() {
  checkingUpd.value = true
  packTip.value = { type: '', text: '' }
  try {
    updateInfo.value = await api.checkUpdate()
    if (!updateInfo.value.online) {
      packTip.value = { type: 'err', text: updateInfo.value.message || '当前处于离线状态或暂未连接到更新源，本地资料包可正常离线使用。' }
    } else if (!updateInfo.value.app_update_available && !(updateInfo.value.pack_updates || []).length) {
      packTip.value = {
        type: 'ok',
        text: `✅ 当前客户端（v${updateInfo.value.app_version || lic.value.app_version || '1.1.2'}）与已安装学科资料包均为最新版本。`,
      }
    } else {
      const parts = []
      if (updateInfo.value.app_update_available) {
        parts.push(`发现新版本客户端 v${updateInfo.value.latest_app_version}`)
      }
      if ((updateInfo.value.pack_updates || []).length) {
        parts.push(`发现 ${updateInfo.value.pack_updates.length} 个学科资料包更新`)
      }
      packTip.value = { type: 'ok', text: `🚀 ${parts.join('，')}，请点击下方链接前往下载升级。` }
    }
  } catch (err) {
    packTip.value = { type: 'err', text: err.message }
  } finally {
    checkingUpd.value = false
  }
}

async function onImportPackFile(e) {
  const file = e.target.files?.[0]
  e.target.value = ''
  if (!file) return
  importingPack.value = true
  packTip.value = { type: '', text: '' }
  try {
    const fd = new FormData()
    fd.append('file', file)
    const res = await api.importPack(fd)
    packTip.value = {
      type: 'ok',
      text: `导入成功：${res.title || file.name}（${res.kp_count} 考点 / ${res.model_count} 模型 / ${res.question_count} 母题），已自动备份旧库，错题记录 100% 保留。`,
    }
    emit('updated')
  } catch (err) {
    packTip.value = { type: 'err', text: err.message }
  } finally {
    importingPack.value = false
  }
}
</script>

<template>
  <div v-if="open" class="no-print fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/55 backdrop-blur-xs" @click.self="emit('close')">
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] flex flex-col overflow-hidden">
      <!-- 弹窗头 -->
      <div class="px-5 py-4 border-b border-[#e6ece8] flex items-center justify-between shrink-0">
        <div>
          <div class="font-bold text-base flex items-center gap-2">
            <span>🔐 授权激活与学科包更新</span>
            <span
              class="text-[11px] px-2 py-0.5 rounded-full font-semibold"
              :class="lic.activated ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-amber-50 text-amber-800 border border-amber-200'"
            >
              {{ lic.activated ? (lic.mode === 'dev_unlock' ? '开发全解锁' : '已激活完整版') : (lic.mode === 'expired' ? '离线凭证待续签' : '免费体验版') }}
            </span>
          </div>
          <div class="text-xs text-[#607268] mt-0.5">按年级永久买断 · 一次激活反复学习 · 1 码支持 2 台电脑 · 支持连续 30 天纯离线（联网自动续签）</div>
        </div>
        <button @click="emit('close')" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer">×</button>
      </div>

      <div class="p-5 overflow-y-auto flex-1 min-h-0 space-y-5 text-xs">
        <!-- 1. 当前授权状态卡 -->
        <div
          class="p-4 rounded-xl border space-y-2.5"
          :class="lic.activated ? 'bg-emerald-50/50 border-emerald-200' : 'bg-[#f9faf9] border-[#dfe6e1]'"
        >
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="font-bold text-sm text-[#17261f]">
              {{ lic.activated ? '✅ 已解锁本学期完整学习工作台（永久买断有效）' : '🔓 当前处于免费体验模式' }}
            </div>
            <span class="font-mono text-[11px] text-[#607268]">版本 v{{ lic.app_version || '1.1.2' }}</span>
          </div>
          <p class="text-[#475569] leading-relaxed">{{ lic.message }}</p>

          <div class="grid sm:grid-cols-2 gap-2 pt-1">
            <div class="p-2.5 rounded-lg bg-white border border-[#e6ece8] flex items-center justify-between gap-2">
              <div class="min-w-0">
                <div class="text-[10px] text-[#607268]">本机匿名设备码（不采集硬件信息）</div>
                <div class="font-mono font-bold text-[#17261f] truncate">{{ lic.device_id || '加载中…' }}</div>
              </div>
              <button @click="copyDeviceId" class="px-2 py-1 rounded border border-[#dfe6e1] hover:border-[#1f6f54] shrink-0 cursor-pointer">
                {{ copyTip || '复制' }}
              </button>
            </div>

            <div class="p-2.5 rounded-lg bg-white border border-[#e6ece8]">
              <div class="text-[10px] text-[#607268]">授权有效期与离线缓冲</div>
              <div class="font-bold text-[#17261f]">
                <template v-if="lic.activated">
                  永久买断有效
                  <span v-if="lic.code_masked" class="font-mono font-normal text-[#607268] ml-1">({{ lic.code_masked }})</span>
                  <div class="text-[10px] font-normal text-[#607268] mt-0.5">
                    当前可纯离线使用 {{ lic.offline_days_left }} 天，联网自动免感续签
                  </div>
                </template>
                <template v-else>
                  免费体验不限时（4 必考 + 2 动图 + 3 次拍照）
                </template>
              </div>
            </div>
          </div>

          <div v-if="lic.activated && lic.mode === 'licensed'" class="flex flex-wrap gap-2 pt-1">
            <button
              @click="doRenew"
              :disabled="busy"
              class="px-3 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 disabled:opacity-50 cursor-pointer"
            >
              🔄 联网同步离线缓冲（续满 30 天）
            </button>
            <button
              @click="doDeactivate"
              :disabled="busy"
              class="px-3 py-1.5 rounded-lg border border-red-200 text-red-700 bg-white hover:bg-red-50 disabled:opacity-50 cursor-pointer"
            >
              解除本机激活
            </button>
          </div>
        </div>

        <!-- 2. 输入激活码 / 离线签名凭证 -->
        <div class="p-4 rounded-xl border border-[#dfe6e1] bg-white space-y-3">
          <div>
            <div class="font-bold text-sm text-[#17261f]">输入激活码或离线凭证解锁</div>
            <div class="text-[#607268] mt-0.5">
              支持标准激活码（<code class="px-1 py-0.5 rounded bg-[#f4f6f4]">LBX8A-XXXX-XXXX-XXXX</code>，不区分大小写，自动忽略空格与横杠）或离线签发凭证（<code class="px-1 py-0.5 rounded bg-[#f4f6f4]">LBX1.…</code>），Ed25519 本地验签通过立即全解锁。
            </div>
          </div>

          <textarea
            v-model="codeInput"
            rows="2"
            placeholder="在此粘贴激活码，或粘贴 LBX1. 开头的离线签名凭证…"
            class="w-full px-3 py-2 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] font-mono text-xs focus:outline-none focus:border-[#1f6f54]"
          ></textarea>

          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-[11px] text-[#607268]">
              💡 换电脑重装？旧设备连续 30 天未联网将自动释放绑定名额，无需联系客服。
            </span>
            <button
              @click="doActivate"
              :disabled="busy"
              class="px-5 py-2 rounded-xl bg-[#1f6f54] text-white font-semibold shadow-xs hover:opacity-95 disabled:opacity-50 cursor-pointer"
            >
              {{ busy ? '正在校验签名…' : '立即激活解锁 →' }}
            </button>
          </div>

          <div
            v-if="feedback.text"
            class="p-3 rounded-xl border"
            :class="feedback.type === 'ok' ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-red-50 border-red-200 text-red-700'"
          >
            {{ feedback.type === 'ok' ? '✅ ' : '⚠️ ' }}{{ feedback.text }}
          </div>
        </div>

        <!-- 3. 学科资料包与热更新（三层数据隔离保护） -->
        <div class="p-4 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <div class="font-bold text-sm text-[#17261f]">📦 已安装学科资料包 & 热更新</div>
              <div class="text-[11px] text-[#607268]">
                所有更新仅升级只读题库与精讲，更新前自动生成 <code class="bg-white px-1 rounded">.bak</code> 备份，孩子的错题和记录 100% 独立保留。
              </div>
            </div>
            <div class="flex gap-2">
              <button
                @click="doCheckUpdate"
                :disabled="checkingUpd"
                class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] font-semibold cursor-pointer"
              >
                {{ checkingUpd ? '检查中…' : '☁ 检查在线更新' }}
              </button>
              <label class="px-3 py-1.5 rounded-lg bg-[#17261f] text-white font-semibold hover:opacity-90 cursor-pointer">
                {{ importingPack ? '导入中…' : '📥 离线导入 .db 资料包' }}
                <input type="file" accept=".db" class="hidden" @change="onImportPackFile" />
              </label>
            </div>
          </div>

          <div v-if="packsList.length" class="space-y-1.5">
            <div
              v-for="p in packsList"
              :key="p.id"
              class="p-2.5 rounded-lg bg-white border border-[#e6ece8] flex flex-wrap items-center justify-between gap-2"
            >
              <div>
                <span class="font-bold text-[#17261f]">{{ p.title || p.id }}</span>
                <span class="ml-2 px-1.5 py-0.5 rounded bg-[#e8f3ee] text-[#1f6f54] font-mono text-[10px]">v{{ p.version }}</span>
              </div>
              <div class="text-[11px] text-[#607268]">
                {{ p.kp_count }} 考点 · {{ p.model_count }} 压轴模型 · {{ p.question_count }} 题目
              </div>
            </div>
          </div>
          <div v-else class="text-[11px] text-[#607268] bg-white p-2.5 rounded-lg border border-[#e6ece8]">
            当前使用本地工作台内置数据库（未额外加载独立 .db 资料包）。
          </div>

          <div
            v-if="packTip.text"
            class="p-2.5 rounded-lg border"
            :class="packTip.type === 'ok' ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-amber-50 border-amber-200 text-amber-800'"
          >
            {{ packTip.text }}
          </div>

          <div
            v-if="updateInfo?.online && (updateInfo.app_update_available || (updateInfo.pack_updates || []).length)"
            class="p-3 rounded-lg bg-white border border-emerald-200 space-y-2"
          >
            <div v-if="updateInfo.app_update_available" class="flex flex-wrap items-center justify-between gap-2">
              <div>
                <div class="font-bold text-[#17261f]">客户端有新版本：v{{ updateInfo.latest_app_version }}</div>
                <ul v-if="updateInfo.app_changelog?.length" class="list-disc pl-4 mt-1 text-[11px] text-[#475569] space-y-0.5">
                  <li v-for="(c, i) in updateInfo.app_changelog" :key="i">{{ c }}</li>
                </ul>
              </div>
              <div class="flex flex-wrap gap-2 shrink-0">
                <button
                  @click="emit('open-update', updateInfo)"
                  class="px-3.5 py-1.5 rounded-lg bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer"
                >
                  🚀 一键原地升级并重启
                </button>
                <a
                  v-if="updateInfo.app_download_url"
                  :href="updateInfo.app_download_url"
                  download
                  class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] bg-white text-[#607268] hover:border-[#1f6f54] hover:text-[#1f6f54]"
                >
                  手动下载
                </a>
              </div>
            </div>
            <div v-for="pu in updateInfo.pack_updates || []" :key="pu.pack_id" class="pt-2 border-t border-[#e6ece8] flex flex-wrap items-center justify-between gap-2">
              <div>
                <span class="font-bold text-[#17261f]">{{ pu.title }}</span>
                <span class="ml-1.5 font-mono text-[10px] text-[#1f6f54]">v{{ pu.current_version }} → v{{ pu.latest_version }}</span>
                <div v-if="pu.notes" class="text-[11px] text-[#607268] mt-0.5">{{ pu.notes }}</div>
              </div>
              <a
                v-if="pu.url"
                :href="pu.url"
                target="_blank"
                rel="noopener"
                class="px-3 py-1 rounded-lg border border-[#1f6f54] text-[#1f6f54] font-semibold hover:bg-[#e8f3ee] shrink-0"
              >
                获取资料包 →
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
