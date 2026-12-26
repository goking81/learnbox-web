<script setup>
/**
 * 学径 LearnBox · 八上物理 16 个原生可拖动 SVG 互动实验室
 *
 * 完整覆盖上海 2024 沪科版五四制八上物理 5 章核心直觉：
 * - 第1章 测量：ruler（刻度尺估读）、stopwatch（机械停表过半格读数）、mass（质量固有属性）
 * - 第2章 机械运动：motion_ref（参照物相对运动）、speed_graph（s-t 图像与速度）
 * - 第3章 声现象：sound_prop（真空罩抽气实验）、sound_wave（波形三特性示波器）
 * - 第4章 光现象：reflect（反射定律与漫反射）、mirror（平面镜对称成像）、refract（光的折射空气角大）、
 *                 lens（凸透镜成像全区间动态光路）、eye_water_lens（上海2025必考·水透镜模拟近视远视与矫正）
 * - 第5章 运动和力：gravity（重力 G=mg 竖直向下）、resultant（同一直线二力合成与平衡）、
 *                  friction（滑动摩擦力压力/粗糙度/面积控制变量）、inertia（惯性急刹/启动）
 */
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'

const props = defineProps({
  demoKey: { type: String, required: true },
  compact: { type: Boolean, default: false },
})

const boxRef = ref(null)
let rafId = 0

function stopAnim() {
  if (rafId) {
    cancelAnimationFrame(rafId)
    rafId = 0
  }
}

function sliderHtml(role, label, mn, mx, step, val, unit = '') {
  return (
    `<label class="phy-slider"><span>${label}</span>` +
    `<input type="range" data-r="${role}" min="${mn}" max="${mx}" step="${step}" value="${val}" />` +
    `<b data-r="${role}Val">${val}${unit}</b></label>`
  )
}

function btnsHtml(items, active = 0) {
  return (
    '<div class="phy-btnrow">' +
    items
      .map(([act, label], i) => `<button type="button" data-act="${act}"${i === active ? ' class="on"' : ''}>${label}</button>`)
      .join('') +
    '</div>'
  )
}

