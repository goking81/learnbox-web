<script setup>
import { ref } from 'vue'
import { api } from '../api'

const emit = defineEmits(['logged-in'])

const passcode = ref('')
const busy = ref(false)
const errMsg = ref('')

function normalizeCodeInput(raw) {
  let s = String(raw || '').replace(/[\uFF01-\uFF5E]/g, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0))
  s = s.replace(/\u3000/g, ' ').trim().toUpperCase().replace(/[\s\u200B\uFEFF]+/g, '')
  s = s.replace(/[—–－−﹣_]/g, '-').replace(/-{2,}/g, '-').replace(/^-+|-+$/g, '')
  if (!s.includes('-') && /^LBX[0-9A-Z]{2}[0-9A-Z]{12}$/.test(s)) {
    s = `${s.slice(0, 5)}-${s.slice(5, 9)}-${s.slice(9, 13)}-${s.slice(13, 17)}`
  }
  return s
}

async function onSubmit() {
  const code = normalizeCodeInput(passcode.value)
  if (!code) {
    errMsg.value = '请先输入您的激活码（如 LBX8A-XXXX-XXXX-XXXX）或家庭专属口令'
    return
  }
  passcode.value = code
  busy.value = true
  errMsg.value = ''
  try {
    const res = await api.cloudLogin(code)
    if (res?.ok) {
      emit('logged-in', res.space || null)
    } else {
      errMsg.value = '口令验证未通过，请重试'
    }
  } catch (err) {
    errMsg.value = err.message || '口令无效或已停用，请核对后重试'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div
    class="min-h-screen w-full flex flex-col items-center justify-center p-4 sm:p-6"
    style="background-color:#f6f2e9; background-image: radial-gradient(rgba(92,86,76,0.14) 1px, transparent 1px); background-size: 20px 20px;"
  >
    <div class="w-full max-w-md bg-white border border-[#dfd8c8] rounded-3xl shadow-[0_24px_60px_-24px_rgba(23,38,31,0.22)] p-6 sm:p-8 space-y-6">
      <!-- 顶部品牌与定位 -->
      <div class="text-center space-y-2">
        <div class="w-14 h-14 mx-auto rounded-2xl bg-[#1f6f54] text-[#fcf9f0] flex items-center justify-center font-serif font-bold text-2xl shadow-md">
          L
        </div>
        <div class="space-y-1">
          <h1 class="text-xl font-bold text-[#17261f] tracking-tight m-0">学径 LearnBox · 家庭专属空间</h1>
          <p class="text-xs text-[#607268] m-0">
            上海新教材八上五科（语 · 数 · 英 · 物 · 化）零超纲复习工作台
          </p>
        </div>
      </div>

      <!-- 口令表单 -->
      <form @submit.prevent="onSubmit" class="space-y-3.5">
        <div class="space-y-1.5">
          <label class="block text-xs font-bold text-[#17261f]">请输入激活码（一码两用 · 电脑/平板通用）</label>
          <input
            v-model="passcode"
            type="text"
            autocomplete="off"
            autocapitalize="characters"
            spellcheck="false"
            placeholder="例如：LBX8A-XXXX-XXXX-XXXX（不区分大小写）"
            class="w-full px-4 py-3.5 rounded-2xl border-2 border-[#dce4df] bg-[#fafcf9] font-mono text-sm sm:text-base font-bold tracking-wider text-center text-[#17261f] focus:outline-none focus:border-[#1f6f54] transition"
          />
          <p class="text-[11px] text-[#607268] m-0">不区分大小写，直接输小写、带空格或省略横杠均可自动识别</p>
        </div>

        <div
          v-if="errMsg"
          class="px-3.5 py-2.5 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-medium"
        >
          ⚠️ {{ errMsg }}
        </div>

        <button
          type="submit"
          :disabled="busy"
          class="w-full py-3.5 rounded-2xl bg-[#1f6f54] text-white text-sm font-bold shadow-sm hover:opacity-95 disabled:opacity-55 transition cursor-pointer"
        >
          {{ busy ? '正在初始化独立学习空间…' : '进入我的家庭学习空间 →' }}
        </button>
      </form>

      <!-- 隐私隔离与平板全屏贴士 -->
      <div class="space-y-2.5 pt-1 border-t border-[#edf1ee] text-[11.5px] text-[#55675e] leading-relaxed">
        <div class="p-3 rounded-2xl bg-[#eef6f2] border border-[#cde3d7] text-[#1c4b39]">
          <b>🔒 一码两用 · 物理隔离：</b>直接输入您的 <code>LBX8A-...</code> 激活码即可开通自家独立云端空间（占 1 个设备名额，家中多台平板共用同一空间且不同家庭 100% 不可见，输一次记住 30 天）。
        </div>
        <div class="p-3 rounded-2xl bg-[#fafaf7] border border-[#e6ece8]">
          <b>📱 平板全屏小贴士：</b>iPad Safari 点右上角 <b>分享 ⎙ → 添加到主屏幕</b>（安卓点 <b>⋮ → 添加到主屏幕</b>），以后点桌面图标就能无地址栏全屏进入！
        </div>
      </div>
    </div>
  </div>
</template>
