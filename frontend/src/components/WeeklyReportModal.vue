<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const props = defineProps({
  studentId: { type: Number, required: true },
  subject: { type: String, default: '数学' },
})
const emit = defineEmits(['close'])

const loading = ref(true)
const error = ref('')
const report = ref(null)
const displayName = ref('')
const savingPng = ref(false)
const savedMsg = ref('')

async function loadReport() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.getWeeklyReport(props.studentId, props.subject)
    report.value = res
    displayName.value = res.student_name || '小同学'
  } catch (err) {
    error.value = err?.message || '读取周报数据失败'
  } finally {
    loading.value = false
  }
}

function drawRoundedRect(ctx, x, y, w, h, r) {
  ctx.beginPath()
  ctx.moveTo(x + r, y)
  ctx.arcTo(x + w, y, x + w, y + h, r)
  ctx.arcTo(x + w, y + h, x, y + h, r)
  ctx.arcTo(x, y + h, x, y, r)
  ctx.arcTo(x, y, x + w, y, r)
  ctx.closePath()
}

function downloadPng() {
  if (!report.value) return
  savingPng.value = true
  savedMsg.value = ''
  try {
    const r = report.value
    const name = (displayName.value || r.student_name || '小同学').trim()
    const scale = 2
    const W = 540
    const tags = r.highlight_tags || []
    const H = tags.length > 0 ? 790 : 690

    const canvas = document.createElement('canvas')
    canvas.width = W * scale
    canvas.height = H * scale
    const ctx = canvas.getContext('2d')
    ctx.scale(scale, scale)

    // 背景纸张底色 + 细腻装饰边框
    ctx.fillStyle = '#fafaf7'
    ctx.fillRect(0, 0, W, H)

    // 顶部深翠绿渐变 Header
    const grad = ctx.createLinearGradient(0, 0, W, 175)
    grad.addColorStop(0, '#164d3b')
    grad.addColorStop(0.6, '#1f6f54')
    grad.addColorStop(1, '#26608a')
    drawRoundedRect(ctx, 20, 20, W - 40, 168, 22)
    ctx.fillStyle = grad
    ctx.fill()

    // 品牌角标
    ctx.fillStyle = 'rgba(255,255,255,0.16)'
    drawRoundedRect(ctx, 40, 40, 208, 26, 13)
    ctx.fill()
    ctx.fillStyle = '#d1fae5'
    ctx.font = 'bold 11.5px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText('学径 LearnBox · 家庭精准复习周报', 54, 57)

    ctx.fillStyle = '#ffffff'
    ctx.font = 'bold 26px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText(`${name} · 本周学习复盘卡`, 40, 104)

    ctx.fillStyle = 'rgba(255,255,255,0.88)'
    ctx.font = '13px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText(`${r.region_grade}  |  周期：${r.period_label}`, 40, 132)

    ctx.fillStyle = '#fde68a'
    ctx.font = 'bold 13px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText('不刷题海 · 拆解一道真题，填补一个盲点（全程 0 超纲）', 40, 162)

    // 4 格核心成果数据卡
    const cards = [
      {
        label: '累计掌握高频考点',
        val: `${r.kp_read_total} / ${r.kp_total}`,
        sub: r.kp_read_week > 0 ? `本周新补透 +${r.kp_read_week} 个` : '稳扎稳打推进中',
        color: '#1f6f54',
      },
      {
        label: '错题闭环通关',
        val: `${r.mistakes_passed_total} 张`,
        sub: r.mistakes_pending > 0 ? `待攻克 ${r.mistakes_pending} 张 · 3题验真懂` : '当前错题已全部清零',
        color: '#b91c1c',
      },
      {
        label: '本周 20 分钟打卡',
        val: `${r.week_checkin_days} 天`,
        sub: `本周完成 ${r.week_tasks_done} 项精准任务`,
        color: '#1d4ed8',
      },
      {
        label: '预计省下盲刷时间',
        val: `${r.saved_minutes_week} 分钟`,
        sub: `累计高效提炼约 ${r.saved_minutes_total} 分钟`,
        color: '#b45309',
      },
    ]

    const cardW = (W - 56) / 2
    const cardH = 112
    cards.forEach((c, idx) => {
      const col = idx % 2
      const row = Math.floor(idx / 2)
      const cx = 20 + col * (cardW + 16)
      const cy = 206 + row * (cardH + 14)

      drawRoundedRect(ctx, cx, cy, cardW, cardH, 16)
      ctx.fillStyle = '#ffffff'
      ctx.fill()
      ctx.strokeStyle = '#dfe6e1'
      ctx.lineWidth = 1.2
      ctx.stroke()

      ctx.fillStyle = '#607268'
      ctx.font = '12px "Microsoft YaHei", "PingFang SC", sans-serif'
      ctx.fillText(c.label, cx + 16, cy + 28)

      ctx.fillStyle = c.color
      ctx.font = 'bold 28px "Microsoft YaHei", "PingFang SC", sans-serif'
      ctx.fillText(c.val, cx + 16, cy + 68)

      ctx.fillStyle = '#475569'
      ctx.font = '11.5px "Microsoft YaHei", "PingFang SC", sans-serif'
      ctx.fillText(c.sub, cx + 16, cy + 94)
    })

    let curY = 456
    // 本周重点补漏考点标签盒
    if (tags.length > 0) {
      drawRoundedRect(ctx, 20, curY, W - 40, 120, 16)
      ctx.fillStyle = '#ffffff'
      ctx.fill()
      ctx.strokeStyle = '#dfe6e1'
      ctx.lineWidth = 1.2
      ctx.stroke()

      ctx.fillStyle = '#17261f'
      ctx.font = 'bold 13.5px "Microsoft YaHei", "PingFang SC", sans-serif'
      ctx.fillText('🎯 本阶段重点攻克与复习的考点', 36, curY + 28)

      let tx = 36
      let ty = curY + 54
      ctx.font = 'bold 12px "Microsoft YaHei", "PingFang SC", sans-serif'
      for (const tg of tags) {
        const tw = Math.min(ctx.measureText(tg).width + 22, W - 76)
        if (tx + tw > W - 36) {
          tx = 36
          ty += 32
        }
        if (ty > curY + 102) break
        drawRoundedRect(ctx, tx, ty - 16, tw, 24, 8)
        ctx.fillStyle = '#eef6f2'
        ctx.fill()
        ctx.strokeStyle = '#bfe0d0'
        ctx.lineWidth = 1
        ctx.stroke()
        ctx.fillStyle = '#1f6f54'
        ctx.fillText(tg, tx + 11, ty)
        tx += tw + 8
      }
      curY += 136
    }

    // 底部励志寄语与水印
    drawRoundedRect(ctx, 20, curY, W - 40, 96, 16)
    ctx.fillStyle = '#fffbeb'
    ctx.fill()
    ctx.strokeStyle = '#fde68a'
    ctx.lineWidth = 1.2
    ctx.stroke()

    ctx.fillStyle = '#92400e'
    ctx.font = 'bold 13px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText('💬 复盘小结', 36, curY + 28)

    ctx.fillStyle = '#451a03'
    ctx.font = '12.5px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText('把每一道真错题像剥洋葱一样拆透，胜过漫无目的地狂刷整本习题册。', 36, curY + 54)
    ctx.fillText('坚持每天 20 分钟精准补漏洞，考前轻装上阵！', 36, curY + 76)

    // 页脚品牌标识（脱敏、不含学校/隐私）
    ctx.fillStyle = '#607268'
    ctx.font = '11px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText(`生成于 ${r.generated_at} · 本地离线学习工作台（不含姓名学校隐私）`, 24, H - 24)
    ctx.fillStyle = '#1f6f54'
    ctx.font = 'bold 12px "Microsoft YaHei", "PingFang SC", sans-serif'
    ctx.fillText('k12.learnbox.cc', W - 122, H - 24)

    const link = document.createElement('a')
    link.download = `学径周报-${name}-${r.generated_at}.png`
    link.href = canvas.toDataURL('image/png')
    link.click()
    savedMsg.value = `✅ 已保存高清长图「学径周报-${name}-${r.generated_at}.png」`
  } catch (err) {
    error.value = '生成图片失败：' + (err?.message || err)
  } finally {
    savingPng.value = false
  }
}