function buildDemoSpec(key) {
  if (key === 'ruler') {
    const x0 = 60
    let ticks = ''
    for (let mm = 0; mm <= 80; mm++) {
      const x = (x0 + mm * 4.4).toFixed(2)
      const y2 = mm % 10 === 0 ? 93 : mm % 5 === 0 ? 88 : 84
      ticks += `<line x1="${x}" y1="78" x2="${x}" y2="${y2}" stroke="#78350f" stroke-width="${mm % 5 === 0 ? 1.4 : 0.8}"/>`
      if (mm % 10 === 0) {
        ticks += `<text x="${x}" y="114" font-size="12" fill="#78350f" text-anchor="middle">${mm / 10}</text>`
      }
    }
    return {
      title: '刻度尺读数：估读到分度值下一位',
      note: '拖动滑块改变木块右端',
      vb: '0 0 460 156',
      svg:
        '<rect x="56" y="78" width="360" height="44" rx="3" fill="#fef3c7" stroke="#a16207" stroke-width="1.5"/>' +
        ticks +
        '<text x="60" y="140" font-size="11" fill="#92400e">分度值 1 mm（1 小格）· 量程 0～8 cm</text>' +
        '<line x1="104" y1="30" x2="104" y2="78" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4 3"/>' +
        '<line data-r="rulerEndLine" x1="207" y1="30" x2="207" y2="78" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4 3"/>' +
        '<rect data-r="rulerObj" x="104" y="44" width="103.4" height="26" rx="4" fill="#bfdbfe" stroke="#1e5b88" stroke-width="1.6"/>' +
        '<text x="104" y="24" font-size="11" fill="#475569">左端对齐 1.00 cm</text>' +
        '<text data-r="rulerEndTxt" x="207" y="24" font-size="11" fill="#dc2626" text-anchor="middle">右端 3.35 cm</text>',
      ctrl:
        sliderHtml('len', '物体长度', '1.00', '5.00', '0.01', '2.35', ' cm') +
        '<div class="phy-out" data-r="out">长度 = 2.35 cm</div>' +
        '<div class="phy-tip">非零刻度起测必做减法！分度值 1 mm → 必须估读到 0.01 cm（毫米下一位）。</div>',
    }
  }

  if (key === 'stopwatch') {
    // 机械停表互动读数器（小盘 0~15 min + 半分线，大盘 0~30 / 30~60 s）
    let bigTicks = ''
    for (let i = 0; i < 60; i++) {
      const ang = (i / 60) * 2 * Math.PI - Math.PI / 2
      const r1 = i % 5 === 0 ? 78 : 84
      const x1 = (230 + r1 * Math.cos(ang)).toFixed(1)
      const y1 = (132 + r1 * Math.sin(ang)).toFixed(1)
      const x2 = (230 + 90 * Math.cos(ang)).toFixed(1)
      const y2 = (132 + 90 * Math.sin(ang)).toFixed(1)
      bigTicks += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#334155" stroke-width="${i % 5 === 0 ? 1.6 : 0.8}"/>`
      if (i % 10 === 0) {
        const s1 = i / 2
        const s2 = s1 + 30
        const tx = (230 + 66 * Math.cos(ang)).toFixed(1)
        const ty = (136 + 66 * Math.sin(ang)).toFixed(1)
        bigTicks += `<text x="${tx}" y="${ty}" font-size="9.5" fill="#1e3a5f" text-anchor="middle" font-weight="700">${s1}/${s2}</text>`
      }
    }
    let smallTicks = ''
    for (let m = 0; m < 30; m++) {
      const ang = (m / 30) * 2 * Math.PI - Math.PI / 2
      const r1 = m % 2 === 0 ? 22 : 25
      const x1 = (230 + r1 * Math.cos(ang)).toFixed(1)
      const y1 = (98 + r1 * Math.sin(ang)).toFixed(1)
      const x2 = (230 + 29 * Math.cos(ang)).toFixed(1)
      const y2 = (98 + 29 * Math.sin(ang)).toFixed(1)
      smallTicks += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${m % 2 === 1 ? '#dc2626' : '#334155'}" stroke-width="${m % 2 === 0 ? 1.3 : 1}"/>`
    }
    return {
      title: '机械停表读数：先看小盘过没过半分钟线！',
      note: '拖动总秒数，观察小盘红半线与大盘双圈读数',
      vb: '0 0 460 245',
      svg:
        '<rect x="0" y="0" width="460" height="245" fill="#f8fbfe"/>' +
        '<rect x="218" y="18" width="24" height="16" rx="4" fill="#64748b"/>' +
        '<circle cx="230" cy="132" r="96" fill="#fff" stroke="#1e5b88" stroke-width="3.5"/>' +
        bigTicks +
        '<circle cx="230" cy="98" r="30" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/>' +
        smallTicks +
        '<text x="230" y="79" font-size="8.5" fill="#475569" text-anchor="middle">0</text>' +
        '<text x="252" y="101" font-size="8" fill="#475569" text-anchor="middle">4</text>' +
        '<text x="208" y="101" font-size="8" fill="#475569" text-anchor="middle">11</text>' +
        '<line data-r="swMin" x1="230" y1="98" x2="230" y2="74" stroke="#dc2626" stroke-width="2.4" stroke-linecap="round"/>' +
        '<circle cx="230" cy="98" r="3" fill="#dc2626"/>' +
        '<line data-r="swSec" x1="230" y1="132" x2="230" y2="54" stroke="#1e5b88" stroke-width="2.6" stroke-linecap="round"/>' +
        '<circle cx="230" cy="132" r="4.5" fill="#1e5b88"/>' +
        '<rect x="342" y="48" width="106" height="84" rx="10" fill="#eef6fc" stroke="#b6d4eb"/>' +
        '<text x="395" y="69" font-size="10.5" fill="#1e5b88" text-anchor="middle" font-weight="700">小盘状态</text>' +
        '<text data-r="swHalf" x="395" y="93" font-size="12.5" fill="#dc2626" text-anchor="middle" font-weight="800">已过半线</text>' +
        '<text data-r="swRule" x="395" y="116" font-size="10.5" fill="#334155" text-anchor="middle">大盘读 30~60s</text>',
      ctrl:
        sliderHtml('sec', '总时间 t', '5', '240', '0.5', '157.5', ' s') +
        btnsHtml([['t1', '1分12.5秒(未过半)'], ['t2', '2分37.5秒(已过半)'], ['t3', '3分50.0秒']], 1) +
        '<div class="phy-out" data-r="out">2 min 37.5 s = 157.5 s</div>' +
        '<div class="phy-tip">停表口诀「先小后大，过半加三十」：小盘指针过了红色半分钟线，大盘就读 30~60 s 圈！</div>',
    }
  }

  if (key === 'mass') {
    return {
      title: '质量固有属性：50 g 到哪儿都是 50 g',
      note: '点按钮切换位置 / 形状 / 状态',
      vb: '0 0 460 236',
      svg:
        '<rect x="330" y="44" width="106" height="78" rx="10" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.6"/>' +
        '<text x="383" y="66" font-size="11" fill="#166534" text-anchor="middle">天平示数</text>' +
        '<text data-r="massG" x="383" y="94" font-size="22" font-weight="700" fill="#166534" text-anchor="middle">50 g</text>' +
        '<text data-r="massState" x="383" y="112" font-size="10.5" fill="#15803d" text-anchor="middle">在地球上</text>' +
        '<g data-r="massObj" transform="translate(110,82)">' +
        '<path data-r="massPath" d="M20 60 Q0 60 6 34 Q10 8 44 6 Q82 4 88 34 Q94 60 72 62 Z" fill="#94a3b8" stroke="#475569" stroke-width="2"/>' +
        '<text data-r="massObjTxt" x="48" y="40" font-size="12" fill="#fff" text-anchor="middle" font-weight="700">样品</text></g>' +
        '<text x="230" y="186" font-size="11.5" fill="#64748b" text-anchor="middle">质量是物体本身的属性：位置、形状、状态、温度改变，质量都不变。</text>' +
        '<text data-r="massW" x="230" y="216" font-size="13" fill="#1e5b88" text-anchor="middle" font-weight="700">重力 G = 0.49 N</text>',
      ctrl:
        btnsHtml([['earth', '放在地球'], ['moon', '带到月球'], ['flat', '压扁'], ['melt', '熔化成水']], 0) +
        '<div class="phy-out" data-r="out">质量 50 g 不变；重力 0.49 N（g = 9.8 N/kg）。</div>' +
        '<div class="phy-tip">天平调平“左偏右调”，称量“左物右码”，游码永远读左侧边缘刻度！</div>',
    }
  }

  if (key === 'motion_ref') {
    return {
      title: '参照物：谁动了？谁没动？',
      note: '切换假定不动的参照物',
      vb: '0 0 460 242',
      svg:
        '<rect x="0" y="0" width="460" height="96" fill="#e0f2fe"/>' +
        '<rect x="0" y="96" width="460" height="8" fill="#94a3b8"/>' +
        '<rect x="0" y="104" width="460" height="94" fill="#e2e8f0"/>' +
        '<g stroke="#cbd5e1" stroke-width="3" stroke-dasharray="18 18"><line x1="0" y1="158" x2="460" y2="158"/></g>' +
        '<g data-r="treeG"><rect x="58" y="96" width="8" height="52" fill="#92400e"/>' +
        '<circle cx="62" cy="82" r="28" fill="#16a34a"/><circle cx="44" cy="92" r="18" fill="#15803d"/><circle cx="82" cy="92" r="18" fill="#15803d"/>' +
        '<text x="62" y="128" font-size="11" fill="#fff" text-anchor="middle" font-weight="700">树</text></g>' +
        '<g data-r="carG"><rect x="130" y="80" width="176" height="62" rx="14" fill="#1e5b88"/>' +
        '<path d="M158 80 L178 48 L264 48 L286 80 Z" fill="#2b7cb3"/>' +
        '<rect x="184" y="54" width="34" height="24" rx="4" fill="#dbeafe"/>' +
        '<rect x="226" y="54" width="36" height="24" rx="4" fill="#dbeafe"/>' +
        '<circle cx="176" cy="144" r="15" fill="#1e293b"/><circle cx="176" cy="144" r="6.5" fill="#cbd5e1"/>' +
        '<circle cx="268" cy="144" r="15" fill="#1e293b"/><circle cx="268" cy="144" r="6.5" fill="#cbd5e1"/>' +
        '<circle cx="246" cy="68" r="8" fill="#fde68a"/>' +
        '<text x="218" y="118" font-size="11" fill="#dbeafe" text-anchor="middle">车上的乘客</text></g>' +
        '<text data-r="motionStatus" x="230" y="224" font-size="12.5" fill="#1e5b88" text-anchor="middle" font-weight="700">以地面为参照物：车是运动的，树是静止的。</text>',
      ctrl:
        btnsHtml([['ground', '以地面为参照'], ['car', '以车为参照'], ['tree', '以树为参照'], ['pause', '暂停动画']], 0) +
        '<div class="phy-out" data-r="out">车运动、树静止、乘客随车一起运动。</div>' +
        '<div class="phy-tip">选不同参照物结论不同，这就是运动和静止的相对性；同速同向才叫相对静止！</div>',
    }
  }

  if (key === 'speed_graph') {
    let grid = ''
    for (let i = 1; i <= 5; i++) grid += `<line x1="${70 + i * 70}" y1="226" x2="${70 + i * 70}" y2="38" stroke="#eef2f7"/>`
    for (let j = 1; j <= 5; j++) grid += `<line x1="70" y1="${226 - j * 32}" x2="420" y2="${226 - j * 32}" stroke="#eef2f7"/>`
    return {
      title: '速度公式与 s-t 图像实时联动',
      note: '拖动速度 v 和时间 t 看斜率与路程变化',
      vb: '0 0 460 258',
      svg:
        grid +
        '<line x1="70" y1="226" x2="430" y2="226" stroke="#334155" stroke-width="1.8"/>' +
        '<polygon points="430,226 422,222 422,230" fill="#334155"/>' +
        '<line x1="70" y1="226" x2="70" y2="32" stroke="#334155" stroke-width="1.8"/>' +
        '<polygon points="70,32 66,40 74,40" fill="#334155"/>' +
        '<text x="438" y="241" font-size="11.5" fill="#334155">t/s</text>' +
        '<text x="52" y="34" font-size="11.5" fill="#334155">s/m</text>' +
        '<text x="70" y="244" font-size="10.5" fill="#475569" text-anchor="middle">0</text>' +
        '<text x="140" y="244" font-size="10.5" fill="#475569" text-anchor="middle">1</text>' +
        '<text x="210" y="244" font-size="10.5" fill="#475569" text-anchor="middle">2</text>' +
        '<text x="280" y="244" font-size="10.5" fill="#475569" text-anchor="middle">3</text>' +
        '<text x="350" y="244" font-size="10.5" fill="#475569" text-anchor="middle">4</text>' +
        '<text x="420" y="244" font-size="10.5" fill="#475569" text-anchor="middle">5</text>' +
        '<text x="60" y="198" font-size="10.5" fill="#475569" text-anchor="end">2</text>' +
        '<text x="60" y="166" font-size="10.5" fill="#475569" text-anchor="end">4</text>' +
        '<text x="60" y="134" font-size="10.5" fill="#475569" text-anchor="end">6</text>' +
        '<text x="60" y="102" font-size="10.5" fill="#475569" text-anchor="end">8</text>' +
        '<text x="60" y="70" font-size="10.5" fill="#475569" text-anchor="end">10</text>' +
        '<line data-r="spLine" x1="70" y1="226" x2="280" y2="130" stroke="#1e5b88" stroke-width="2.6"/>' +
        '<line data-r="spH" x1="70" y1="226" x2="280" y2="226" stroke="#94a3b8" stroke-dasharray="4 3"/>' +
        '<line data-r="spV" x1="280" y1="226" x2="280" y2="130" stroke="#94a3b8" stroke-dasharray="4 3"/>' +
        '<circle data-r="spPt" cx="280" cy="130" r="5" fill="#dc2626"/>' +
        '<text data-r="spPtTxt" x="288" y="122" font-size="11.5" fill="#dc2626" font-weight="700">(3.0 s, 6.0 m)</text>',
      ctrl:
        sliderHtml('v', '速度 v', '0.5', '2.0', '0.1', '2.0', ' m/s') +
        sliderHtml('t', '时间 t', '0.5', '5.0', '0.1', '3.0', ' s') +
        '<div class="phy-out" data-r="out">s = v t = 2.0 × 3.0 = 6.0 m（v = 7.2 km/h）</div>' +
        '<div class="phy-tip">s-t 图中斜线越陡速度越大，水平线代表静止！1 m/s = 3.6 km/h。</div>',
    }
  }

  if (key === 'sound_prop') {
    return {
      title: '真空罩抽气实验：声音传播需要介质',
      note: '切换罩内空气稀薄程度',
      vb: '0 0 460 256',
      svg:
        '<rect x="0" y="0" width="460" height="256" fill="#f8fbfe"/>' +
        '<rect x="90" y="220" width="280" height="18" rx="6" fill="#94a3b8"/>' +
        '<path d="M130 220 L130 116 Q130 48 230 48 Q330 48 330 116 L330 220" fill="#e0f2fe" fill-opacity=".5" stroke="#1e5b88" stroke-width="3"/>' +
        '<rect x="214" y="40" width="32" height="12" rx="4" fill="#475569"/>' +
        '<path d="M204 190 Q204 136 230 136 Q256 136 256 190 Z" fill="#f59e0b" stroke="#b45309" stroke-width="2"/>' +
        '<circle cx="230" cy="196" r="7" fill="#92400e"/>' +
        '<g data-r="waves" fill="none" stroke="#dc2626" stroke-width="2.4">' +
        '<path d="M282 172 Q294 156 282 140" stroke-opacity=".95"/>' +
        '<path d="M298 180 Q316 156 298 132" stroke-opacity=".72"/>' +
        '<path d="M316 188 Q342 156 316 124" stroke-opacity=".48"/></g>' +
        '<text data-r="airTxt" x="100" y="34" font-size="12" fill="#1e5b88" font-weight="700">罩内：有空气</text>' +
        '<text data-r="waveTxt" x="342" y="212" font-size="11.5" fill="#dc2626" font-weight="700">声波清晰传出</text>',
      ctrl:
        btnsHtml([['air', '有空气'], ['pump', '不断抽气'], ['vac', '接近真空']], 0) +
        '<div class="phy-out" data-r="out">有空气：能听到清晰铃声，声波通过空气传播。</div>' +
        '<div class="phy-tip">实验现象是声音变小，经【科学推理法】得出“真空不能传声”；但光可以在真空中传播！</div>',
    }
  }

  if (key === 'sound_wave') {
    return {
      title: '示波器声波三特性：疏密看音调、高低看响度、形状看音色',
      note: '拖动频率与振幅、切换乐器音色',
      vb: '0 0 460 226',
      svg:
        '<rect x="34" y="36" width="392" height="146" fill="#fff" stroke="#cbd5e1" rx="8"/>' +
        '<line x1="34" y1="109" x2="426" y2="109" stroke="#cbd5e1" stroke-dasharray="4 3"/>' +
        '<path data-r="wavePath" d="" fill="none" stroke="#1e5b88" stroke-width="2.6" stroke-linejoin="round"/>' +
        '<text x="230" y="24" font-size="11" fill="#64748b" text-anchor="middle">相同时间：波峰疏密=音调（频率），上下起伏=响度（振幅），波形长相=音色</text>' +
        '<text data-r="waveInfo" x="230" y="206" font-size="12" fill="#1e5b88" text-anchor="middle" font-weight="700">频率 4 次/段 · 振幅 3 · 纯音</text>',
      ctrl:
        sliderHtml('freq', '频率（疏密→音调）', '2', '8', '1', '4', ' 次') +
        sliderHtml('amp', '振幅（高低→响度）', '1', '5', '0.5', '3', '') +
        btnsHtml([['pure', '纯音（音叉）'], ['piano', '钢琴音色'], ['violin', '小提琴音色']], 0) +
        '<div class="phy-out" data-r="out">频率高→音调高；振幅大→响度大；波形锯齿不同→音色不同。</div>',
    }
  }

  if (key === 'reflect') {
    let hatch = ''
    for (let x = 60; x <= 380; x += 40) hatch += `<line x1="${x}" y1="226" x2="${x - 10}" y2="242"/>`
    return {
      title: '光的反射定律：反射角 = 入射角（均相对法线！）',
      note: '拖动入射角或切换漫反射',
      vb: '0 0 460 262',
      svg:
        '<rect x="0" y="0" width="460" height="226" fill="#f8fbfe"/>' +
        '<rect x="0" y="226" width="460" height="36" fill="#cbd5e1"/>' +
        '<line x1="40" y1="226" x2="420" y2="226" stroke="#334155" stroke-width="2.5"/>' +
        `<g stroke="#94a3b8" stroke-width="1.2">${hatch}</g>` +
        '<g data-r="specG">' +
        '<line x1="230" y1="226" x2="230" y2="44" stroke="#64748b" stroke-width="1.4" stroke-dasharray="6 4"/>' +
        '<text x="238" y="54" font-size="11" fill="#64748b">法线</text>' +
        '<line data-r="inc" x1="126" y1="90" x2="230" y2="226" stroke="#dc2626" stroke-width="2.5"/>' +
        '<polygon data-r="incHead" points="" fill="#dc2626"/>' +
        '<line data-r="ref" x1="230" y1="226" x2="334" y2="90" stroke="#1e5b88" stroke-width="2.5"/>' +
        '<polygon data-r="refHead" points="" fill="#1e5b88"/>' +
        '<text data-r="incTxt" x="190" y="186" font-size="11.5" fill="#dc2626" text-anchor="middle" font-weight="700">入射角 30°</text>' +
        '<text data-r="refTxt" x="270" y="186" font-size="11.5" fill="#1e5b88" text-anchor="middle" font-weight="700">反射角 30°</text>' +
        '<text x="230" y="249" font-size="11" fill="#334155" text-anchor="middle">O</text></g>' +
        '<g data-r="diffG" style="display:none">' +
        '<path d="M40 226 L60 217 L80 226 L100 217 L120 226 L140 217 L160 226 L180 217 L200 226 L220 217 L240 226 L260 217 L280 226 L300 217 L320 226 L340 217 L360 226 L380 217 L400 226" fill="none" stroke="#334155" stroke-width="2.5"/>' +
        '<g stroke="#dc2626" stroke-width="1.8"><line x1="90" y1="36" x2="130" y2="219"/><line x1="150" y1="36" x2="190" y2="219"/><line x1="210" y1="36" x2="250" y2="219"/></g>' +
        '<g stroke="#1e5b88" stroke-width="1.8"><line x1="130" y1="219" x2="84" y2="112"/><line x1="190" y1="219" x2="188" y2="100"/><line x1="250" y1="219" x2="310" y2="124"/></g>' +
        '<text x="230" y="54" font-size="12" fill="#334155" text-anchor="middle" font-weight="700">漫反射射向四面八方，但每条光线仍严格遵循反射定律！</text></g>',
      ctrl:
        sliderHtml('ang', '入射角 i', '0', '80', '5', '30', '°') +
        btnsHtml([['spec', '镜面反射'], ['diff', '漫反射']], 0) +
        '<div class="phy-out" data-r="out">入射角 30°，反射角 30°，与镜面夹角 60°。</div>' +
        '<div class="phy-tip">警惕：与镜面夹角 α ≠ 入射角！永远用 90° − α 算入射角。</div>',
    }
  }

  if (key === 'mirror') {
    let mh = ''
    for (let y = 45; y <= 245; y += 28) mh += `<line x1="230" y1="${y}" x2="245" y2="${y - 10}"/>`
    return {
      title: '平面镜成像：等大、等距、垂直、正立虚像',
      note: '拖动物距，观察像大小始终不变',
      vb: '0 0 460 278',
      svg:
        '<rect x="0" y="0" width="460" height="278" fill="#f8fbfe"/>' +
        '<line x1="230" y1="28" x2="230" y2="262" stroke="#334155" stroke-width="3"/>' +
        `<g stroke="#94a3b8" stroke-width="1.2">${mh}</g>` +
        '<text x="242" y="22" font-size="11.5" fill="#334155" font-weight="700">薄玻璃板 / 平面镜 MN</text>' +
        '<line data-r="mConnect" x1="140" y1="126" x2="320" y2="126" stroke="#94a3b8" stroke-dasharray="5 4"/>' +
        '<line data-r="mUline" x1="140" y1="232" x2="230" y2="232" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="4 3"/>' +
        '<line data-r="mVline" x1="230" y1="250" x2="320" y2="250" stroke="#1e5b88" stroke-width="1.5" stroke-dasharray="4 3"/>' +
        '<line data-r="mObj" x1="140" y1="168" x2="140" y2="94" stroke="#dc2626" stroke-width="3.2"/>' +
        '<polygon data-r="mObjHead" points="" fill="#dc2626"/>' +
        '<text data-r="mObjLbl" x="140" y="186" font-size="12" fill="#dc2626" text-anchor="middle" font-weight="700">物 AB</text>' +
        '<line data-r="mImg" x1="320" y1="168" x2="320" y2="94" stroke="#1e5b88" stroke-width="2.5" stroke-dasharray="6 4"/>' +
        '<polygon data-r="mImgHead" points="" fill="#1e5b88"/>' +
        '<text data-r="mImgLbl" x="320" y="186" font-size="12" fill="#1e5b88" text-anchor="middle" font-weight="700">像 A′B′(虚)</text>' +
        '<text data-r="mDistTxt" x="230" y="216" font-size="12" fill="#0f766e" text-anchor="middle" font-weight="700">物距 u = 像距 v = 2.0 格</text>',
      ctrl:
        sliderHtml('dist', '物体到镜面距离 u', '1.0', '4.0', '0.5', '2.0', ' 格') +
        '<div class="phy-out" data-r="out">物距 = 像距 = 2.0 格；像与物间距 4.0 格；像大小绝不变！</div>' +
        '<div class="phy-tip">人走近镜子像大小不变（只是视角变大）；画虚像 A′B′ 必须用虚线！</div>',
    }
  }

  if (key === 'refract') {
    return {
      title: '光的折射规律：空气中的角永远大！',
      note: '拖动入射角，看折射角如何偏折',
      vb: '0 0 460 296',
      svg:
        '<rect x="0" y="0" width="460" height="152" fill="#eff6ff"/>' +
        '<rect x="0" y="152" width="460" height="144" fill="#bfdbfe"/>' +
        '<line x1="0" y1="152" x2="460" y2="152" stroke="#1e5b88" stroke-width="2"/>' +
        '<text x="16" y="28" font-size="12" fill="#1e5b88" font-weight="700">空气（角大）</text>' +
        '<text x="16" y="176" font-size="12" fill="#1e3a8a" font-weight="700">水 / 玻璃（角小）</text>' +
        '<line x1="230" y1="32" x2="230" y2="270" stroke="#64748b" stroke-width="1.4" stroke-dasharray="6 4"/>' +
        '<line data-r="rfInc" x1="140" y1="54" x2="230" y2="152" stroke="#dc2626" stroke-width="2.5"/>' +
        '<polygon data-r="rfIncHead" points="" fill="#dc2626"/>' +
        '<line data-r="rfRefr" x1="230" y1="152" x2="285" y2="262" stroke="#1e5b88" stroke-width="2.5"/>' +
        '<polygon data-r="rfRefrHead" points="" fill="#1e5b88"/>' +
        '<text data-r="rfITxt" x="205" y="124" font-size="11.5" fill="#dc2626" text-anchor="end" font-weight="700">i = 45°</text>' +
        '<text data-r="rfRTxt" x="244" y="186" font-size="11.5" fill="#1e5b88" text-anchor="start" font-weight="700">r = 32°</text>' +
        '<text data-r="rfNote" x="230" y="286" font-size="12" fill="#047857" text-anchor="middle" font-weight="700">空气斜射入水：折射角 &lt; 入射角（向法线偏折）</text>',
      ctrl:
        sliderHtml('ang', '空气中入射角 i', '0', '80', '5', '45', '°') +
        '<div class="phy-out" data-r="out">i = 45° → r ≈ 32°：空气中的角更大。</div>' +
        '<div class="phy-tip">岸上看水中鱼、水下看岸上树，经折射看到的虚像位置永远偏高！</div>',
    }
  }

  if (key === 'lens') {
    return {
      title: '凸透镜成像全区间动态光路（100% 必考压轴）',
      note: '拖动蜡烛物距 u，实时看实像/虚像与三条特殊光线',
      vb: '0 0 560 290',
      svg:
        '<rect x="0" y="0" width="560" height="290" fill="#fff"/>' +
        '<line x1="18" y1="160" x2="544" y2="160" stroke="#94a3b8" stroke-width="1.4"/>' +
        '<path d="M280 50 Q254 160 280 270 Q306 160 280 50 Z" fill="#dbeafe" stroke="#1e5b88" stroke-width="2.2" fill-opacity=".8"/>' +
        '<text x="280" y="40" font-size="11.5" fill="#1e5b88" text-anchor="middle" font-weight="700">凸透镜 O</text>' +
        '<g fill="#475569" font-size="11" text-anchor="middle">' +
        '<circle cx="244" cy="160" r="3"/><text x="244" y="179">F</text>' +
        '<circle cx="316" cy="160" r="3"/><text x="316" y="179">F′</text>' +
        '<circle cx="208" cy="160" r="3"/><text x="208" y="179">2F</text>' +
        '<circle cx="352" cy="160" r="3"/><text x="352" y="179">2F′</text></g>' +
        '<line data-r="lnObj" x1="172" y1="160" x2="172" y2="128" stroke="#dc2626" stroke-width="3.2"/>' +
        '<polygon data-r="lnObjHead" points="" fill="#dc2626"/>' +
        '<text data-r="lnObjTxt" x="172" y="116" font-size="11.5" fill="#dc2626" text-anchor="middle" font-weight="700">蜡烛</text>' +
        '<g data-r="lnImgG">' +
        '<line data-r="lnImg" x1="334" y1="160" x2="334" y2="192" stroke="#15803d" stroke-width="3.2"/>' +
        '<polygon data-r="lnImgHead" points="" fill="#15803d"/>' +
        '<text data-r="lnImgTxt" x="334" y="210" font-size="11.5" fill="#15803d" text-anchor="middle" font-weight="700">像</text></g>' +
        '<line data-r="lnR1a" x1="172" y1="128" x2="280" y2="128" stroke="#f59e0b" stroke-width="2"/>' +
        '<line data-r="lnR1b" x1="280" y1="128" x2="540" y2="300" stroke="#f59e0b" stroke-width="2"/>' +
        '<line data-r="lnR2" x1="172" y1="128" x2="540" y2="260" stroke="#0284c7" stroke-width="2"/>' +
        '<line data-r="lnD1" x1="280" y1="128" x2="100" y2="128" stroke="#f59e0b" stroke-width="1.6" stroke-dasharray="5 4"/>' +
        '<line data-r="lnD2" x1="280" y1="160" x2="100" y2="160" stroke="#0284c7" stroke-width="1.6" stroke-dasharray="5 4"/>' +
        '<text data-r="lnNoImg" x="420" y="76" font-size="12.5" fill="#b45309" text-anchor="middle" font-weight="700" style="display:none">u = f：平行光射出，不成像</text>',
      ctrl:
        sliderHtml('u', '物距 u（以 f 为单位）', '0.4', '4.0', '0.1', '3.0', ' f') +
        '<div class="phy-btnrow">' +
        '<button type="button" data-u="3.0" class="on">照相机(u&gt;2f)</button>' +
        '<button type="button" data-u="2.0">等大(u=2f)</button>' +
        '<button type="button" data-u="1.5">投影仪(f&lt;u&lt;2f)</button>' +
        '<button type="button" data-u="0.6">放大镜(u&lt;f)</button></div>' +
        '<div class="phy-out" data-r="out">u = 3.0f &gt; 2f → 倒立、缩小、实像（照相机）。</div>' +
        '<div class="phy-tip">口诀「一倍分虚实，二倍分大小，物近像远像变大」；遮住透镜一半像依然完整只是变暗！</div>',
    }
  }

  if (key === 'eye_water_lens') {
    // 上海 2025–2026 必考网红实验：水透镜注水/抽水模拟近视眼/远视眼与凹/凸透镜矫正
    return {
      title: '水透镜模拟眼睛：注水变近视、抽水变远视与镜片矫正',
      note: '切换眼球/水透镜状态并开关矫正眼镜',
      vb: '0 0 540 248',
      svg:
        '<rect x="0" y="0" width="540" height="248" fill="#f8fbfe"/>' +
        '<line x1="20" y1="124" x2="520" y2="124" stroke="#94a3b8" stroke-dasharray="4 3"/>' +
        // 眼球外壳 + 视网膜
        '<ellipse cx="360" cy="124" rx="112" ry="86" fill="#fff" stroke="#cbd5e1" stroke-width="2.5"/>' +
        '<path d="M448 56 Q486 124 448 192" fill="none" stroke="#dc2626" stroke-width="4"/>' +
        '<text x="488" y="128" font-size="11.5" fill="#dc2626" font-weight="700">视网膜</text>' +
        // 晶状体 / 水透镜
        '<ellipse data-r="ewLens" cx="272" cy="124" rx="14" ry="48" fill="#bfdbfe" stroke="#1e5b88" stroke-width="2.4"/>' +
        '<text x="272" y="64" font-size="11" fill="#1e5b88" text-anchor="middle" font-weight="700">晶状体 / 水透镜</text>' +
        // 矫正眼镜片（凹或凸）
        '<path data-r="ewGlass" d="" fill="#d1fae5" fill-opacity=".85" stroke="#059669" stroke-width="2.2" style="display:none"/>' +
        '<text data-r="ewGlassTxt" x="172" y="64" font-size="11" fill="#047857" text-anchor="middle" font-weight="700" style="display:none">矫正镜片</text>' +
        // 两束入射平行光与折射光路
        '<polyline data-r="ewTop" points="35,92 272,92 468,124" fill="none" stroke="#f59e0b" stroke-width="2.4"/>' +
        '<polyline data-r="ewBot" points="35,156 272,156 468,124" fill="none" stroke="#f59e0b" stroke-width="2.4"/>' +
        '<circle data-r="ewFocus" cx="468" cy="124" r="5.5" fill="#16a34a"/>' +
        '<text data-r="ewStatus" x="270" y="232" font-size="12.5" fill="#1e5b88" text-anchor="middle" font-weight="700">正常眼：平行光恰好会聚在视网膜上</text>',
      ctrl:
        btnsHtml([['normal', '正常眼（适中）'], ['myopia', '注水变厚（近视眼）'], ['hyper', '抽水变薄（远视眼）']], 1) +
        '<div class="phy-btnrow"><button type="button" data-act="toggleGlass">👓 戴上 / 摘下对应矫正眼镜</button></div>' +
        '<div class="phy-out" data-r="out">水透镜注水变厚 → 焦距变小 → 像成视网膜前方（近视眼），需配戴凹透镜发散矫正！</div>' +
        '<div class="phy-tip">六字神诀「近前凹，远后凸」：注水=变胖=折光太强=像在前→加凹透镜推回视网膜！</div>',
    }
  }

  if (key === 'gravity') {
    return {
      title: '重力 G = mg：方向永远竖直向下！',
      note: '拖动质量并切换地球/月球与斜面状态',
      vb: '0 0 460 250',
      svg:
        '<rect x="0" y="0" width="460" height="250" fill="#f8fbfe"/>' +
        '<rect x="0" y="210" width="460" height="40" fill="#e2e8f0"/>' +
        '<line x1="20" y1="210" x2="440" y2="210" stroke="#94a3b8" stroke-width="2"/>' +
        '<rect x="200" y="146" width="64" height="64" rx="8" fill="#bfdbfe" stroke="#1e5b88" stroke-width="2"/>' +
        '<text data-r="gMassTxt" x="232" y="184" font-size="13" fill="#1e3a8a" text-anchor="middle" font-weight="700">2.0 kg</text>' +
        '<circle cx="232" cy="178" r="4" fill="#dc2626"/>' +
        '<line data-r="gArrow" x1="232" y1="178" x2="232" y2="240" stroke="#dc2626" stroke-width="3"/>' +
        '<polygon data-r="gHead" points="" fill="#dc2626"/>' +
        '<text data-r="gTxt" x="248" y="236" font-size="12" fill="#dc2626" font-weight="700">G = 19.6 N，竖直向下</text>' +
        '<text data-r="gPlanet" x="320" y="42" font-size="12.5" fill="#1e5b88" font-weight="700">地球：g = 9.8 N/kg</text>' +
        '<text x="90" y="42" font-size="11.5" fill="#64748b">质量 m 不随星球变化</text>',
      ctrl:
        sliderHtml('m', '质量 m', '0.1', '5.0', '0.1', '2.0', ' kg') +
        btnsHtml([['earth', '地球 (9.8 N/kg)'], ['moon', '月球 (1.6 N/kg)']], 0) +
        '<div class="phy-out" data-r="out">G = mg = 2.0 × 9.8 = 19.6 N（方向竖直向下）。</div>' +
        '<div class="phy-tip">上海卷默认 g = 9.8 N/kg！斜面上的物体重力依然笔直竖直向下，绝不垂直斜面！</div>',
    }
  }

  if (key === 'resultant') {
    return {
      title: '同一直线二力合成与二力平衡',
      note: '拖动 F1、F2 并切换同向/反向，看何时 F合 = 0',
      vb: '0 0 460 242',
      svg:
        '<rect x="0" y="0" width="460" height="242" fill="#f8fbfe"/>' +
        '<rect x="0" y="192" width="460" height="50" fill="#e2e8f0"/>' +
        '<line x1="20" y1="192" x2="440" y2="192" stroke="#94a3b8" stroke-width="2"/>' +
        '<rect data-r="rsBlock" x="80" y="128" width="64" height="64" rx="8" fill="#bfdbfe" stroke="#1e5b88" stroke-width="2"/>' +
        '<text data-r="rsBlockTxt" x="112" y="166" font-size="12" fill="#1e3a8a" text-anchor="middle" font-weight="700">物块</text>' +
        '<line data-r="rsF1" x1="150" y1="142" x2="270" y2="142" stroke="#1e5b88" stroke-width="3"/>' +
        '<polygon data-r="rsF1H" points="" fill="#1e5b88"/>' +
        '<text data-r="rsF1T" x="230" y="134" font-size="11.5" fill="#1e5b88" text-anchor="middle" font-weight="700">F1</text>' +
        '<line data-r="rsF2" x1="150" y1="166" x2="270" y2="166" stroke="#ea580c" stroke-width="3"/>' +
        '<polygon data-r="rsF2H" points="" fill="#ea580c"/>' +
        '<text data-r="rsF2T" x="230" y="183" font-size="11.5" fill="#ea580c" text-anchor="middle" font-weight="700">F2</text>' +
        '<line data-r="rsFr" x1="112" y1="212" x2="220" y2="212" stroke="#15803d" stroke-width="3.2"/>' +
        '<polygon data-r="rsFrH" points="" fill="#15803d"/>' +
        '<text data-r="rsFrT" x="220" y="234" font-size="11.5" fill="#15803d" text-anchor="middle" font-weight="700">F合</text>' +
        '<text data-r="rsNote" x="230" y="28" font-size="12.5" fill="#1e3a5f" text-anchor="middle" font-weight="700">同向相加：F合 = F1 + F2</text>',
      ctrl:
        sliderHtml('f1', '力 F1', '0', '10', '1', '6', ' N') +
        sliderHtml('f2', '力 F2', '0', '10', '1', '4', ' N') +
        btnsHtml([['same', '同向（相加）'], ['opp', '反向（大减小）']], 0) +
        '<div class="phy-out" data-r="out">F合 = 6 + 4 = 10 N。</div>' +
        '<div class="phy-tip">调成“反向”且令 F1 = F2 时，F合 = 0 即二力平衡！竖直上抛上升合力 G+f，下落 G−f。</div>',
    }
  }

  if (key === 'friction') {
    return {
      title: '滑动摩擦力探究：只看压力与粗糙程度（与面积无关！）',
      note: '增减钩码、换接触面、切换平放/侧放',
      vb: '0 0 460 228',
      svg:
        '<rect x="0" y="0" width="460" height="228" fill="#f8fbfe"/>' +
        '<rect x="0" y="170" width="460" height="58" fill="#e2e8f0"/>' +
        '<line data-r="frSurface" x1="20" y1="170" x2="440" y2="170" stroke="#475569" stroke-width="3"/>' +
        '<g data-r="frTex" stroke="#94a3b8" stroke-width="1.6">' +
        '<line x1="30" y1="177" x2="46" y2="177"/><line x1="74" y1="177" x2="90" y2="177"/><line x1="118" y1="177" x2="134" y2="177"/>' +
        '<line x1="162" y1="177" x2="178" y2="177"/><line x1="206" y1="177" x2="222" y2="177"/><line x1="250" y1="177" x2="266" y2="177"/>' +
        '<line x1="294" y1="177" x2="310" y2="177"/><line x1="338" y1="177" x2="354" y2="177"/><line x1="382" y1="177" x2="398" y2="177"/></g>' +
        '<g data-r="frWeights" fill="#f59e0b" stroke="#b45309" stroke-width="1.2">' +
        '<rect x="88" y="102" width="40" height="10" rx="2"/><rect x="88" y="90" width="40" height="10" rx="2"/>' +
        '<rect x="88" y="78" width="40" height="10" rx="2"/><rect x="88" y="66" width="40" height="10" rx="2"/></g>' +
        '<rect data-r="frBlock" x="80" y="116" width="56" height="54" rx="6" fill="#bfdbfe" stroke="#1e5b88" stroke-width="2"/>' +
        '<text data-r="frBlockTxt" x="108" y="148" font-size="11.5" fill="#1e3a8a" text-anchor="middle" font-weight="700">木块</text>' +
        '<line data-r="frString" x1="136" y1="142" x2="206" y2="142" stroke="#475569" stroke-width="2"/>' +
        '<rect x="206" y="114" width="154" height="56" rx="8" fill="#fff" stroke="#1e5b88" stroke-width="2"/>' +
        '<text x="283" y="131" font-size="10.5" fill="#1e5b88" text-anchor="middle" font-weight="700">弹簧测力计（匀速拉）</text>' +
        '<rect x="220" y="139" width="124" height="18" rx="4" fill="#eff6ff" stroke="#bfdbfe"/>' +
        '<rect data-r="frBar" x="222" y="141" width="60" height="14" rx="3" fill="#1e5b88"/>' +
        '<text data-r="frRead" x="283" y="190" font-size="12" fill="#1e5b88" text-anchor="middle" font-weight="700">示数 = 2.0 N</text>' +
        '<text data-r="frAreaTxt" x="108" y="108" font-size="10.5" fill="#64748b" text-anchor="middle">平放（接触面积大）</text>' +
        '<text x="230" y="26" font-size="12" fill="#334155" text-anchor="middle" font-weight="700">水平匀速拉动：二力平衡 f滑 = F拉</text>',
      ctrl:
        sliderHtml('press', '压力档位（木块+钩码）', '1', '5', '1', '2', ' 档') +
        btnsHtml([['smooth', '光滑木板'], ['normal', '普通棉布'], ['rough', '粗糙毛巾']], 1) +
        '<div class="phy-btnrow"><button type="button" data-act="area">🔄 切换平放 / 侧放（改变接触面积）</button></div>' +
        '<div class="phy-out" data-r="out">压力越大、接触面越粗糙，滑动摩擦力越大；改接触面积示数纹丝不动！</div>',
    }
  }

  // inertia (default fallback)
  return {
    title: '惯性与牛顿第一定律：急刹前倾、猛起步后仰',
    note: '点击按钮模拟公交车运动状态突变',
    vb: '0 0 460 220',
    svg:
      '<rect x="0" y="0" width="460" height="220" fill="#f8fbfe"/>' +
      '<rect x="0" y="178" width="460" height="42" fill="#e2e8f0"/>' +
      '<line x1="20" y1="178" x2="440" y2="178" stroke="#94a3b8" stroke-width="2"/>' +
      '<rect x="96" y="62" width="268" height="92" rx="16" fill="#1e5b88"/>' +
      '<rect x="112" y="76" width="70" height="42" rx="6" fill="#dbeafe"/>' +
      '<rect x="192" y="76" width="70" height="42" rx="6" fill="#dbeafe"/>' +
      '<rect x="272" y="76" width="76" height="42" rx="6" fill="#dbeafe"/>' +
      '<circle cx="144" cy="158" r="18" fill="#1e293b"/><circle cx="144" cy="158" r="8" fill="#cbd5e1"/>' +
      '<circle cx="316" cy="158" r="18" fill="#1e293b"/><circle cx="316" cy="158" r="8" fill="#cbd5e1"/>' +
      '<text x="110" y="54" font-size="12" fill="#1e3a8a" font-weight="700">公交车（向右行驶 →）</text>' +
      '<g data-r="passengerG" class="phy-passenger">' +
      '<circle cx="230" cy="102" r="12" fill="#fde68a" stroke="#b45309" stroke-width="1.6"/>' +
      '<rect x="220" y="114" width="20" height="34" rx="6" fill="#f97316"/>' +
      '<line x1="224" y1="148" x2="220" y2="178" stroke="#7c2d12" stroke-width="5"/>' +
      '<line x1="236" y1="148" x2="240" y2="178" stroke="#7c2d12" stroke-width="5"/></g>' +
      '<text data-r="inStatus" x="230" y="208" font-size="12" fill="#1e3a5f" text-anchor="middle" font-weight="700">匀速行驶：乘客随车一起匀速运动，直立。</text>',
    ctrl:
      btnsHtml([['start', '突然启动 / 被追尾'], ['brake', '紧急刹车'], ['steady', '匀速行驶']], 2) +
      '<div class="phy-out" data-r="out">匀速行驶：人直立。</div>' +
      '<div class="phy-tip">严禁说“受到惯性力”！惯性是固有属性，大小只由质量决定，与速度无关。</div>',
  }
}

