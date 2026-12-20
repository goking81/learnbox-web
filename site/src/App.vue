<script setup>
import { ref } from 'vue'
import SandboxGeometry from './components/SandboxGeometry.vue'
import SandboxHandbook from './components/SandboxHandbook.vue'
import SandboxMistake from './components/SandboxMistake.vue'

const modalType = ref('') // '' | 'download' | 'buy' | 'guide' | 'privacy' | 'changelog'
const buyEmail = ref('')
const buySubmitted = ref(false)
const openFaq = ref(0)

const compareRows = [
  ['初中 4 年总花费', '¥129 买断初中数学全学段（早鸟 ¥99）', '¥3,999 – ¥6,999', '¥298/年 × 4 = ¥1,192', '¥300+/小时（按学期过万）'],
  ['是否严控沪教进度不超纲', '✅ 按学期锁定已学工具（0 超纲）', '⚠️ 通用题库常混超纲解法', '❌ 经常用相似/三角比/建系', '✅ 看老师水平'],
  ['压轴题分步动态辅助线', '✅ 高频模型分步交互演示', '❌ 多为录播视频不可步进', '❌ 只有静态文字解析', '✅ 现场手画'],
  ['手机拍卷 → 同考法 3 题', '✅ 局域网直传 + BYOK 自配 AI', '⚠️ 需用自带摄像头/云端', '⚠️ 搜单题为主，难按考法配', '❌ 需人工整理'],
  ['一键打印 A4 空白错题卷', '✅ 内置护眼打印排版', '⚠️ 部分机型需另购打印机', '⚠️ 多数需额外开打印会员', '❌ 无'],
  ['隐私与离线可用性', '✅ 数据全存自家电脑，30天离线', '⚠️ 绑定云端账号', '❌ 强联网 + 上传照片', '—'],
]

const faqs = [
  {
    q: '不懂技术，不会配 AI 接口（API Key）也能用吗？',
    a: '可以！核心复习功能（41 个知识点精讲、17 个压轴动态图解、300+ 重构母题库、手动建错题本与 A4 打印）100% 离线免配置、双击即用。只有用到“拍照自动 AI 分析错题”时才需要填一次 API Key——我们提供 2 分钟保姆级图文视频教程，阿里云百炼/DeepSeek 只需粘贴 1 串密钥、点一下自动拉取模型，用多少付给模型厂商多少，软件零抽成。',
  },
  {
    q: '支持 Windows、Mac 还是 iPad？家里两台设备怎么算授权？',
    a: '桌面版优先提供 Windows 10/11 客户端（无需安装 Python/Node，双击打开）。1 个激活码支持同时绑定 2 台电脑，并且内置局域网服务——家里同一 Wi-Fi 下的 iPad 和手机扫码就能在浏览器里大屏复习或直接拍卷上传，完全不占用 2 台授权设备名额。换电脑也不用找客服，旧设备超过 30 天未联网续期会自动释放名额。',
  },
  {
    q: '没有账号系统，重装系统或换电脑激活码丢了怎么办？',
    a: '购买时仅需填写您的常用邮箱（或通过小红书/面包多订单留存），激活码会自动发送到邮箱永久保存。换电脑后重新输入同一枚激活码即可，孩子的错题与做题记录存在软件目录的 user_data/ 文件夹里，拷走就能完整恢复。',
  },
  {
    q: '内置题目和精讲内容有版权风险吗？',
    a: '对外发行的完整版与本试用站 100% 不包含任何第三方教辅解析截图或扫描卷。所有考点精讲、17 个压轴模型分步 SVG 动图与 300+ 重构母题均为自主整理改写、经脚本自动数值验算并通过八上不超纲校验；同时支持家长用拍照工具整理自家孩子学校发下来的纸质作业。',
  },
  {
    q: '一次买断 ¥129（早鸟 ¥99）包含哪些年级？以后升到八下、九年级还要再交钱吗？',
    a: '不需要再交钱！买断即获得「上海初中数学全学段（六年级～九年级，共 8 个学期）」使用权。目前「八年级上」已完整上线可立即使用，后续八年级下、九年级（含中考压轴）以及六/七年级数学资料包将按学期节奏免费通过软件内热更新推送，早鸟用户永久免二次付费。',
  },
]