onMounted(loadReport)
</script>

<template>
  <div class="fixed inset-0 z-50 bg-black/55 backdrop-blur-xs flex items-center justify-center p-4" @click.self="emit('close')">
    <div class="bg-white border border-[#dfe6e1] rounded-3xl max-w-xl w-full max-h-[90vh] flex flex-col overflow-hidden shadow-2xl">
      <div class="px-5 py-3.5 border-b border-[#e6ece8] flex items-center justify-between">
        <div>
          <b class="text-sm">📊 家长每周学习复盘卡（一键导出高清长图）</b>
          <div class="text-[11px] text-[#607268]">纯本机渲染生成，自动隐去学校与敏感信息，适合发朋友圈/小红书记录成长</div>
        </div>
        <button @click="emit('close')" class="w-8 h-8 rounded-lg hover:bg-[#f4f6f4] text-lg cursor-pointer">×</button>
      </div>

      <div class="p-5 overflow-y-auto space-y-4">
        <div v-if="loading" class="py-12 text-center text-xs text-[#607268]">正在汇总本周学习进度…</div>
        <div v-else-if="error" class="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700">{{ error }}</div>

        <template v-else-if="report">
          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="text-[#607268] font-semibold">卡片显示昵称（脱敏）：</span>
            <input
              v-model="displayName"
              maxlength="14"
              placeholder="如 大宝 / 初二小同学"
              class="px-2.5 py-1.5 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] text-xs w-40 focus:outline-none focus:border-[#1f6f54]"
            />
            <span class="text-[11px] text-[#607268]">可随时修改为任意昵称后再保存图片</span>
          </div>

          <!-- 实时可视化预览卡 -->
          <div class="rounded-2xl border border-[#dfe6e1] bg-[#fafaf7] p-4 space-y-3.5 shadow-inner">
            <div class="hero-grad text-white rounded-2xl p-4 space-y-1.5">
              <div class="inline-block text-[10px] px-2.5 py-0.5 rounded-full bg-white/15 text-emerald-100 font-semibold">
                学径 LearnBox · 家庭精准复习周报
              </div>
              <div class="text-lg font-extrabold">{{ displayName || report.student_name }} · 本周学习复盘卡</div>
              <div class="text-[11px] text-white/85">{{ report.region_grade }} ｜ 周期：{{ report.period_label }}</div>
              <div class="text-[11px] text-amber-200 font-semibold pt-0.5">不刷题海 · 拆解一道真题，填补一个盲点（全程 0 超纲）</div>
            </div>

            <div class="grid grid-cols-2 gap-2.5">
              <div class="bg-white rounded-xl border border-[#dfe6e1] p-3">
                <div class="text-[11px] text-[#607268]">累计掌握高频考点</div>
                <div class="text-xl font-extrabold text-[#1f6f54] mt-0.5">{{ report.kp_read_total }} / {{ report.kp_total }}</div>
                <div class="text-[10.5px] text-[#607268] mt-0.5">
                  {{ report.kp_read_week > 0 ? `本周新补透 +${report.kp_read_week} 个` : '稳扎稳打推进中' }}
                </div>
              </div>
              <div class="bg-white rounded-xl border border-[#dfe6e1] p-3">
                <div class="text-[11px] text-[#607268]">错题闭环通关</div>
                <div class="text-xl font-extrabold text-[#b91c1c] mt-0.5">{{ report.mistakes_passed_total }} 张</div>
                <div class="text-[10.5px] text-[#607268] mt-0.5">
                  {{ report.mistakes_pending > 0 ? `待攻克 ${report.mistakes_pending} 张 · 3题验真懂` : '当前错题已全部清零' }}
                </div>
              </div>
              <div class="bg-white rounded-xl border border-[#dfe6e1] p-3">
                <div class="text-[11px] text-[#607268]">本周 20 分钟打卡</div>
                <div class="text-xl font-extrabold text-[#1d4ed8] mt-0.5">{{ report.week_checkin_days }} 天</div>
                <div class="text-[10.5px] text-[#607268] mt-0.5">本周完成 {{ report.week_tasks_done }} 项精准任务</div>
              </div>
              <div class="bg-white rounded-xl border border-[#dfe6e1] p-3">
                <div class="text-[11px] text-[#607268]">预计省下盲刷时间</div>
                <div class="text-xl font-extrabold text-[#b45309] mt-0.5">{{ report.saved_minutes_week }} 分钟</div>
                <div class="text-[10.5px] text-[#607268] mt-0.5">累计高效提炼约 {{ report.saved_minutes_total }} 分钟</div>
              </div>
            </div>

            <div v-if="report.highlight_tags?.length" class="bg-white rounded-xl border border-[#dfe6e1] p-3 space-y-2">
              <div class="text-xs font-bold text-[#17261f]">🎯 本阶段重点攻克与复习的考点</div>
              <div class="flex flex-wrap gap-1.5">
                <span
                  v-for="t in report.highlight_tags"
                  :key="t"
                  class="text-[11px] px-2.5 py-0.5 rounded-lg bg-[#eef6f2] border border-[#bfe0d0] text-[#1f6f54] font-semibold"
                >
                  {{ t }}
                </span>
              </div>
            </div>

            <div class="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-950 leading-relaxed">
              <b>💬 复盘小结：</b>把每一道真错题像剥洋葱一样拆透，胜过漫无目的地狂刷整本习题册。坚持每天 20 分钟精准补漏洞，考前轻装上阵！
            </div>
          </div>

          <div v-if="savedMsg" class="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 font-semibold">
            {{ savedMsg }}
          </div>
        </template>
      </div>

      <div class="px-5 py-3.5 border-t border-[#e6ece8] bg-[#f9faf9] flex items-center justify-between gap-3">
        <button @click="emit('close')" class="px-4 py-2 rounded-xl border border-[#dfe6e1] bg-white text-xs font-semibold cursor-pointer">
          关闭
        </button>
        <button
          @click="downloadPng"
          :disabled="loading || savingPng || !report"
          class="px-5 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-bold hover:opacity-95 cursor-pointer disabled:opacity-50"
        >
          {{ savingPng ? '正在生成高清图…' : '⬇ 一键保存高清周报 PNG 长图' }}
        </button>
      </div>
    </div>
  </div>
</template>