const spec = computed(() => buildDemoSpec(props.demoKey || 'lens'))

function bindInteractive(box, key) {
  stopAnim()
  if (!box) return
  const q = (r) => box.querySelector(`[data-r="${r}"]`)
  const qa = (sel) => Array.from(box.querySelectorAll(sel))
  const pick = (btn) => {
    const p = btn.parentNode
    if (!p) return
    Array.from(p.querySelectorAll('button')).forEach((b) => b.classList.remove('on'))
    btn.classList.add('on')
  }
  const headPts = (x1, y1, x2, y2, s = 9) => {
    const a = Math.atan2(y2 - y1, x2 - x1)
    const p1 = [x2 - s * Math.cos(a - 0.42), y2 - s * Math.sin(a - 0.42)]
    const p2 = [x2 - s * Math.cos(a + 0.42), y2 - s * Math.sin(a + 0.42)]
    return [x2, y2, p1[0], p1[1], p2[0], p2[1]].map((v) => v.toFixed(1)).join(' ')
  }
  const setLine = (el, x1, y1, x2, y2) => {
    if (!el) return
    el.setAttribute('x1', x1)
    el.setAttribute('y1', y1)
    el.setAttribute('x2', x2)
    el.setAttribute('y2', y2)
  }
  const setArrow = (lEl, hEl, x1, y1, x2, y2, s = 9) => {
    if (!lEl || !hEl) return
    setLine(lEl, x1, y1, x2, y2)
    const d = Math.hypot(x2 - x1, y2 - y1)
    if (d < 1.5) hEl.style.display = 'none'
    else {
      hEl.style.display = ''
      hEl.setAttribute('points', headPts(x1, y1, x2, y2, s))
    }
  }
  const setText = (el, t) => { if (el) el.textContent = t }
  const show = (el, v) => { if (el) el.style.display = v ? '' : 'none' }

  if (key === 'ruler') {
    const r = q('len'), out = q('out'), obj = q('rulerObj'), el = q('rulerEndLine'), et = q('rulerEndTxt'), v = q('lenVal')
    const upd = () => {
      const len = parseFloat(r.value)
      const xEnd = 104 + len * 44
      obj.setAttribute('width', (len * 44).toFixed(1))
      setLine(el, xEnd, 30, xEnd, 78)
      et.setAttribute('x', xEnd)
      et.textContent = `右端 ${(1 + len).toFixed(2)} cm`
      setText(v, `${len.toFixed(2)} cm`)
      setText(out, `长度 = ${(1 + len).toFixed(2)} − 1.00 = ${len.toFixed(2)} cm（精确到 0.01 cm）`)
    }
    r.addEventListener('input', upd)
    upd()
  } else if (key === 'stopwatch') {
    const r = q('sec'), out = q('out'), mHand = q('swMin'), sHand = q('swSec'), halfEl = q('swHalf'), ruleEl = q('swRule'), valEl = q('secVal')
    const upd = () => {
      const total = parseFloat(r.value)
      const mins = Math.floor(total / 60)
      const rem = total - mins * 60
      const overHalf = rem >= 30
      const mAng = ((total / 60) / 15) * 2 * Math.PI - Math.PI / 2
      const sAng = ((rem % 30) / 30) * 2 * Math.PI - Math.PI / 2
      setLine(mHand, 230, 98, (230 + 22 * Math.cos(mAng)).toFixed(1), (98 + 22 * Math.sin(mAng)).toFixed(1))
      setLine(sHand, 230, 132, (230 + 76 * Math.cos(sAng)).toFixed(1), (132 + 76 * Math.sin(sAng)).toFixed(1))
      setText(valEl, `${total.toFixed(1)} s`)
      setText(halfEl, overHalf ? '已过半线 (+30s)' : '未过半线')
      halfEl.setAttribute('fill', overHalf ? '#dc2626' : '#15803d')
      setText(ruleEl, overHalf ? '大盘读 30~60 s' : '大盘读 0~30 s')
      setText(out, `小盘 ${mins} min（${overHalf ? '已过半线' : '未过半线'}）+ 大盘 ${rem.toFixed(1)} s = ${total.toFixed(1)} s`)
    }
    r.addEventListener('input', upd)
    const presets = { t1: 72.5, t2: 157.5, t3: 230.0 }
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        pick(b)
        r.value = presets[b.getAttribute('data-act')]
        upd()
      })
    })
    upd()
  } else if (key === 'mass') {
    const out = q('out'), gEl = q('massG'), stEl = q('massState'), wEl = q('massW'), path = q('massPath'), txt = q('massObjTxt')
    const st = {
      earth: { g: '50 g', state: '在地球上', w: '重力 G = 0.49 N', out: '质量 50 g 不变；重力 0.49 N（g = 9.8 N/kg）。', fill: '#94a3b8', stroke: '#475569', d: 'M20 60 Q0 60 6 34 Q10 8 44 6 Q82 4 88 34 Q94 60 72 62 Z', txt: '样品' },
      moon: { g: '50 g', state: '带到月球', w: '重力 G ≈ 0.08 N', out: '位置变到月球，质量仍是 50 g 不变！变小的只是重力。', fill: '#94a3b8', stroke: '#475569', d: 'M20 60 Q0 60 6 34 Q10 8 44 6 Q82 4 88 34 Q94 60 72 62 Z', txt: '样品' },
      flat: { g: '50 g', state: '压扁变形', w: '重力 G = 0.49 N', out: '形状变了，所含物质没少，质量仍是 50 g 不变！', fill: '#94a3b8', stroke: '#475569', d: 'M4 48 Q8 24 48 24 Q88 24 92 48 Q88 64 48 64 Q8 64 4 48 Z', txt: '样品' },
      melt: { g: '50 g', state: '熔化成水', w: '重力 G = 0.49 N', out: '固态变液态（状态变了），质量仍是 50 g 不变！', fill: '#60a5fa', stroke: '#1e5b88', d: 'M10 54 Q4 42 26 40 Q40 28 62 36 Q86 34 88 48 Q92 60 66 62 Q36 68 10 54 Z', txt: '水' },
    }
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        pick(b)
        const d = st[b.getAttribute('data-act')]
        setText(gEl, d.g); setText(stEl, d.state); setText(wEl, d.w); setText(txt, d.txt); setText(out, d.out)
        path.setAttribute('d', d.d); path.setAttribute('fill', d.fill); path.setAttribute('stroke', d.stroke)
      })
    })
  } else if (key === 'motion_ref') {
    const car = q('carG'), status = q('motionStatus'), out = q('out')
    let ref = 'ground', paused = false, t = 0
    const txt = {
      ground: ['以地面为参照物：车是运动的，树是静止的。', '车运动、树静止、乘客随车一起运动。'],
      car: ['以车为参照物：车和乘客静止，树在向后运动。', '司机看到路边树往后退，就是选了车当参照物！'],
      tree: ['以树为参照物：车向前运动，树静止。', '树与地面相对静止，结论与选地面相同。'],
    }
    const apply = () => { setText(status, txt[ref][0]); setText(out, txt[ref][1]) }
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        const a = b.getAttribute('data-act')
        if (a === 'pause') {
          paused = !paused
          b.textContent = paused ? '继续动画' : '暂停动画'
          b.classList.toggle('on', paused)
        } else {
          ref = a; pick(b); apply()
        }
      })
    })
    const tick = () => {
      if (!paused) {
        t += 16
        const dx = 65 * Math.sin(t / 1100)
        car.setAttribute('transform', `translate(${dx.toFixed(1)},0)`)
      }
      rafId = requestAnimationFrame(tick)
    }
    apply()
    rafId = requestAnimationFrame(tick)
  } else if (key === 'speed_graph') {
    const vR = q('v'), tR = q('t'), out = q('out'), lEl = q('spLine'), hEl = q('spH'), vEl = q('spV'), pt = q('spPt'), ptT = q('spPtTxt')
    const upd = () => {
      const v = parseFloat(vR.value), t = parseFloat(tR.value), s = v * t
      const x = 70 + t * 70, y = 226 - s * 16
      setLine(lEl, 70, 226, x, y); setLine(hEl, 70, 226, x, 226); setLine(vEl, x, 226, x, y)
      pt.setAttribute('cx', x); pt.setAttribute('cy', y)
      ptT.setAttribute('x', Math.min(x + 8, 368)); ptT.setAttribute('y', Math.max(y - 8, 48))
      ptT.textContent = `(${t.toFixed(1)} s, ${s.toFixed(1)} m)`
      setText(q('vVal'), `${v.toFixed(1)} m/s`); setText(q('tVal'), `${t.toFixed(1)} s`)
      setText(out, `s = v·t = ${v.toFixed(1)} × ${t.toFixed(1)} = ${s.toFixed(1)} m（合 v = ${(v * 3.6).toFixed(1)} km/h）`)
    }
    vR.addEventListener('input', upd); tR.addEventListener('input', upd); upd()
  } else if (key === 'sound_prop') {
    const waves = q('waves'), airTxt = q('airTxt'), waveTxt = q('waveTxt'), out = q('out')
    const st = {
      air: ['罩内：有空气', '声波清晰传出', '有空气：能听到铃声，声波通过空气传播。', '', '#dc2626', '1'],
      pump: ['罩内：空气变稀薄', '铃声越来越小', '抽气中：介质变稀薄，声音逐渐变小。', '', '#d97706', '0.35'],
      vac: ['罩内：接近真空', '几乎听不到铃声', '接近真空：铃声几乎消失 → 推理：真空不能传声！', 'none', '#64748b', '0'],
    }
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        pick(b)
        const d = st[b.getAttribute('data-act')]
        setText(airTxt, d[0]); setText(waveTxt, d[1]); waveTxt.setAttribute('fill', d[4])
        setText(out, d[2]); waves.style.display = d[3]; waves.style.opacity = d[5]
      })
    })
  } else if (key === 'sound_wave') {
    const fR = q('freq'), aR = q('amp'), path = q('wavePath'), out = q('out'), info = q('waveInfo')
    let timbre = 'pure'
    const names = { pure: '纯音', piano: '钢琴', violin: '小提琴' }
    const wf = (th) =>
      timbre === 'piano'
        ? (Math.sin(th) + 0.45 * Math.sin(2 * th) + 0.2 * Math.sin(3 * th)) / 1.65
        : timbre === 'violin'
          ? (Math.sin(th) + 0.5 * Math.sin(3 * th) + 0.25 * Math.sin(5 * th)) / 1.75
          : Math.sin(th)
    const upd = () => {
      const f = parseInt(fR.value, 10), amp = parseFloat(aR.value), A = 8 + amp * 9
      const d = []
      for (let x = 40; x <= 420; x += 2) {
        const th = (2 * Math.PI * f * (x - 40)) / 380
        d.push(`${x === 40 ? 'M' : 'L'}${x} ${(109 - A * wf(th)).toFixed(1)}`)
      }
      path.setAttribute('d', d.join(' '))
      setText(q('freqVal'), `${f} 次`); setText(q('ampVal'), String(amp))
      setText(info, `频率 ${f} 次/段（${f >= 5 ? '音调高' : '音调低'}）· 振幅 ${amp}（${amp >= 3 ? '响度大' : '响度小'}）· ${names[timbre]}`)
      setText(out, `波峰越密频率越高→音调越高；波幅越高→响度越大；波形形状→${names[timbre]}音色。`)
    }
    fR.addEventListener('input', upd); aR.addEventListener('input', upd)
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => { pick(b); timbre = b.getAttribute('data-act'); upd() })
    })
    upd()
  } else if (key === 'reflect') {
    const aR = q('ang'), out = q('out'), specG = q('specG'), diffG = q('diffG')
    const inc = q('inc'), incH = q('incHead'), ref = q('ref'), refH = q('refHead'), incT = q('incTxt'), refT = q('refTxt')
    let mode = 'spec'
    const upd = () => {
      const a = parseFloat(aR.value), rad = (a * Math.PI) / 180, L = 148
      setArrow(inc, incH, 230 - L * Math.sin(rad), 226 - L * Math.cos(rad), 230, 226, 10)
      setArrow(ref, refH, 230, 226, 230 + L * Math.sin(rad), 226 - L * Math.cos(rad), 10)
      setText(incT, `入射角 ${a}°`); setText(refT, `反射角 ${a}°`)
      incT.setAttribute('x', Math.max(106, 230 - 36 - 20 * Math.sin(rad)))
      refT.setAttribute('x', Math.min(354, 230 + 36 + 20 * Math.sin(rad)))
      setText(q('angVal'), `${a}°`)
      setText(out, mode === 'spec'
        ? `入射角 ${a}°，反射角 ${a}°（与镜面夹角 ${90 - a}°）${a === 0 ? '——垂直入射原路返回！' : ''}`
        : '漫反射射向各个方向，但每一条光线仍严格遵循反射定律！')
    }
    aR.addEventListener('input', upd)
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        mode = b.getAttribute('data-act'); pick(b)
        show(specG, mode === 'spec'); show(diffG, mode === 'diff')
        aR.disabled = mode === 'diff'; upd()
      })
    })
    upd()
  } else if (key === 'mirror') {
    const dR = q('dist'), out = q('out')
    const obj = q('mObj'), objH = q('mObjHead'), objL = q('mObjLbl')
    const img = q('mImg'), imgH = q('mImgHead'), imgL = q('mImgLbl')
    const con = q('mConnect'), uL = q('mUline'), vL = q('mVline'), distTxt = q('mDistTxt')
    const upd = () => {
      const d = parseFloat(dR.value), px = d * 44, xo = 230 - px, xi = 230 + px
      setArrow(obj, objH, xo, 168, xo, 94, 11)
      setArrow(img, imgH, xi, 168, xi, 94, 11)
      objL.setAttribute('x', xo); imgL.setAttribute('x', xi)
      setLine(con, xo, 126, xi, 126); setLine(uL, xo, 232, 230, 232); setLine(vL, 230, 250, xi, 250)
      setText(distTxt, `物距 u = 像距 v = ${d.toFixed(1)} 格（人像间距 ${(2 * d).toFixed(1)} 格）`)
      setText(q('distVal'), `${d.toFixed(1)} 格`)
      setText(out, `u = v = ${d.toFixed(1)} 格；像与物大小始终相等，绝不随靠近镜子而变大！`)
    }
    dR.addEventListener('input', upd); upd()
  } else if (key === 'refract') {
    const aR = q('ang'), out = q('out'), inc = q('rfInc'), incH = q('rfIncHead'), refr = q('rfRefr'), refrH = q('rfRefrHead')
    const iT = q('rfITxt'), rT = q('rfRTxt'), note = q('rfNote')
    const upd = () => {
      const i = parseFloat(aR.value), ir = (i * Math.PI) / 180
      const r = Math.asin(Math.sin(ir) / 1.33), rd = (r * 180) / Math.PI
      setArrow(inc, incH, 230 - 140 * Math.sin(ir), 152 - 140 * Math.cos(ir), 230, 152, 10)
      setArrow(refr, refrH, 230, 152, 230 + 135 * Math.sin(r), 152 + 135 * Math.cos(r), 10)
      setText(iT, `i = ${i}°`); setText(rT, `r = ${rd.toFixed(0)}°`); setText(q('angVal'), `${i}°`)
      setText(note, i === 0 ? '垂直入射：i = r = 0°，传播方向不变' : `空气角(${i}°) > 水中角(${rd.toFixed(0)}°)，空气中的角永远大！`)
      setText(out, i === 0 ? '垂直入射方向不变。' : `空气入射角 ${i}° → 水中折射角约 ${rd.toFixed(0)}°（向法线偏折）。`)
    }
    aR.addEventListener('input', upd); upd()
  } else if (key === 'lens') {
    const uR = q('u'), out = q('out')
    const objL = q('lnObj'), objH = q('lnObjHead'), objT = q('lnObjTxt')
    const imgG = q('lnImgG'), imgL = q('lnImg'), imgH = q('lnImgHead'), imgT = q('lnImgTxt')
    const r1a = q('lnR1a'), r1b = q('lnR1b'), r2 = q('lnR2'), d1 = q('lnD1'), d2 = q('lnD2'), noImg = q('lnNoImg')
    const lx = 280, ay = 160, fpx = 36, oH = 32, xMax = 540
    const upd = () => {
      const u = parseFloat(uR.value), xo = lx - u * fpx, yt = ay - oH
      setText(q('uVal'), `${u.toFixed(1)} f`)
      setArrow(objL, objH, xo, ay, xo, yt, 11)
      objT.setAttribute('x', xo); objT.setAttribute('y', yt - 8)
      setLine(r1a, xo, yt, lx, yt)
      const slope1 = (ay - yt) / fpx
      setLine(r1b, lx, yt, xMax, ay + (xMax - (lx + fpx)) * slope1)
      const slope2 = (ay - yt) / (lx - xo)
      setLine(r2, xo, yt, xMax, ay + (xMax - lx) * slope2)
      if (Math.abs(u - 1) < 0.22) {
        show(imgG, false); show(d1, false); show(d2, false); show(noImg, true)
        setText(out, 'u ≈ f：折射光平行射出，不成像（探照灯/平行光源原理）。')
        return
      }
      show(noImg, false); show(imgG, true)
      const vf = u / (u - 1), xi = lx + vf * fpx, hI = oH * Math.abs(vf / u)
      const yi = vf > 0 ? ay + hI : ay - hI
      setArrow(imgL, imgH, xi, ay, xi, yi, 11)
      imgT.setAttribute('x', xi); imgT.setAttribute('y', yi < ay ? Math.max(16, yi - 9) : Math.min(282, yi + 16))
      if (vf < 0) {
        show(d1, true); show(d2, true)
        setLine(d1, lx, yt, xi, yi); setLine(d2, lx, ay, xi, yi)
      } else {
        show(d1, false); show(d2, false)
      }
      const nat = u < 1 ? '正立、放大、虚像（放大镜）' : Math.abs(u - 2) < 0.06 ? '倒立、等大、实像（u=v=2f 测焦距）' : u < 2 ? '倒立、放大、实像（投影仪）' : '倒立、缩小、实像（照相机）'
      setText(out, `u = ${u.toFixed(1)}f，v = ${Math.abs(vf).toFixed(1)}f${vf < 0 ? '（虚像同侧）' : ''} → ${nat}`)
    }
    uR.addEventListener('input', () => { upd(); qa('[data-u]').forEach((b) => b.classList.remove('on')) })
    qa('[data-u]').forEach((b) => { b.addEventListener('click', () => { uR.value = b.getAttribute('data-u'); pick(b); upd() }) })
    upd()
  } else if (key === 'eye_water_lens') {
    const lensEl = q('ewLens'), glassEl = q('ewGlass'), glassTxt = q('ewGlassTxt')
    const topP = q('ewTop'), botP = q('ewBot'), foc = q('ewFocus'), stEl = q('ewStatus'), out = q('out')
    let mode = 'myopia', glassOn = false
    const upd = () => {
      const rx = mode === 'myopia' ? 22 : mode === 'hyper' ? 9 : 14
      lensEl.setAttribute('rx', rx)
      const useGlass = glassOn && mode !== 'normal'
      show(glassEl, useGlass); show(glassTxt, useGlass)
      let fx = mode === 'myopia' ? 392 : mode === 'hyper' ? 506 : 466
      if (useGlass) {
        fx = 466
        if (mode === 'myopia') {
          glassEl.setAttribute('d', 'M162 76 L182 76 Q174 124 182 172 L162 172 Q170 124 162 76 Z')
          setText(glassTxt, '凹透镜（近视镜）')
          topP.setAttribute('points', '35,96 172,96 272,82 466,124')
          botP.setAttribute('points', '35,152 172,152 272,166 466,124')
        } else {
          glassEl.setAttribute('d', 'M172 76 Q158 124 172 172 Q186 124 172 76 Z')
          setText(glassTxt, '凸透镜（远视/老花镜）')
          topP.setAttribute('points', '35,88 172,88 272,102 466,124')
          botP.setAttribute('points', '35,160 172,160 272,146 466,124')
        }
      } else {
        topP.setAttribute('points', `35,92 272,92 ${fx},124`)
        botP.setAttribute('points', `35,156 272,156 ${fx},124`)
      }
      foc.setAttribute('cx', fx)
      foc.setAttribute('fill', Math.abs(fx - 466) < 4 ? '#16a34a' : '#dc2626')
      if (mode === 'normal') {
        setText(stEl, '正常眼：晶状体厚薄适中，像正好落在视网膜上')
        setText(out, '正常眼折光正常，物体在视网膜上成倒立、缩小的实像。')
      } else if (mode === 'myopia') {
        setText(stEl, useGlass ? '✅ 戴凹透镜发散后，像刚好后移回视网膜上！' : '❌ 注水变厚（近视眼）：焦距变小，像提前成在视网膜前方')
        setText(out, useGlass ? '凹透镜先发散光线，推迟会聚，使清晰的像刚好后移回视网膜上！' : '向水透镜注水→变厚→焦距变小→折光太强→像成在视网膜【前】方（近视眼）。')
      } else {
        setText(stEl, useGlass ? '✅ 戴凸透镜会聚后，像刚好前移回视网膜上！' : '❌ 抽水变薄（远视眼）：焦距变大，像推迟成在视网膜后方')
        setText(out, useGlass ? '凸透镜先会聚光线，提前会聚，使清晰的像刚好前移回视网膜上！' : '从水透镜抽水→变薄→焦距变大→折光太弱→像成在视网膜【后】方（远视眼）。')
      }
    }
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        const a = b.getAttribute('data-act')
        if (a === 'toggleGlass') {
          glassOn = !glassOn
          b.classList.toggle('on', glassOn)
          upd()
        } else {
          mode = a; pick(b); upd()
        }
      })
    })
    upd()
  } else if (key === 'gravity') {
    const mR = q('m'), out = q('out'), aEl = q('gArrow'), hEl = q('gHead'), gT = q('gTxt'), pT = q('gPlanet'), mT = q('gMassTxt')
    let g = 9.8, name = '地球'
    const upd = () => {
      const m = parseFloat(mR.value), G = m * g, len = 14 + Math.min(G / 49, 1) * 52
      setArrow(aEl, hEl, 232, 178, 232, 178 + len, 10)
      gT.setAttribute('y', Math.min(244, 178 + len + 4))
      setText(gT, `G = ${G.toFixed(1)} N，竖直向下`)
      setText(pT, `${name}：g = ${g} N/kg`); setText(mT, `${m.toFixed(1)} kg`); setText(q('mVal'), `${m.toFixed(1)} kg`)
      setText(out, `G = mg = ${m.toFixed(1)} × ${g} = ${G.toFixed(1)} N（质量 ${m.toFixed(1)} kg 不变，重力随 g 改变）`)
    }
    mR.addEventListener('input', upd)
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        pick(b)
        if (b.getAttribute('data-act') === 'moon') { g = 1.6; name = '月球' } else { g = 9.8; name = '地球' }
        upd()
      })
    })
    upd()
  } else if (key === 'resultant') {
    const f1R = q('f1'), f2R = q('f2'), out = q('out'), blk = q('rsBlock'), blkT = q('rsBlockTxt')
    const f1 = q('rsF1'), f1H = q('rsF1H'), f1T = q('rsF1T'), f2 = q('rsF2'), f2H = q('rsF2H'), f2T = q('rsF2T')
    const fr = q('rsFr'), frH = q('rsFrH'), frT = q('rsFrT'), note = q('rsNote')
    let mode = 'same'
    const upd = () => {
      const a = parseFloat(f1R.value), b = parseFloat(f2R.value), k = 11.5
      setText(q('f1Val'), `${a} N`); setText(q('f2Val'), `${b} N`)
      if (mode === 'same') {
        blk.setAttribute('x', 80); blkT.setAttribute('x', 112)
        setArrow(f1, f1H, 152, 142, 152 + a * k, 142, 10); setArrow(f2, f2H, 152, 166, 152 + b * k, 166, 10)
        f1T.setAttribute('x', Math.min(400, 152 + (a * k) / 2)); f2T.setAttribute('x', Math.min(400, 152 + (b * k) / 2))
        setText(f1T, `F1 = ${a} N`); setText(f2T, `F2 = ${b} N`)
        const F = a + b
        setArrow(fr, frH, 112, 212, 112 + F * k, 212, 11)
        frT.setAttribute('x', 112 + (F * k) / 2); setText(frT, `F合 = ${F} N`)
        setText(note, `同向相加：F合 = F1 + F2 = ${F} N`)
        setText(out, `F合 = ${a} + ${b} = ${F} N，方向与 F1、F2 相同。`)
      } else {
        blk.setAttribute('x', 198); blkT.setAttribute('x', 230)
        setArrow(f1, f1H, 268, 142, 268 + a * k, 142, 10); setArrow(f2, f2H, 192, 166, 192 - b * k, 166, 10)
        f1T.setAttribute('x', Math.min(410, 268 + (a * k) / 2)); f2T.setAttribute('x', Math.max(60, 192 - (b * k) / 2))
        setText(f1T, `F1 = ${a} N`); setText(f2T, `F2 = ${b} N`)
        const diff = a - b, F = Math.abs(diff)
        if (F < 0.1) {
          setArrow(fr, frH, 230, 212, 230, 212, 11)
          frT.setAttribute('x', 230); setText(frT, 'F合 = 0（二力平衡！）')
          setText(note, '反向且等大：F合 = 0（物体处于平衡状态！）')
          setText(out, `F1 = F2 = ${a} N 且反向共线 → F合 = 0，满足二力平衡条件！`)
        } else {
          const dir = diff > 0 ? 1 : -1
          setArrow(fr, frH, 230, 212, 230 + dir * F * k, 212, 11)
          frT.setAttribute('x', 230 + (dir * F * k) / 2); setText(frT, `F合 = ${F} N`)
          setText(note, `反向相减：F合 = |F1 − F2| = ${F} N（方向随较大力）`)
          setText(out, `F合 = |${a} − ${b}| = ${F} N，方向与较大的 F${diff > 0 ? '1' : '2'} 相同。`)
        }
      }
    }
    f1R.addEventListener('input', upd); f2R.addEventListener('input', upd)
    qa('button[data-act]').forEach((b) => { b.addEventListener('click', () => { mode = b.getAttribute('data-act'); pick(b); upd() }) })
    upd()
  } else if (key === 'friction') {
    const pR = q('press'), out = q('out'), blk = q('frBlock'), blkT = q('frBlockTxt'), strEl = q('frString')
    const wts = qa('[data-r="frWeights"] rect'), bar = q('frBar'), rd = q('frRead'), aTxt = q('frAreaTxt'), tex = q('frTex'), surf = q('frSurface')
    let fac = 1.0, rName = '普通棉布', area = 0
    const fmap = { smooth: 0.5, normal: 1.0, rough: 1.6 }, nmap = { smooth: '光滑木板', normal: '普通棉布', rough: '粗糙毛巾' }
    const upd = () => {
      const p = parseInt(pR.value, 10), f = p * fac
      wts.forEach((w, i) => { w.style.display = i < p - 1 ? '' : 'none' })
      setText(q('pressVal'), `${p} 档`); setText(rd, `示数 = ${f.toFixed(1)} N`)
      bar.setAttribute('width', Math.max(6, Math.min(118, (f / 8) * 118)))
      const w = area ? 34 : 56, h = area ? 70 : 54, x = 108 - w / 2, y = 170 - h
      blk.setAttribute('x', x); blk.setAttribute('y', y); blk.setAttribute('width', w); blk.setAttribute('height', h)
      blkT.setAttribute('x', 108); blkT.setAttribute('y', y + h / 2 + 4)
      setLine(strEl, x + w, 142, 206, 142)
      setText(aTxt, area ? '侧放（接触面积小）' : '平放（接触面积大）')
      setText(out, `压力 ${p} 档、${rName} → 滑动摩擦力 f = ${f.toFixed(1)} N；切换接触面积，示数完全不变！`)
    }
    pR.addEventListener('input', upd)
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        const a = b.getAttribute('data-act')
        if (a === 'area') { area = 1 - area; b.classList.toggle('on', area === 1); upd(); return }
        pick(b); fac = fmap[a]; rName = nmap[a]
        tex.style.opacity = a === 'smooth' ? '0.15' : a === 'normal' ? '0.55' : '1'
        surf.setAttribute('stroke', a === 'smooth' ? '#94a3b8' : a === 'normal' ? '#475569' : '#1e293b')
        upd()
      })
    })
    upd()
  } else if (key === 'inertia') {
    const out = q('out'), stEl = q('inStatus'), p = q('passengerG')
    const st = {
      start: ['back', '突然启动 / 被追尾：下半身随车前冲，上半身由于惯性滞后 → 向后仰！', '突然启动/追尾：头与上身由于惯性向后仰（头枕保护颈椎）。'],
      brake: ['fwd', '紧急刹车：下半身随车停下，上半身由于惯性继续向前 → 向前倾！', '紧急刹车：人由于惯性向前倾（安全带拉住保护）。'],
      steady: ['', '匀速行驶：乘客与车保持相同速度，直立不动。', '匀速行驶：人直立，随车一起匀速运动。'],
    }
    qa('button[data-act]').forEach((b) => {
      b.addEventListener('click', () => {
        pick(b)
        const d = st[b.getAttribute('data-act')]
        p.classList.remove('back', 'fwd')
        if (d[0]) p.classList.add(d[0])
        setText(stEl, d[1]); setText(out, d[2])
      })
    })
  }
}