const changelogs = [
  { ver: 'v1.0-rc1', date: '2026-12-20', items: ['上线 k12.learnbox.cc 线上交互试玩站（3 大免下载体验沙盒）', '确立「程序 + 资料包 + 用户数据」三层分离与 30 天离线签名授权方案', 'BYOK 设置页支持自动清洗 /models URL 与一键拉取服务端模型列表'] },
  { ver: 'v0.9', date: '2026-12-19', items: ['补齐八上数学 41 个完整考点 8 块精讲（新增 19.1/19.7/20.6/21.6/21.7）', '压轴专题 17 模型 51 题通过八上零超纲全量自检', '新增按期折叠错题本与同考法 3 题通关打卡'] },
  { ver: 'v0.5', date: '2026-12-02', items: ['完成上海沪教版八上 4 章考频统计框架与首个分步 SVG 压轴互动图解'] },
]

function submitBuy() {
  if (!buyEmail.value.trim()) return
  buySubmitted.value = true
}
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <!-- 顶部公告条（对标 studio.oiloil.org） -->
    <div class="bg-[#141f1a] text-white/90 text-xs py-2 px-4 text-center">
      <span>上海初中数学全学段（6–9 年级）离线工作台 · 一次买断 </span>
      <b class="text-amber-300">¥129</b>
      <span class="hidden sm:inline">（八上已上线，早鸟 ¥99 · 后续学期免费热更）</span>
      <a href="#pricing" class="ml-2 underline underline-offset-2 text-emerald-300 hover:text-white font-semibold">查看价格 →</a>
    </div>

    <!-- 吸顶导航栏 -->
    <header class="sticky top-0 z-30 bg-[#fafaf7]/90 backdrop-blur-md border-b border-[#e4e8e3]">
      <div class="max-w-6xl mx-auto px-4 md:px-6 h-15 flex items-center gap-6">
        <a href="#" class="flex items-center gap-2.5 shrink-0">
          <span class="w-8 h-8 rounded-xl bg-[#1f6f54] text-white flex items-center justify-center font-bold text-sm shadow-xs">学</span>
          <span class="font-bold text-sm tracking-tight">学径 <span class="font-normal text-[#5a6b62]">LearnBox</span></span>
        </a>

        <nav class="hidden md:flex items-center gap-6 text-xs font-medium text-[#5a6b62]">
          <a href="#play-geometry" class="hover:text-[#141f1a]">压轴动图</a>
          <a href="#play-handbook" class="hover:text-[#141f1a]">考点精讲</a>
          <a href="#play-mistake" class="hover:text-[#141f1a]">扫码错题</a>
          <a href="#compare" class="hover:text-[#141f1a]">4 年成本账</a>
          <a href="#pricing" class="hover:text-[#141f1a]">价格</a>
          <button @click="modalType = 'changelog'" class="hover:text-[#141f1a] cursor-pointer">更新日志</button>
          <button @click="modalType = 'guide'" class="hover:text-[#141f1a] cursor-pointer">API 指南</button>
        </nav>

        <div class="ml-auto flex items-center gap-2.5">
          <a href="#play-geometry" class="hidden sm:inline-block text-xs px-3 py-2 rounded-xl border border-[#e4e8e3] bg-white hover:border-[#1f6f54] font-medium">
            在线试玩
          </a>
          <button
            @click="modalType = 'download'"
            class="text-xs px-4 py-2 rounded-xl bg-[#1f6f54] text-white font-semibold hover:bg-[#175741] shadow-xs cursor-pointer"
          >
            下载 Windows 试用版
          </button>
        </div>
      </div>
    </header>

    <!-- 首屏 Hero -->
    <section class="grid-bg border-b border-[#e4e8e3]">
      <div class="max-w-5xl mx-auto px-4 md:px-6 pt-14 pb-16 text-center space-y-6">
        <div class="eyebrow text-sm md:text-base text-[#1f6f54]">Learn, practice, master — offline.</div>

        <h1 class="text-3xl sm:text-4xl md:text-5xl font-extrabold tracking-tight leading-[1.18] max-w-4xl mx-auto">
          学透考点、看懂压轴、消灭错题，<br class="hidden sm:inline" />在一个离线工作台里做完。
        </h1>

        <p class="text-sm md:text-base text-[#5a6b62] max-w-2xl mx-auto leading-relaxed">
          专为<b class="text-[#141f1a]">上海沪教版初中数学（6–9 年级）</b>打造：当前八年级上已完整上线（41 考点精讲 + 17 压轴分步动图 + 手机扫码拍卷配同考法 3 题）。全程不超纲、一次买断覆盖整个初中 4 年，后续学期免费热更新。
        </p>

        <div class="flex flex-wrap items-center justify-center gap-3 pt-2">
          <button
            @click="modalType = 'download'"
            class="px-6 py-3.5 rounded-2xl bg-[#1f6f54] text-white text-sm font-bold hover:bg-[#175741] shadow-md cursor-pointer transition"
          >
            免费下载 Windows 试用版
          </button>
          <a
            href="#play-geometry"
            class="px-6 py-3.5 rounded-2xl bg-white border border-[#dce2dd] hover:border-[#1f6f54] text-sm font-semibold transition"
          >
            不用下载，先在网页里试玩 ↓
          </a>
        </div>

        <div class="text-xs text-[#5a6b62]">
          免注册 · 免费试用 3 考点 + 2 动图 + 拍 3 题 · 满意再一次买断 <b class="text-[#141f1a]">¥129</b>（早鸟 ¥99 · 含初中 6–9 年级数学全部 8 学期 · 折合每学期约 ¥12）
        </div>

        <!-- 四核心指标条（致敬 Oil Studio 的 Fast and light 实打实数据感） -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-3 pt-6 max-w-4xl mx-auto text-left">
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-4">
            <div class="text-2xl font-extrabold text-[#1f6f54]">41 个</div>
            <div class="text-xs font-semibold mt-0.5">本学期全考点精讲</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">8 块结构 + 学霸小抄</div>
          </div>
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-4">
            <div class="text-2xl font-extrabold text-[#141f1a]">17 模型</div>
            <div class="text-xs font-semibold mt-0.5">压轴分步动态图解</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">0 相似 / 0 三角比 / 0 建系</div>
          </div>
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-4">
            <div class="text-2xl font-extrabold text-[#141f1a]">30 天</div>
            <div class="text-xs font-semibold mt-0.5">纯离线稳定使用</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">照片与错题只存自家电脑</div>
          </div>
          <div class="bg-white/95 border border-[#e4e8e3] rounded-2xl p-4">
            <div class="text-2xl font-extrabold text-[#1f6f54]">6–9 年级</div>
            <div class="text-xs font-semibold mt-0.5">一次买断覆盖全初中数学</div>
            <div class="text-[11px] text-[#5a6b62] mt-0.5">八上已上线，后续 7 学期免费热更</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 沙盒 1：压轴题分步动态图解 -->
    <section id="play-geometry" class="max-w-6xl mx-auto px-4 md:px-6 py-16 space-y-6 w-full">
      <div class="max-w-2xl space-y-2">
        <div class="eyebrow text-sm text-[#1f6f54]">Step by step.</div>
        <h2 class="text-2xl md:text-3xl font-extrabold tracking-tight">压轴辅助线，一步步画给你看。</h2>
        <p class="text-sm text-[#5a6b62] leading-relaxed">
          孩子几何压轴总空着，不是笨，是静态解析一上来就把 4 条辅助线全叠在一起，根本看不出“第一步先画哪条”。直接在下面点「下一步」体验：
        </p>
      </div>
      <SandboxGeometry />
    </section>

    <!-- 沙盒 2：知识点精讲 + 同屏例题演练 -->
    <section id="play-handbook" class="max-w-6xl mx-auto px-4 md:px-6 py-12 space-y-6 w-full">
      <div class="max-w-2xl space-y-2">
        <div class="eyebrow text-sm text-[#1f6f54]">No out-of-syllabus shortcuts.</div>
        <h2 class="text-2xl md:text-3xl font-extrabold tracking-tight">学透考点，同屏对照例题演练。</h2>
        <p class="text-sm text-[#5a6b62] leading-relaxed">
          把最常丢分的坑拆成「一句话讲透 → 易错坑 → 答题顺序 → 学霸小抄」，右侧紧跟原创改写的上海风格例题，且严格限制在八上知识范围内讲解。
        </p>
      </div>
      <SandboxHandbook />
    </section>

    <!-- 沙盒 3：手机扫码拍卷 + 错题通关 + A4 打印 -->
    <section id="play-mistake" class="max-w-6xl mx-auto px-4 md:px-6 py-12 space-y-6 w-full">
      <div class="max-w-2xl space-y-2">
        <div class="eyebrow text-sm text-[#1f6f54]">Snap, master, print.</div>
        <h2 class="text-2xl md:text-3xl font-extrabold tracking-tight">手机扫码拍卷，做对 3 题才算过关。</h2>
        <p class="text-sm text-[#5a6b62] leading-relaxed">
          不用买昂贵错题打印机，也不用把照片导来导去。同一 Wi-Fi 下手机扫码直接拍，AI 自动按八上护栏分析错因并配 3 道同考法题，周末还能一键打成 A4 空白卷护眼重做。
        </p>
      </div>
      <SandboxMistake />
    </section>

    <!-- 客观 3 年成本对比账（致敬 Oil Studio 的真诚编辑原则） -->
    <section id="compare" class="bg-white border-y border-[#e4e8e3] py-16">
      <div class="max-w-6xl mx-auto px-4 md:px-6 space-y-6">
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div class="max-w-2xl space-y-2">
            <div class="eyebrow text-sm text-[#1f6f54]">Why LearnBox.</div>
            <h2 class="text-2xl md:text-3xl font-extrabold tracking-tight">不编造假好评，先算一笔初中 4 年明白账。</h2>
            <p class="text-sm text-[#5a6b62]">
              我们不在官网贴虚构的“某妈妈提分 30 分”聊天截图。你可以直接在上面亲手试玩，也可以下载免费版让孩子实测一次练习卷再决定。
            </p>
          </div>
        </div>

        <div class="overflow-x-auto rounded-2xl border border-[#e4e8e3]">
          <table class="w-full text-xs md:text-sm text-left border-collapse">
            <thead>
              <tr class="bg-[#fafaf7] border-b border-[#e4e8e3] text-[#5a6b62]">
                <th class="py-3.5 px-4 font-semibold">对比维度</th>
                <th class="py-3.5 px-4 font-bold text-[#1f6f54] bg-[#eef6f2]">学径工作台（本产品）</th>
                <th class="py-3.5 px-4 font-semibold">大牌学习机</th>
                <th class="py-3.5 px-4 font-semibold">搜题 App 会员</th>
                <th class="py-3.5 px-4 font-semibold">线下 1 对 1 补课</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(r, ri) in compareRows" :key="ri" class="border-b border-[#edf0ec] last:border-0">
                <td class="py-3.5 px-4 font-semibold whitespace-nowrap">{{ r[0] }}</td>
                <td class="py-3.5 px-4 font-semibold text-[#141f1a] bg-[#f6fbf8]">{{ r[1] }}</td>
                <td class="py-3.5 px-4 text-[#5a6b62]">{{ r[2] }}</td>
                <td class="py-3.5 px-4 text-[#5a6b62]">{{ r[3] }}</td>
                <td class="py-3.5 px-4 text-[#5a6b62]">{{ r[4] }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- 定价 Pricing -->
    <section id="pricing" class="max-w-5xl mx-auto px-4 md:px-6 py-16 space-y-8 w-full">
      <div class="text-center space-y-2">
        <div class="eyebrow text-sm text-[#1f6f54]">Pricing.</div>
        <h2 class="text-2xl md:text-3xl font-extrabold tracking-tight">先免费试，觉得值再一次买断。</h2>
        <p class="text-sm text-[#5a6b62]">无需注册账号 · 无订阅续费 · 1 码支持 2 台电脑 + 家里手机/iPad 局域网免费连</p>
      </div>

      <div class="grid md:grid-cols-2 gap-6 items-stretch">
        <!-- 免费试用版 -->
        <div class="bg-white border border-[#e4e8e3] rounded-3xl p-7 flex flex-col justify-between space-y-6">
          <div class="space-y-4">
            <div class="text-xs font-bold text-[#5a6b62]">免费试用版</div>
            <div class="flex items-baseline gap-2">
              <span class="text-4xl font-extrabold">¥0</span>
              <span class="text-xs text-[#5a6b62]">不限时 · 免注册 · 不绑卡</span>
            </div>
            <ul class="space-y-2.5 text-xs md:text-sm text-[#3a4a42] list-none pl-0">
              <li>✓ 开放 3 个核心高频考点 8 块精讲</li>
              <li>✓ 开放 2 个压轴题分步动态图解</li>
              <li>✓ 30 道合规重构母题演练与打卡</li>
              <li>✓ 支持体验手机扫码拍照录 3 道错题（BYOK）</li>
              <li>✓ 体验一键生成 A4 空白错题重做卷</li>
            </ul>
          </div>
          <button
            @click="modalType = 'download'"
            class="w-full py-3 rounded-2xl border border-[#141f1a] hover:bg-[#141f1a] hover:text-white text-sm font-bold transition cursor-pointer"
          >
            下载 Windows 免费试用版
          </button>
        </div>

        <!-- 一次买断版 -->
        <div class="bg-[#141f1a] text-white rounded-3xl p-7 flex flex-col justify-between space-y-6 shadow-xl relative overflow-hidden">
          <div class="absolute top-5 right-5 text-[11px] px-2.5 py-1 rounded-full bg-amber-400 text-[#141f1a] font-bold">
            早鸟价立减 ¥30
          </div>
          <div class="space-y-4">
            <div class="text-xs font-bold text-emerald-300">上海初中数学全学段（6–9 年级 · 共 8 学期）</div>
            <div class="flex items-baseline gap-2.5">
              <span class="text-4xl font-extrabold">¥99</span>
              <span class="text-sm line-through text-white/45">¥129</span>
              <span class="text-xs text-white/75">一次买断 · 折合每学期约 ¥12</span>
            </div>
            <ul class="space-y-2.5 text-xs md:text-sm text-white/90 list-none pl-0">
              <li>✓ <b>立即解锁八年级上数学完整包</b>：41 考点精讲 + 17 压轴模型动图 + 300+ 重构母题</li>
              <li>✓ <b>永久免费热更初中其余 7 学期</b>：六上/六下/七上/七下/八下/九上/九下（含中考压轴）陆续推送，不再二次收费</li>
              <li>✓ 无限次手机扫码拍卷 + BYOK 自配 AI 错题诊断与同考法配题 + A4 空白卷打印</li>
              <li>✓ 1 枚激活码绑 2 台电脑（同 Wi-Fi 手机/iPad 免费连），支持 30 天纯离线，换机自动释放名额</li>
            </ul>
            <div class="p-3 rounded-2xl bg-white/8 border border-white/15 text-[11px] text-white/80 space-y-1">
              <div class="font-semibold text-emerald-300">透明更新进度（所见即所得，不画空饼）：</div>
              <div>✅ 八年级上（已上线） · 🔜 八年级下（下一阶段优先更新） · 🗓 六/七/九年级（按学期持续热更）</div>
            </div>
          </div>
          <button
            @click="modalType = 'buy'; buySubmitted = false"
            class="w-full py-3 rounded-2xl bg-[#27936e] hover:bg-[#1f7c5c] text-white text-sm font-bold transition cursor-pointer"
          >
            获取初中数学全学段早鸟码 →
          </button>
        </div>
      </div>
    </section>

    <!-- 常见问题 FAQ -->
    <section id="faq" class="max-w-4xl mx-auto px-4 md:px-6 pb-16 space-y-4 w-full">
      <h2 class="text-xl md:text-2xl font-extrabold text-center mb-6">家长最关心的 5 个问题</h2>
      <div v-for="(f, i) in faqs" :key="i" class="bg-white border border-[#e4e8e3] rounded-2xl overflow-hidden">
        <button @click="openFaq = openFaq === i ? -1 : i" class="w-full px-5 py-4 text-left flex items-center justify-between gap-3 cursor-pointer">
          <span class="text-sm font-bold">{{ f.q }}</span>
          <span class="text-[#1f6f54] font-bold text-base shrink-0">{{ openFaq === i ? '−' : '+' }}</span>
        </button>
        <div v-if="openFaq === i" class="px-5 pb-4 text-xs md:text-sm text-[#5a6b62] leading-relaxed border-t border-[#f1f3f0] pt-3">
          {{ f.a }}
        </div>
      </div>
    </section>

    <!-- 页脚 -->
    <footer class="mt-auto border-t border-[#e4e8e3] bg-white py-10 px-4 md:px-6 text-xs text-[#5a6b62]">
      <div class="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-4">
        <div class="space-y-1">
          <div class="font-bold text-[#141f1a]">学径 LearnBox · 家庭自主学习整理工具</div>
          <div>主站：<a href="https://learnbox.cc" class="hover:underline text-[#1f6f54]">learnbox.cc</a> · 本站：k12.learnbox.cc</div>
        </div>
        <div class="flex flex-wrap gap-5">
          <button @click="modalType = 'changelog'" class="hover:text-[#141f1a] cursor-pointer">版本更新日志</button>
          <button @click="modalType = 'guide'" class="hover:text-[#141f1a] cursor-pointer">2 分钟配 API 指南</button>
          <button @click="modalType = 'privacy'" class="hover:text-[#141f1a] cursor-pointer">隐私与本地数据声明</button>
        </div>
      </div>
    </footer>

    <!-- 通用弹窗：下载 / 购码 / API 指南 / 更新日志 / 隐私声明 -->
    <div v-if="modalType" @click.self="modalType = ''" class="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white border border-[#e4e8e3] rounded-3xl max-w-lg w-full p-6 shadow-2xl space-y-4 max-h-[85vh] overflow-y-auto fade-up">
        <div class="flex items-center justify-between border-b border-[#edf0ec] pb-3">
          <b class="text-base">
            {{ modalType === 'download' ? '下载 Windows 免费试用版' : modalType === 'buy' ? '获取早鸟买断激活码' : modalType === 'guide' ? '2 分钟配置 AI 接口指南（BYOK）' : modalType === 'changelog' ? '版本更新日志' : '隐私与本地数据声明' }}
          </b>
          <button @click="modalType = ''" class="w-8 h-8 rounded-lg hover:bg-[#f2f6f3] text-lg cursor-pointer">×</button>
        </div>

        <!-- 下载说明 -->
        <div v-if="modalType === 'download'" class="space-y-3 text-xs leading-relaxed">
          <div class="p-3.5 rounded-2xl bg-[#eef6f2] text-[#1f6f54] font-semibold">
            当前版本：v1.0-rc1（Windows 10/11 64 位 · 免装 Python/Node · 解压或双击即用）
          </div>
          <p class="text-[#5a6b62]">
            离线安装包正在完成最后阶段封装（计划阶段 4 正式发布至 <code class="px-1 bg-[#f4f6f4] rounded">download.learnbox.cc</code>）。内测期间会优先通过邮箱向首批早鸟家长推送直链。
          </p>
          <div class="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-amber-950">
            <b>Windows 首次运行提示：</b>独立开发者早期版本尚未购买商业代码签名证书，首次打开如遇 Windows SmartScreen 蓝色提示框，点「<b>更多信息</b>」→「<b>仍要运行</b>」即可。
          </div>
          <button @click="modalType = 'buy'" class="w-full py-2.5 rounded-xl bg-[#1f6f54] text-white font-bold cursor-pointer">
            加入首批早鸟内测通知 →
          </button>
        </div>

        <!-- 购买/预约激活码 -->
        <div v-else-if="modalType === 'buy'" class="space-y-3.5 text-xs leading-relaxed">
          <p class="text-[#5a6b62]">
            无需注册账号。正式发售后支持通过<b>小红书店铺 / 面包多 / 微信小店</b>（微信/支付宝）直接下单，激活码实时显示并同步发送到您的邮箱：
          </p>
          <div v-if="!buySubmitted" class="space-y-3">
            <label class="block">
              <span class="font-semibold">接收安装包与激活码的邮箱</span>
              <input v-model="buyEmail" type="email" placeholder="name@example.com" class="w-full mt-1 px-3 py-2.5 rounded-xl border border-[#dce2dd] bg-[#fafaf7]" />
            </label>
            <button @click="submitBuy" class="w-full py-2.5 rounded-xl bg-[#1f6f54] text-white font-bold cursor-pointer">
              锁定 ¥99 早鸟资格（演示流程）
            </button>
          </div>
          <div v-else class="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-900 space-y-1">
            <b>✅ 演示登记成功（{{ buyEmail }}）</b>
            <div>正式上线对接面包多/店铺后，付款完成将直接在此处展示形如 <code class="px-1.5 py-0.5 bg-white rounded">LBX8A-XXXX-XXXX-XXXX</code> 的激活码并邮件备份。</div>
          </div>
        </div>

        <!-- API 指南 -->
        <div v-else-if="modalType === 'guide'" class="space-y-3 text-xs leading-relaxed text-[#3a4a42]">
          <p>软件核心复习（41 考点 + 17 压轴动图 + 300 母题）<b>完全离线、无需任何 API Key</b>。若需开启「手机拍照自动识别错题」，按 3 步配置即可：</p>
          <ol class="list-decimal pl-5 space-y-2">
            <li>前往 <b>阿里云百炼（通义千问 VL）</b>、<b>硅基流动</b> 或 <b>DeepSeek</b> 注册并复制您的 API Key（新用户通常自带免费测试额度，拍 100 张试卷成本仅约 1–2 元）。</li>
            <li>打开学径软件 →「⚙ 家长与 API」→ 点对应厂商的<b>快捷模板</b> → 粘贴 API Key。</li>
            <li>点「<b>🔍 拉取模型</b>」选一个支持识图的模型 → 点「测试连接」显示绿色即可开始拍卷。</li>
          </ol>
        </div>

        <!-- 更新日志 -->
        <div v-else-if="modalType === 'changelog'" class="space-y-4 text-xs">
          <div v-for="c in changelogs" :key="c.ver" class="space-y-1">
            <div class="flex items-center gap-2">
              <span class="px-2 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54] font-mono font-bold">{{ c.ver }}</span>
              <span class="text-[#5a6b62]">{{ c.date }}</span>
            </div>
            <ul class="list-disc pl-5 space-y-1 text-[#3a4a42]">
              <li v-for="it in c.items" :key="it">{{ it }}</li>
            </ul>
          </div>
        </div>

        <!-- 隐私声明 -->
        <div v-else class="space-y-2.5 text-xs leading-relaxed text-[#3a4a42]">
          <p>1. <b>本地数据主权</b>：您拍摄的试卷照片、裁剪错题图、孩子做题记录与掌握度全部保存在您自己电脑的 <code class="px-1 bg-[#f4f6f4] rounded">user_data/</code> 目录，绝不上传至学径服务器。</p>
          <p>2. <b>BYOK 密钥安全</b>：您填写的第三方模型 API Key 采用本机 AES-256-GCM 加密存储，仅在您点击拍照识别时由本机直连您指定的模型服务商。</p>
          <p>3. <b>极简授权信息</b>：激活仅校验激活码与一枚随机生成的匿名设备 ID，不采集电脑硬件序列号、不采集孩子姓名或学校信息。</p>
        </div>
      </div>
    </div>
  </div>
</template>