function mountLab() {
  nextTick(() => bindInteractive(boxRef.value, props.demoKey || 'lens'))
}

watch(() => props.demoKey, mountLab)
onMounted(mountLab)
onBeforeUnmount(stopAnim)
</script>

<template>
  <div ref="boxRef" class="phy-lab rounded-2xl border border-[#b8d4ea] bg-gradient-to-br from-[#f6fafe] to-white overflow-hidden shadow-xs">
    <div class="px-4 py-2.5 bg-[#e8f2fa]/90 border-b border-[#c5ddf0] flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2">
        <span class="px-2 py-0.5 rounded-md bg-[#1e5b88] text-white text-[10px] font-bold">可拖动 SVG 物理实验室</span>
        <b class="text-xs sm:text-sm text-[#123859]">{{ spec.title }}</b>
      </div>
      <span class="text-[11px] text-[#456782]">{{ spec.note }}</span>
    </div>

    <div class="p-4 grid gap-4 items-center" :class="compact ? 'md:grid-cols-1' : 'md:grid-cols-[1.25fr_1fr]'">
      <div class="bg-white border border-[#d6e5f2] rounded-xl p-2 overflow-hidden">
        <svg :viewBox="spec.vb" class="w-full h-auto block select-none" role="img" :aria-label="spec.title" v-html="spec.svg"></svg>
      </div>
      <div class="phy-ctrl space-y-2.5 text-xs" v-html="spec.ctrl"></div>
    </div>
  </div>
</template>

<style scoped>
.phy-lab :deep(.phy-slider) {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #1c3d57;
  font-weight: 600;
}
.phy-lab :deep(.phy-slider input[type="range"]) {
  flex: 1;
  accent-color: #1e5b88;
  cursor: pointer;
}
.phy-lab :deep(.phy-slider b) {
  min-width: 58px;
  text-align: right;
  color: #dc2626;
  font-family: ui-monospace, SFMono-Regular, monospace;
}
.phy-lab :deep(.phy-btnrow) {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.phy-lab :deep(.phy-btnrow button) {
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid #bfd6e8;
  background: #fff;
  color: #1c3d57;
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s;
}
.phy-lab :deep(.phy-btnrow button:hover) {
  border-color: #1e5b88;
  background: #edf5fc;
}
.phy-lab :deep(.phy-btnrow button.on) {
  background: #1e5b88;
  color: #fff;
  border-color: #1e5b88;
}
.phy-lab :deep(.phy-out) {
  padding: 9px 11px;
  border-radius: 10px;
  background: #edf5fc;
  border: 1px solid #c3dced;
  color: #123859;
  font-weight: 700;
  line-height: 1.55;
}
.phy-lab :deep(.phy-tip) {
  font-size: 11.5px;
  color: #546d82;
  line-height: 1.55;
}
.phy-lab :deep(.phy-passenger) {
  transform-box: fill-box;
  transform-origin: 50% 100%;
  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.phy-lab :deep(.phy-passenger.back) {
  transform: rotate(-22deg);
}
.phy-lab :deep(.phy-passenger.fwd) {
  transform: rotate(24deg);
}
</style>
