/* 数学排版助手：带完整上横线的根号、规范竖分数、右上角圆形数字条件角标 */
export function R(inner) {
  return (
    '<span class="rad">' +
    '<svg class="rad-hook" viewBox="0 0 11 16" preserveAspectRatio="none">' +
    '<path d="M0.5,9.5 L3,9.5 L5.6,15 L10.5,0.7 L11,0.7" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>' +
    '</svg><span class="rad-body">' + inner + '</span></span>'
  )
}

export function F(n, d) {
  return '<span class="frac"><span>' + n + '</span><span>' + d + '</span></span>'
}

export function C(num, cls, text) {
  return '<span class="cond cond-' + cls + '">' + text + '<span class="cond-sup">' + num + '</span></span>'
}

/* ============ 经解析几何数学验算（误差 < 1e-6）的 SVG 配图集 ============ */
export function svgFold32() {
  return (
    '<svg viewBox="0 0 210 172" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<polygon points="36,22 36,150 132,150" fill="#ffffff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<polygon points="36,150 84,86 158.9,114.2" fill="rgba(31,111,84,0.08)" stroke="#1f6f54" stroke-width="1.6"/>' +
    '<line x1="36" y1="22" x2="158.9" y2="114.2" stroke="#dc2626" stroke-width="1.9" stroke-dasharray="5 3"/>' +
    '<line x1="132" y1="150" x2="158.9" y2="114.2" stroke="#64748b" stroke-width="1.4" stroke-dasharray="3 3"/>' +
    '<rect x="36" y="141" width="9" height="9" fill="none" stroke="#141f1a" stroke-width="1.2"/>' +
    '<circle cx="84" cy="86" r="3" fill="#1f6f54"/><circle cx="158.9" cy="114.2" r="3" fill="#dc2626"/>' +
    '<text x="22" y="24" font-size="11.5" font-weight="700">A</text><text x="130" y="164" font-size="11.5" font-weight="700">B</text><text x="22" y="156" font-size="11.5" font-weight="700">C</text><text x="86" y="80" font-size="11.5" font-weight="700" fill="#1f6f54">D</text><text x="164" y="118" font-size="11.5" font-weight="700" fill="#dc2626">E</text><text x="18" y="92" font-size="10.5" fill="#5a6b62">8</text><text x="78" y="164" font-size="10.5" fill="#5a6b62">6</text></svg>'
  )
}

export function svg221_23() {
  return (
    '<svg viewBox="0 0 240 160" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<polygon points="32,134 76,57.8 164,57.8 208,134" fill="#ffffff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<line x1="76" y1="57.8" x2="208" y2="134" stroke="#64748b" stroke-width="1.3"/>' +
    '<line x1="32" y1="134" x2="164" y2="57.8" stroke="#64748b" stroke-width="1.3"/>' +
    '<line x1="120" y1="134" x2="76" y2="57.8" stroke="#1f6f54" stroke-width="1.6" stroke-dasharray="4 3"/>' +
    '<line x1="120" y1="134" x2="164" y2="57.8" stroke="#1f6f54" stroke-width="1.6" stroke-dasharray="4 3"/>' +
    '<line x1="120" y1="134" x2="120" y2="57.8" stroke="#dc2626" stroke-width="1.8"/>' +
    '<rect x="120" y="57.8" width="8" height="8" fill="none" stroke="#dc2626" stroke-width="1.2"/>' +
    '<circle cx="120" cy="134" r="3" fill="#dc2626"/><circle cx="120" cy="57.8" r="3" fill="#dc2626"/>' +
    '<text x="19" y="139" font-size="11.5" font-weight="700">A</text><text x="68" y="50" font-size="11.5" font-weight="700">B</text><text x="213" y="139" font-size="11.5" font-weight="700">C</text><text x="166" y="50" font-size="11.5" font-weight="700">D</text><text x="116" y="149" font-size="11.5" font-weight="700" fill="#dc2626">E</text><text x="116" y="50" font-size="11.5" font-weight="700" fill="#dc2626">F</text></svg>'
  )
}

export function svg228_18() {
  return (
    '<svg viewBox="0 0 210 174" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<polygon points="36,76 36,152 167.6,152" fill="#ffffff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<polygon points="36,152 101.8,114 101.8,38" fill="rgba(31,111,84,0.09)" stroke="#1f6f54" stroke-width="1.6"/>' +
    '<line x1="167.6" y1="152" x2="101.8" y2="38" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5 3"/>' +
    '<rect x="36" y="143" width="9" height="9" fill="none" stroke="#141f1a" stroke-width="1.2"/>' +
    '<circle cx="101.8" cy="114" r="3" fill="#1f6f54"/><circle cx="101.8" cy="38" r="3" fill="#dc2626"/>' +
    '<text x="21" y="78" font-size="11.5" font-weight="700">A</text><text x="172" y="156" font-size="11.5" font-weight="700">B</text><text x="21" y="156" font-size="11.5" font-weight="700">C</text><text x="108" y="118" font-size="11.5" font-weight="700" fill="#1f6f54">D</text><text x="98" y="30" font-size="11.5" font-weight="700" fill="#dc2626">E</text><text x="20" y="118" font-size="10.5" fill="#5a6b62">2</text></svg>'
  )
}

export function miniSvgHL1() {
  return (
    '<svg viewBox="0 0 250 166" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<polygon points="36,12 36,144 212,144" fill="#fff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<line x1="36" y1="12" x2="102" y2="144" stroke="#dc2626" stroke-width="1.7" stroke-dasharray="5 3"/>' +
    '<line x1="102" y1="144" x2="141.6" y2="91.2" stroke="#0d9488" stroke-width="1.8"/>' +
    '<rect x="36" y="135" width="9" height="9" fill="none" stroke="#141f1a" stroke-width="1.2"/>' +
    '<polyline points="136.8,97.6 143.2,102.4 148.0,96.0" fill="none" stroke="#0d9488" stroke-width="1.2"/>' +
    '<text x="20" y="16" font-size="11.5" font-weight="700">A</text><text x="218" y="148" font-size="11.5" font-weight="700">B</text><text x="20" y="150" font-size="11.5" font-weight="700">C</text><text x="98" y="159" font-size="11.5" font-weight="700" fill="#dc2626">D</text><text x="148" y="88" font-size="11.5" font-weight="700" fill="#0d9488">E</text><text x="16" y="84" font-size="10.5" fill="#5a6b62">6</text><text x="145" y="158" font-size="10.5" fill="#5a6b62">BC=8</text></svg>'
  )
}

export function miniSvgHL2() {
  return (
    '<svg viewBox="0 0 240 172" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<polygon points="64,22 108,22 163,154 64,154" fill="#fff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<line x1="108" y1="22" x2="64" y2="88" stroke="#dc2626" stroke-width="1.7" stroke-dasharray="5 3"/>' +
    '<line x1="64" y1="88" x2="124.9" y2="62.6" stroke="#0d9488" stroke-width="1.8"/>' +
    '<line x1="64" y1="88" x2="163" y2="154" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4 3"/>' +
    '<rect x="64" y="22" width="9" height="9" fill="none" stroke="#141f1a" stroke-width="1.2"/>' +
    '<rect x="64" y="145" width="9" height="9" fill="none" stroke="#141f1a" stroke-width="1.2"/>' +
    '<polyline points="117.5,65.7 120.6,73.1 128.0,70.0" fill="none" stroke="#0d9488" stroke-width="1.2"/>' +
    '<circle cx="64" cy="88" r="3" fill="#dc2626"/>' +
    '<text x="50" y="24" font-size="11.5" font-weight="700">A</text><text x="50" y="158" font-size="11.5" font-weight="700">B</text><text x="169" y="158" font-size="11.5" font-weight="700">C</text><text x="112" y="20" font-size="11.5" font-weight="700">D</text><text x="48" y="92" font-size="11.5" font-weight="700" fill="#dc2626">E</text><text x="132" y="61" font-size="11.5" font-weight="700" fill="#0d9488">F</text></svg>'
  )
}

export function miniSvgJJ1() {
  return (
    '<svg viewBox="0 0 250 172" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<polygon points="124,18.9 46,154 202,154" fill="#fff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<line x1="124" y1="18.9" x2="124" y2="154" stroke="#475569" stroke-width="1.5" stroke-dasharray="4 3"/>' +
    '<line x1="46" y1="154" x2="124" y2="109" stroke="#2563eb" stroke-width="1.9"/>' +
    '<line x1="124" y1="109" x2="85" y2="86.5" stroke="#2563eb" stroke-width="1.9"/>' +
    '<line x1="202" y1="154" x2="85" y2="86.5" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="5 3"/>' +
    '<rect x="124" y="145" width="9" height="9" fill="none" stroke="#475569" stroke-width="1.2"/>' +
    '<circle cx="85" cy="86.5" r="3" fill="#1f6f54"/><circle cx="124" cy="109" r="3.5" fill="#dc2626"/>' +
    '<text x="120" y="14" font-size="11.5" font-weight="700">A</text><text x="33" y="158" font-size="11.5" font-weight="700">B</text><text x="206" y="158" font-size="11.5" font-weight="700">C</text><text x="120" y="167" font-size="11" font-weight="700" fill="#475569">D</text><text x="70" y="84" font-size="11.5" font-weight="700" fill="#1f6f54">E</text><text x="130" y="109" font-size="11.5" font-weight="700" fill="#dc2626">P</text></svg>'
  )
}

export function miniSvgJJ2() {
  return (
    '<svg viewBox="0 0 260 172" class="w-full h-auto block bg-[#fafaf7] rounded-xl border border-[#e4e8e3]">' +
    '<rect x="46" y="36" width="168" height="112" fill="#fff" stroke="#141f1a" stroke-width="1.8"/>' +
    '<line x1="46" y1="92" x2="102" y2="148" stroke="#2563eb" stroke-width="2"/>' +
    '<line x1="102" y1="148" x2="214" y2="36" stroke="#2563eb" stroke-width="2"/>' +
    '<circle cx="46" cy="92" r="3.5" fill="#1f6f54"/><circle cx="102" cy="148" r="3.5" fill="#dc2626"/>' +
    '<text x="33" y="38" font-size="11.5" font-weight="700">A</text><text x="33" y="153" font-size="11.5" font-weight="700">B</text><text x="219" y="153" font-size="11.5" font-weight="700">C</text><text x="219" y="38" font-size="11.5" font-weight="700">D</text><text x="31" y="96" font-size="11.5" font-weight="700" fill="#1f6f54">E</text><text x="98" y="163" font-size="11.5" font-weight="700" fill="#dc2626">P</text><text x="122" y="30" font-size="10.5" fill="#5a6b62">BC=6</text><text x="220" y="96" font-size="10.5" fill="#5a6b62">4</text></svg>'
  )
}

export function svgQuanDeng(step) {
  return (
    '<svg viewBox="0 0 390 326" class="w-full h-auto block">' +
    (step >= 3
      ? '<polygon points="287.3,17.7 227.3,49.7 278,145" fill="rgba(31,111,84,0.14)"/>' +
        '<polygon points="287.3,272.3 227.3,240.3 278,145" fill="rgba(31,111,84,0.14)"/>' +
        '<rect x="30" y="294" width="330" height="26" rx="6" fill="#ecfdf5" stroke="#6ee7b7"/>' +
        '<text x="195" y="311" text-anchor="middle" font-size="11.5" fill="#065f46" font-weight="700">Rt△BDE ≌ Rt△CDF（HL：斜边、直角边）⇒ BE = CF</text>'
      : '') +
    '<line x1="48" y1="145" x2="310" y2="5.6" stroke="#141f1a" stroke-width="2"/><line x1="48" y1="145" x2="310" y2="284.4" stroke="#141f1a" stroke-width="2"/>' +
    '<line x1="48" y1="145" x2="278" y2="145" stroke="#dc2626" stroke-width="' + (step >= 2 ? 2.4 : 1.6) + '" stroke-dasharray="6 4"/>' +
    '<line x1="227.3" y1="49.7" x2="287.3" y2="17.7" stroke="#2563eb" stroke-width="3.2"/><line x1="227.3" y1="240.3" x2="287.3" y2="272.3" stroke="#2563eb" stroke-width="3.2"/>' +
    '<line x1="287.3" y1="17.7" x2="278" y2="145" stroke="' + (step >= 1 ? '#1f6f54' : '#475569') + '" stroke-width="2.2"/><line x1="287.3" y1="272.3" x2="278" y2="145" stroke="' + (step >= 1 ? '#1f6f54' : '#475569') + '" stroke-width="2.2"/>' +
    '<line x1="278" y1="145" x2="227.3" y2="49.7" stroke="' + (step >= 2 ? '#dc2626' : '#0d9488') + '" stroke-width="' + (step >= 2 ? 2.8 : 1.9) + '"/><line x1="278" y1="145" x2="227.3" y2="240.3" stroke="' + (step >= 2 ? '#dc2626' : '#0d9488') + '" stroke-width="' + (step >= 2 ? 2.8 : 1.9) + '"/>' +
    '<polyline points="216.7,55.3 222.3,65.9 232.9,60.3" fill="none" stroke="#0d9488" stroke-width="1.5"/><polyline points="216.7,234.7 222.3,224.1 232.9,229.7" fill="none" stroke="#0d9488" stroke-width="1.5"/>' +
    (step >= 2 ? '<text x="182" y="114" font-size="12" fill="#dc2626" font-weight="700">DE = DF</text>' : '') +
    (step >= 1 ? '<text x="294" y="92" font-size="12" fill="#1f6f54" font-weight="700">BD = CD</text>' : '') +
    '<circle cx="48" cy="145" r="4" fill="#141f1a"/><text x="30" y="150" font-size="13.5" font-weight="700">A</text><circle cx="278" cy="145" r="4.5" fill="#dc2626"/><text x="288" y="150" font-size="13.5" font-weight="700">D</text><circle cx="227.3" cy="49.7" r="4" fill="#0d9488"/><text x="214" y="42" font-size="13" font-weight="700">E</text><circle cx="227.3" cy="240.3" r="4" fill="#0d9488"/><text x="214" y="258" font-size="13" font-weight="700">F</text><circle cx="287.3" cy="17.7" r="4" fill="#2563eb"/><text x="296" y="24" font-size="13.5" fill="#2563eb" font-weight="700">B</text><circle cx="287.3" cy="272.3" r="4" fill="#2563eb"/><text x="296" y="276" font-size="13.5" fill="#2563eb" font-weight="700">C</text></svg>'
  )
}

export function svgJiangJun(step) {
  return (
    '<svg viewBox="0 0 430 270" class="w-full h-auto block">' +
    '<line x1="28" y1="170" x2="405" y2="170" stroke="#475569" stroke-width="2"/><text x="392" y="162" font-size="12" fill="#475569" font-style="italic" font-weight="700">l</text>' +
    '<line x1="96" y1="106" x2="96" y2="170" stroke="' + (step >= 1 ? '#1f6f54' : '#94a3b8') + '" stroke-width="' + (step >= 1 ? 2 : 1.5) + '" stroke-dasharray="4 3"/><line x1="352" y1="42" x2="352" y2="170" stroke="' + (step >= 1 ? '#1f6f54' : '#94a3b8') + '" stroke-width="' + (step >= 1 ? 2 : 1.5) + '" stroke-dasharray="4 3"/>' +
    '<rect x="96" y="160" width="10" height="10" fill="none" stroke="#64748b" stroke-width="1.2"/><rect x="342" y="160" width="10" height="10" fill="none" stroke="#64748b" stroke-width="1.2"/>' +
    '<text x="64" y="142" font-size="12" fill="' + (step >= 1 ? '#1f6f54' : '#64748b') + '" font-weight="700">2</text><text x="360" y="112" font-size="12" fill="' + (step >= 1 ? '#1f6f54' : '#64748b') + '" font-weight="700">4</text><text x="220" y="186" font-size="12" fill="' + (step >= 1 ? '#d97706' : '#64748b') + '" font-weight="700">CD = 8</text>' +
    '<line x1="96" y1="106" x2="181.3" y2="170" stroke="#2563eb" stroke-width="2.2"/><line x1="181.3" y1="170" x2="352" y2="42" stroke="#2563eb" stroke-width="2.2"/>' +
    (step >= 2
      ? '<line x1="96" y1="170" x2="96" y2="234" stroke="#dc2626" stroke-width="2" stroke-dasharray="5 3"/><line x1="96" y1="234" x2="352" y2="42" stroke="#dc2626" stroke-width="2.6"/><text x="40" y="206" font-size="12" fill="#dc2626" font-weight="700">A\'C = 2</text><text x="148" y="216" font-size="12" fill="#dc2626" font-weight="700">PA = PA\'</text><circle cx="96" cy="234" r="4.5" fill="#dc2626"/><text x="74" y="246" font-size="13" fill="#dc2626" font-weight="700">A\'</text>'
      : '') +
    (step >= 3
      ? '<polygon points="96,234 352,234 352,42" fill="rgba(31,111,84,0.09)"/><line x1="96" y1="234" x2="352" y2="234" stroke="#1f6f54" stroke-width="2" stroke-dasharray="6 4"/><line x1="352" y1="170" x2="352" y2="234" stroke="#1f6f54" stroke-width="2" stroke-dasharray="6 4"/><rect x="341" y="223" width="11" height="11" fill="none" stroke="#1f6f54" stroke-width="1.5"/><text x="210" y="253" font-size="12" fill="#1f6f54" font-weight="700">A\'E = 8</text><text x="360" y="208" font-size="12" fill="#1f6f54" font-weight="700">DE = 2</text><rect x="108" y="13" width="176" height="28" rx="6" fill="#ecfdf5" stroke="#6ee7b7"/><text x="122" y="32" font-size="12" fill="#065f46" font-weight="700">A\'B =</text><path d="M161,27 L164,27 L167,33 L172,19 L224,19" fill="none" stroke="#065f46" stroke-width="1.5" stroke-linejoin="round"/><text x="174" y="32" font-size="12" fill="#065f46" font-weight="700">6² + 8²</text><text x="230" y="32" font-size="12" fill="#065f46" font-weight="700">= 10</text><circle cx="352" cy="234" r="3.5" fill="#1f6f54"/><text x="360" y="244" font-size="13" fill="#1f6f54" font-weight="700">E</text>'
      : '') +
    '<circle cx="96" cy="106" r="4.5" fill="#2563eb"/><text x="80" y="100" font-size="13.5" font-weight="700">A</text><circle cx="352" cy="42" r="4.5" fill="#2563eb"/><text x="360" y="42" font-size="13.5" font-weight="700">B</text><circle cx="96" cy="170" r="3.5" fill="#475569"/><text x="80" y="164" font-size="12" fill="#475569">C</text><circle cx="352" cy="170" r="3.5" fill="#475569"/><text x="360" y="164" font-size="12" fill="#475569">D</text><circle cx="181.3" cy="170" r="5" fill="' + (step >= 2 ? '#dc2626' : '#2563eb') + '"/><text x="176" y="158" font-size="13" fill="' + (step >= 2 ? '#dc2626' : '#2563eb') + '" font-weight="700">P</text></svg>'
  )
}

export function svgDeltaLine(step) {
  return (
    '<svg viewBox="0 0 410 250" class="w-full h-auto block">' +
    '<rect x="10" y="10" width="390" height="230" rx="14" fill="#ffffff" stroke="#e4e8e3"/>' +
    '<text x="205" y="38" text-anchor="middle" font-size="13" font-weight="700" fill="#141f1a">含参一元二次方程 · 数轴双约束动态拆解</text>' +
    '<text x="205" y="60" text-anchor="middle" font-size="12" fill="#5a6b62">(m − 2)x² − 4x + 1 = 0 有两个不相等的实数根</text>' +
    '<line x1="36" y1="158" x2="374" y2="158" stroke="#334155" stroke-width="2"/>' +
    '<polygon points="374,158 364,152 364,164" fill="#334155"/>' +
    '<text x="374" y="180" text-anchor="middle" font-size="12" font-weight="700" fill="#334155">m</text>' +
    (step >= 2
      ? '<rect x="44" y="114" width="248" height="44" fill="rgba(31,111,84,0.14)"/><line x1="44" y1="114" x2="292" y2="114" stroke="#1f6f54" stroke-width="2.4"/><line x1="292" y1="114" x2="292" y2="158" stroke="#1f6f54" stroke-width="2" stroke-dasharray="5 3"/><circle cx="292" cy="158" r="5.5" fill="#fff" stroke="#1f6f54" stroke-width="2.4"/><text x="292" y="180" text-anchor="middle" font-size="12.5" font-weight="800" fill="#1f6f54">6 (空心)</text><text x="168" y="104" text-anchor="middle" font-size="12" font-weight="700" fill="#1f6f54">Δ = 24 − 4m &gt; 0 ⇒ m &lt; 6</text>'
      : '') +
    (step >= 1
      ? '<circle cx="144" cy="158" r="6" fill="#fff" stroke="#dc2626" stroke-width="2.6"/><line x1="144" y1="158" x2="144" y2="195" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="3 3"/><text x="144" y="212" text-anchor="middle" font-size="12" font-weight="800" fill="#dc2626">m ≠ 2（首项必挖空！）</text>'
      : '<circle cx="144" cy="158" r="3.5" fill="#94a3b8"/><text x="144" y="180" text-anchor="middle" font-size="12" fill="#94a3b8">2</text>') +
    (step >= 3
      ? '<circle cx="252" cy="158" r="5.5" fill="#2563eb"/><text x="252" y="180" text-anchor="middle" font-size="12.5" font-weight="800" fill="#2563eb">5</text><rect x="190" y="72" width="146" height="24" rx="6" fill="#eff6ff" stroke="#93c5fd"/><text x="263" y="88" text-anchor="middle" font-size="11.5" font-weight="800" fill="#1d4ed8">最大整数解 m = 5 ✓</text>'
      : '') +
    '</svg>'
  )
}

/* ============ 02 五步剥洋葱 3 大经典模型（2 道几何 + 1 道代数） ============ */
export const MODELS = [
  {
    id: 'hl',
    name: '📐 全等三角形 · 角平分线 + HL',
    tag: '核心必考 · 角平分线 + HL（斜边、直角边）',
    problemHtml: '如图，' + C(1, 'red', 'AD 平分 ∠BAC') + '，' + C(2, 'teal', 'DE ⊥ AB 于 E，DF ⊥ AC 于 F') + '，且 ' + C(3, 'green', 'BD = CD') + '。' + C('问', 'blue', '求证：BE = CF') + '。',
    conditions: [
      { id: 1, cls: 'bg-red-50/80 text-red-900 border-red-200', dot: 'bg-red-600', text: 'AD 平分 ∠BAC（点 D 在角平分线上）' },
      { id: 2, cls: 'bg-teal-50/80 text-teal-900 border-teal-200', dot: 'bg-teal-600', text: 'DE ⊥ AB、DF ⊥ AC（形成两个 90° 直角 + 角平分线双垂）' },
      { id: 3, cls: 'bg-emerald-50/80 text-emerald-900 border-emerald-200', dot: 'bg-emerald-700', text: 'BD = CD（两小直角三角形的斜边相等）' },
    ],
    layers: [
      { lv: '第 1 层 · 读题锁目标', from: ['求证'], kp: '22.6', kpLabel: '22.6 HL 全等', stuck: '常见卡点：上来就想证大三角形 △ABD ≌ △ACD，条件不够走入死胡同。', solve: '锁定目标线段 BE、CF（蓝粗边）所在的两个小直角三角形：Rt△BDE 与 Rt△CDF。只要证它们全等，BE = CF 自动成立。' },
      { lv: '第 2 层 · 装入已知条件', from: ['条件②', '条件③'], kp: '22.6', kpLabel: '22.6 HL 全等', stuck: '常见卡点：看到 BD = CD 却忘了把已知直角装进目标三角形。', solve: '② 双垂给出两个 90° 直角；③ 给出斜边 BD = CD（绿边）。已有「斜边 + 直角」，只差 1 条直角边！' },
      { lv: '第 3 层 · 条件生条件', from: ['条件①', '条件②'], kp: '22.5', kpLabel: '22.5 角平分线', stuck: '常见卡点：条件 ① 搁置不用，卡在“还差一条直角边去哪找”。', solve: '条件 ①「AD 平分 ∠BAC」+ 条件 ②「双垂」⇒ 角平分线上的点到角两边距离相等 ⇒ 立刻生出新条件 <b>DE = DF（红线）</b>！' },
      { lv: '第 4 层 · 落定理证毕', from: ['新条件 DE=DF', '条件③'], kp: '22.6', kpLabel: '22.6 HL 全等', stuck: '常见卡点：书写步骤漏写「在 Rt△ 中」的前提，白白被扣步骤分。', solve: '在 Rt△BDE 与 Rt△CDF 中，斜边 BD = CD，直角边 DE = DF ⇒ Rt△BDE ≌ Rt△CDF（<b>HL：斜边、直角边</b>）⇒ <b>BE = CF</b>，证毕！' },
    ],
    kps: [
      { code: '22.5', name: '角平分线性质与判定' },
      { code: '22.6', name: '全等三角形-HL（斜边、直角边）' },
    ],
    keyPoint: '不贪大求全，直接瞄准 BE、CF 所在的两个小直角三角形，用「角平分线双垂」生出 DE = DF，凑齐 HL（斜边、直角边）一击必杀！',
    pitfall: '书写 HL 全等步骤时，必须先写明「在 Rt△BDE 与 Rt△CDF 中」，漏写直角前提容易被扣步骤分。',
    tips: '“这题别被大图形骗了！要证 BE = CF，直接盯死最边上两个小直角三角形。你看斜边 BD = CD 已经白送了，再把‘角平分线+双垂’翻译成 DE = DF，斜边配直角边，HL 一秒全等收工！”',
    checks: [
      {
        src: '2025 上海某区八上期末 · 解答题型模拟',
        svg: miniSvgHL1(),
        q: '如图，在 △ABC 中，∠C = 90°，AD 平分 ∠BAC 交 BC 于 D，DE ⊥ AB 于 E。若 AC = 6，BC = 8，求 CD 的长与 △BDE 的周长。',
        ans: 'CD = 3，△BDE 的周长 = 12',
        analysis: '角平分线双垂得 DE = DC，先用 HL（斜边、直角边）把 AC 折到斜边 AE 上，再把周长转化为 BC + BE。',
        detail: '① 在 Rt△ABC 中，AB = ' + R('6² + 8²') + ' = 10；② ∵ AD 平分 ∠BAC 且 ∠C = ∠AED = 90°，∴ DE = DC；③ 在 Rt△ACD 与 Rt△AED 中，AD = AD、DC = DE ⇒ Rt△ACD ≌ Rt△AED（HL）⇒ AE = AC = 6，故 BE = 10 − 6 = 4；④ △BDE 周长 = BD + DE + BE = (BD + DC) + BE = 8 + 4 = 12；⑤ 设 CD = DE = x，在 Rt△BDE 中 x² + 4² = (8 − x)² ⇒ x = 3。',
      },
      {
        src: '2025 上海某区八上期末 · 中档压轴模拟',
        svg: miniSvgHL2(),
        q: '如图，在四边形 ABCD 中，AD ∥ BC，∠B = 90°，点 E 为 AB 中点，DE 平分 ∠ADC，过 E 作 EF ⊥ CD 于 F。求证：CD = AD + BC。',
        ans: '证毕（两次 HL：斜边、直角边）',
        analysis: '截长补短天然分界点就是垂足 F：证明 DF = AD 且 CF = BC 即可拼成 CD = AD + BC。',
        detail: '① ∵ AD ∥ BC，∠B = 90°，∴ ∠A = 90°（EA ⊥ AD）；② ∵ DE 平分 ∠ADC 且 EA ⊥ AD、EF ⊥ CD，∴ EA = EF；在 Rt△EAD 与 Rt△EFD 中，DE = DE、EA = EF ⇒ Rt△EAD ≌ Rt△EFD（HL）⇒ DF = AD；③ 连接 EC，∵ E 为 AB 中点，∴ EB = EA = EF；在 Rt△EBC 与 Rt△EFC 中，EC = EC、EB = EF ⇒ Rt△EBC ≌ Rt△EFC（HL）⇒ CF = BC；④ ∴ CD = DF + CF = AD + BC。',
      },
    ],
  },
  {
    id: 'jjym',
    name: '📐 将军饮马 · 轴对称最短路径',
    tag: '高频压轴 · 轴对称 + 勾股定理',
    problemHtml: '已知 ' + C(1, 'blue', '点 A、B 在直线 l 同侧') + '，到直线 l 的距离 ' + C(2, 'green', 'AC = 2、BD = 4（AC ⊥ l，BD ⊥ l）') + '，垂足间距离 ' + C(3, 'amber', 'CD = 8') + '。' + C('问', 'red', '在 l 上找点 P，求 PA + PB 最小值') + '。',
    conditions: [
      { id: 1, cls: 'bg-blue-50/80 text-blue-900 border-blue-200', dot: 'bg-blue-600', text: '两定点 A、B 在动点所在直线 l 的「同一侧」' },
      { id: 2, cls: 'bg-emerald-50/80 text-emerald-900 border-emerald-200', dot: 'bg-emerald-700', text: 'AC = 2，BD = 4，且 AC ⊥ l、BD ⊥ l' },
      { id: 3, cls: 'bg-amber-50/80 text-amber-900 border-amber-200', dot: 'bg-amber-600', text: '两垂足水平间距 CD = 8' },
    ],
    layers: [
      { lv: '第 1 层 · 读题认模型', from: ['求最小值'], kp: '22.9', kpLabel: '22.9 轴对称', stuck: '常见卡点：只盯着图看，没把「两段折线和最短」和「化折为直」挂钩。', solve: '圈出目标：直线 l 上动点 P，使折线 PA + PB（蓝线）最短。条件反射想「两点之间线段最短」。' },
      { lv: '第 2 层 · 翻译同侧条件', from: ['条件①', '条件②'], kp: '22.9', kpLabel: '22.9 轴对称', stuck: '常见卡点：漏用条件 ① 同侧限制，盲猜 CD 中点。', solve: '直线 l 是天然对称轴；同侧两点没法直接连直线穿过 l，必须把其中一个点 A「翻」到直线另一侧变成 A\'！' },
      { lv: '第 3 层 · 条件生条件', from: ['新点 A\'', '条件①'], kp: '22.9', kpLabel: '22.9 轴对称', stuck: '常见卡点：作完对称点 A\' 写不出 PA = PA\' 的依据。', solve: '作 A 关于 l 的对称点 A\' ⇒ 轴对称性质生出 <b>PA = PA\' 且 A\'C = AC = 2</b> ⇒ 原问题变成 PA\' + PB ≥ A\'B（红线）！' },
      { lv: '第 4 层 · 造直角勾股求值', from: ['新条件 A\'C=2', '条件②', '条件③'], kp: '22.3', kpLabel: '22.3 勾股定理', stuck: '常见卡点：连完直线不会构造直角三角形算长度。', solve: '过 A\' 作水平线交 BD 延长线于 E，造 Rt△A\'EB：横边 A\'E = CD = 8，竖边 BE = 4 + 2 = 6 ⇒ 勾股定理 A\'B = ' + R('6² + 8²') + ' = <b>10</b>！' },
    ],
    kps: [
      { code: '22.9', name: '轨迹·尺规作图·折叠（轴对称）' },
      { code: '22.3', name: '勾股定理' },
    ],
    keyPoint: '「同侧变异侧，折线拉成直」——作点 A 关于 l 的对称点 A\'，再补一个矩形把斜线段 A\'B 放进直角边为 6 和 8 的直角三角形！',
    pitfall: '构造直角三角形算 A\'B 时，竖直边是两段垂线相加（4 + 2 = 6），不是相减！',
    tips: '“将军饮马记住八字口诀：‘同侧对称，异侧直连’！把 A 翻到直线下面变成 A\'，连 A\'B 就是最短距离。最后往右下补一条水平线变成直角三角形，横着 8、竖着 2+4=6，6-8-10 勾股闭眼出 10！”',
    checks: [
      {
        src: '2025 上海某区八上期末 · 压轴对称模拟',
        svg: miniSvgJJ1(),
        q: '如图，等边 △ABC 边长为 6，AD 为 BC 边上的高，E 为 AB 中点，点 P 在 AD 上移动，求 PB + PE 的最小值。',
        ans: '<span class="whitespace-nowrap">3' + R('3') + '</span>',
        analysis: '找定直线 AD（对称轴）与两定点 B、E：等边三角形三线合一，B 关于 AD 的对称点天然就是 C！',
        detail: '① ∵ △ABC 为等边三角形，AD ⊥ BC，∴ AD 垂直平分 BC，点 B 与点 C 关于 AD 对称；② ∴ PB = PC，原式 PB + PE = PC + PE ≥ CE；③ 当 P 为 CE 与 AD 交点时取最小值，此时 CE 为等边三角形的高，由勾股定理 CE = ' + R('6² − 3²') + ' = <span class="whitespace-nowrap">3' + R('3') + '</span>。',
      },
      {
        src: '2025 上海某区八上期末 · 矩形折线模拟',
        svg: miniSvgJJ2(),
        q: '如图，矩形 ABCD 中，AB = 4，BC = 6，点 E 为 AB 中点，点 P 是 BC 边上的动点，求 PE + PD 的最小值。',
        ans: '<span class="whitespace-nowrap">6' + R('2') + '</span>',
        analysis: '动点在定直线 BC 上，将 E 翻折到 BC 另一侧 E\'，再用勾股定理求 E\'D。',
        detail: '① 作 E 关于 BC 的对称点 E\'（在 AB 延长线上），则 BE\' = BE = 2，PE = PE\'；② ∴ PE + PD = PE\' + PD ≥ E\'D；③ 过 E\' 作水平线交 DC 延长线于 F，在 Rt△E\'FD 中：横边 E\'F = BC = 6，竖边 DF = DC + CF = 4 + 2 = 6 ⇒ E\'D = ' + R('6² + 6²') + ' = <span class="whitespace-nowrap">6' + R('2') + '</span>。',
      },
    ],
  },
  {
    id: 'delta215',
    name: '⚡ 代数高频陷阱 · 含参判别式（21.5）',
    tag: '代数高频坑 · 二次项系数≠0 + 判别式',
    problemHtml: '已知关于 x 的 ' + C(1, 'red', '一元二次方程') + ' ' + C(2, 'teal', '(m − 2)x² − 4x + 1 = 0') + ' ' + C(3, 'green', '有两个不相等的实数根') + '。' + C('问', 'blue', '求 m 的取值范围及最大整数值') + '。',
    conditions: [
      { id: 1, cls: 'bg-red-50/80 text-red-900 border-red-200', dot: 'bg-red-600', text: '「一元二次方程」五字限定 → 最高次项系数绝对不能为 0' },
      { id: 2, cls: 'bg-teal-50/80 text-teal-900 border-teal-200', dot: 'bg-teal-600', text: '系数 a = m − 2（含参！），b = −4，c = 1' },
      { id: 3, cls: 'bg-emerald-50/80 text-emerald-900 border-emerald-200', dot: 'bg-emerald-700', text: '「有两个不相等的实数根」→ 严格要求 Δ &gt; 0（不含等号）' },
    ],
    layers: [
      { lv: '第 1 层 · 读题扫雷', from: ['条件①', '条件②'], kp: '21.1', kpLabel: '21.1 首项非零', stuck: '常见卡点：跳过“一元二次方程”五个字直接算 Δ，漏掉 m ≠ 2 整问丢分！', solve: '看到 x² 前面带字母 m 且题干明说“一元二次方程”，先锁死首项非零：<b>m − 2 ≠ 0 ⇒ m ≠ 2</b>（数轴挖空红圈）。' },
      { lv: '第 2 层 · 判别式列不等式', from: ['条件②', '条件③'], kp: '21.5', kpLabel: '21.5 根的判别式', stuck: '常见卡点：把 (−4)² 算错号，或把“不相等”误写成 Δ ≥ 0。', solve: '列判别式：Δ = (−4)² − 4(m − 2)×1 = 16 − 4m + 8 = 24 − 4m &gt; 0 ⇒ <b>m &lt; 6</b>。' },
      { lv: '第 3 层 · 合并双条件画数轴', from: ['新条件 m≠2', '新条件 m<6'], kp: '21.5', kpLabel: '21.5 根的判别式', stuck: '常见卡点：忘了检查 m = 2 是否落在 m < 6 范围内。', solve: '2 确实在 m &lt; 6 内部，必须挖空！故取值范围为 <b>m &lt; 6 且 m ≠ 2</b>。' },
      { lv: '第 4 层 · 锁定最大整数收尾', from: ['m<6 且 m≠2'], kp: '21.5', kpLabel: '21.5 根的判别式', stuck: '常见卡点：误把空心边界 6 当成最大整数。', solve: '因为严格小于 6（不含 6），向右紧挨着 6 的最大整数是 <b>m = 5</b>（且 5 ≠ 2 有效）。' },
    ],
    kps: [
      { code: '21.1', name: '一元二次方程定义与一般形式' },
      { code: '21.5', name: '根的判别式' },
    ],
    keyPoint: '双保险同步生效：先写二次项系数 a ≠ 0，再列 Δ &gt; 0，最后画数轴确认禁用点是否需要挖空！',
    pitfall: '上海期末卷头号冤枉失分点：90% 丢分不是不会算 Δ，而是忘了把「一元二次方程」翻译成 m ≠ 2，或者分不清“两实根(≥0)”与“两不等实根(&gt;0)”！',
    tips: '“以后只要看到「一元二次方程」而且 x² 前面挂着字母 m，别废话，草稿纸第一行先大字甩出 m−2≠0 锁死防踩坑！另外记住：写了‘不相等’才是 >0，没写‘不相等’允许两根一样必须带等号 ≥0！”',
    checks: [
      {
        src: '2025 上海某区八上期末 · 含参范围模拟',
        svg: '',
        q: '关于 x 的一元二次方程 (k + 1)x² − 4x + 1 = 0 有两个实数根，求 k 的取值范围。',
        ans: 'k ≤ 3 且 k ≠ −1',
        analysis: '本题说「有两个实数根」（未说不相等），因此 Δ ≥ 0，同时补齐 k + 1 ≠ 0！',
        detail: '① 首项非零：k + 1 ≠ 0 ⇒ k ≠ −1；② Δ = (−4)² − 4(k + 1)×1 = 12 − 4k ≥ 0 ⇒ k ≤ 3；③ 合并得 <b>k ≤ 3 且 k ≠ −1</b>。',
      },
      {
        src: '2025 上海某区八上期末 · 判别式 + 分式求值模拟',
        svg: '',
        q: '已知方程 (m − 3)x² − 6x + 3 = 0 有两个不相等的实数根，求 m 的取值范围及最大整数 m，并求此时 ' + F('1', 'm') + ' 的值。',
        ans: 'm &lt; 6 且 m ≠ 3；最大整数 m = 5，' + F('1', 'm') + ' = ' + F('1', '5'),
        analysis: '先写 m − 3 ≠ 0，再由 Δ = 36 − 12(m − 3) &gt; 0 解得 m &lt; 6，最大整数取 5。',
        detail: '① 首项非零：m ≠ 3；② Δ = 36 − 12(m − 3) = 72 − 12m &gt; 0 ⇒ m &lt; 6；③ 故范围 m &lt; 6 且 m ≠ 3，最大整数 m = 5，此时 ' + F('1', 'm') + ' = <b>' + F('1', '5') + '</b>。',
      },
    ],
  },
]

/* ============ 首页专属展示考点：22.3 勾股定理 ============ */
export const LANDING_KP = {
  code: '22.3',
  name: '勾股定理',
  chapter: '第22章 直角三角形',
  level: '必考',
  freq: '出现 168 次 / 68 套上海期末卷 · 平均每套 2.5 题',
  oneLiner: '直角三角形两条直角边的平方和等于斜边的平方：<b class="font-mono">a² + b² = c²</b>（先找直角，再认准最长边是斜边 c）。',
  methods: [
    '① <b>折叠问题</b>：折痕两侧全等（对应边相等）→ 设未知数 x → 在直角三角形里列勾股方程。',
    '② <b>最短路径与数形结合</b>：将军饮马轴对称 / 代数根式和 ' + R('x² + a²') + ' 构造直角三角形 → 两点之间线段最短。',
    '③ <b>面积法与斜边中线</b>：斜边上的高 h = ' + F('ab', 'c') + '；直角三角形斜边中线等于斜边一半，常与折叠联考压轴！',
  ],
  formulas: '常用勾股数：3,4,5 ｜ 5,12,13 ｜ 6,8,10 ｜ 7,24,25 ｜ 8,15,17；特殊角：30° 型 1 : ' + R('3') + ' : 2；45° 型 1 : 1 : ' + R('2') + '。',
  pitfalls: [
    '求直角边时误用加法（应该是 b = ' + R('c² − a²') + '，不是相加）。',
    '看到“3、4”就习惯写“5”，没看清 4 其实是斜边（正解 ' + R('7') + '）。',
    '结果没化到最简二次根式（' + R('20') + ' 必须写成 <span class="whitespace-nowrap">2' + R('5') + '</span>）。',
  ],
  order: '① 确认直角三角形与斜边（最长边）→ ② 表面没直角就作高、连线或折叠「造直角」→ ③ 设未知数 x 列勾股方程 → ④ 化简根式并检验三边关系。',
  cheat: '压轴题表面没直角，就作高、连线、折叠「造」一个出来，再套 a² + b² = c²。求斜边用加、求直角边用减，看到求直角边却写加号的，直接划掉重算。',
  exams: [
    {
      src: '2025 上海某区八上期末 · 解答压轴 #32',
      svg: svgFold32(),
      stem: '32. 如图，在 △ABC 中，∠ACB = 90°，BC = 6，AC = 8，点 D 是 AB 的中点，将 △ACD 沿直线 CD 翻折得到 △ECD，连接 AE、BE，则线段 AE 的长为 ______。',
      ans: F('48', '5'),
      analysis: '斜边中线得 DA = DC = DB = 5，翻折后 CD 垂直平分 AE！于是 AE = 2 ×（Rt△ACD 斜边 CD 上的高），用面积法一步解出。',
      detail: '① Rt△ABC 中 AB = ' + R('6² + 8²') + ' = 10，∵ D 为 AB 中点，∴ CD = AD = BD = 5；② 翻折得 CA = CE、DA = DE ⇒ CD 垂直平分 AE（设交点为 H），∴ AE = 2AH；③ 又 S<sub>△ACD</sub> = ' + F('1', '2') + ' S<sub>△ABC</sub> = ' + F('1', '2') + '×(' + F('1', '2') + '×6×8) = 12；④ 由面积法 ' + F('1', '2') + '×CD×AH = 12 ⇒ AH = ' + F('24', '5') + ' ⇒ AE = 2AH = <b>' + F('48', '5') + '</b>。',
    },
    {
      src: '2025 上海某区八上期末 · 解答压轴 #27（数形结合）',
      svg: '',
      stem: '27. 【数形结合】利用勾股定理与最短路径思想，求代数式 ' + R('x² + 9') + ' + ' + R('(12 − x)² + 4') + ' 的最小值。',
      ans: '13',
      analysis: '把 ' + R('x² + 3²') + ' 看成直角边为 x、3 的斜边 PA，把 ' + R('(12−x)² + 2²') + ' 看成直角边为 (12−x)、2 的斜边 PB，立刻化为「将军饮马」！',
      detail: '① 构造长度为 12 的线段 CD，点 P 为 CD 上动点，设 CP = x，则 PD = 12 − x；② 过 C、D 在 CD 两侧分别作垂线 CA = 3、DB = 2，由勾股定理 PA = ' + R('x² + 3²') + '，PB = ' + R('(12 − x)² + 2²') + '；③ 当 A、P、B 三点共线时 PA + PB 最小，即为 AB 的长；④ 构造直角三角形：横边 12，竖边 3 + 2 = 5 ⇒ 最小值 AB = ' + R('5² + 12²') + ' = <b>13</b>。',
    },
  ],
}

/* ============ 在线体验工作台专属 4 大全新必考考点（与官网首页 0 重复） ============ */
export const DEMO_KPS = [
  {
    code: '21.5',
    name: '根的判别式',
    chapter: '第21章 一元二次方程',
    level: '必考',
    freq: '出现 80 次 / 68 套上海期末卷 · 含参压轴必考',
    oneLiner: '判别式 <b>Δ = b² − 4ac</b>（在 a ≠ 0 前提下）直接决定方程实数根的个数：Δ &gt; 0 两不等实根，Δ = 0 两相等实根，Δ &lt; 0 无实根。',
    methods: [
      '① <b>含参定范围两步走</b>：“有两个实数根”列 Δ ≥ 0（别漏等号！）+ 二次项系数含参必补 a ≠ 0。',
      '② <b>判别式 + 韦达联考</b>：先由 Δ ≥ 0 圈出参数范围，解出参数后再回代范围把增根/越界值舍去！',
      '③ <b>判别式 + 等腰三角形分类</b>：已知一边为腰或底，分「两根相等（Δ = 0）」与「已知边是方程一根」讨论，最后必验三边关系！',
    ],
    formulas: 'Δ = b² − 4ac；两实根 ⇒ Δ ≥ 0；两不等实根 ⇒ Δ &gt; 0；完全平方式 ⇒ Δ = 0；二次项含参必写 a ≠ 0。',
    pitfalls: [
      '“有两个实数根”包含相等情况，必须写 Δ ≥ 0，写成 Δ &gt; 0 直接漏解。',
      '二次项系数是 k 或 m−1 时忘记补 k ≠ 0 / m ≠ 1，几乎必扣 2 分。',
      '与等腰三角形结合时忘记检验“两边之和大于第三边”，把无效周长也写进去。',
    ],
    order: '① 化一般式确定 a、b、c → ② 若二次项含参先写 a ≠ 0 → ③ 翻译根的个数列 Δ 不等式 → ④ 求解并取交集 → ⑤ 涉及几何边长时检验三边关系。',
    cheat: '看到含参一元二次方程，先条件反射查两处：① 二次项系数能不能为 0？② 题干是“有两实根（≥0）”还是“有两不等实根（&gt;0）”？',
    exams: [
      {
        src: '2025 上海某区八上期末 · 解答题 #23',
        svg: '',
        stem: '23. 已知关于 x 的方程 x² − 2x + m − 1 = 0 有两个实数根 x₁、x₂。<br/>（1）求 m 的取值范围；<br/>（2）若 (x₁ + 2)(x₂ + 2) = 4，求 m 的值及此方程的两根。',
        ans: '（1）m ≤ 2；（2）m = −3，x₁ = 1 + ' + R('5') + '，x₂ = 1 − ' + R('5'),
        analysis: '（1）用 Δ ≥ 0；（2）展开 (x₁+2)(x₂+2) 整体代入韦达求 m，检验满足 m ≤ 2 后配方法求根。',
        detail: '（1）由题 Δ = (−2)² − 4(m − 1) = 8 − 4m ≥ 0 ⇒ <b>m ≤ 2</b>；<br/>（2）由韦达 x₁ + x₂ = 2，x₁x₂ = m − 1；展开 (x₁+2)(x₂+2) = x₁x₂ + 2(x₁+x₂) + 4 = m + 7 = 4 ⇒ <b>m = −3</b>（满足 m ≤ 2）；代入原方程 x² − 2x − 4 = 0 ⇒ (x − 1)² = 5 ⇒ <b>x₁ = 1 + ' + R('5') + '，x₂ = 1 − ' + R('5') + '</b>。',
      },
      {
        src: '2025 上海某区八上期末 · 解答题 #24（等腰分类坑）',
        svg: '',
        stem: '24. 已知 x₁、x₂ 是关于 x 的一元二次方程 x² − 2(m + 1)x + m² + 5 = 0 的两个实数根。<br/>（1）若 (x₁ − 1)(x₂ − 1) = 28，求 m 的值；<br/>（2）已知等腰 △ABC 一边长为 7，另外两边恰好是 x₁、x₂，求 △ABC 的周长。',
        ans: '（1）m = 6；（2）周长为 17',
        analysis: '先用 Δ ≥ 0 算出 m ≥ 2！（1）解出 m = 6 或 −4 必须舍去 −4；（2）分 7 是底边（Δ=0）和 7 是腰（代 x=7）讨论，并验三边关系。',
        detail: '先算 Δ = 4(m+1)² − 4(m²+5) = 8m − 16 ≥ 0 ⇒ m ≥ 2。<br/>（1）(x₁−1)(x₂−1) = (m²+5) − 2(m+1) + 1 = m² − 2m + 4 = 28 ⇒ (m−6)(m+4) = 0；∵ m ≥ 2，∴ <b>m = 6</b>；<br/>（2）① 若 7 为底边，则 Δ = 0 ⇒ m = 2，两根均为 3，但 3 + 3 &lt; 7（舍去）；② 若 7 为腰，代 x = 7 得 m² − 14m + 40 = 0 ⇒ m = 4 或 10。m = 4 时两根 3、7（周长 = <b>17</b>）；m = 10 时两根 7、15（7+7 &lt; 15 舍去）。',
      },
    ],
  },
  {
    code: '22.1',
    name: '直角三角形性质（锐角互余·斜边中线）',
    chapter: '第22章 直角三角形',
    level: '必考',
    freq: '出现 58 次 / 68 套上海期末卷 · 几何压轴高频桥',
    oneLiner: '直角三角形三件法宝：① 两锐角互余；② <b>斜边上的中线等于斜边的一半</b>；③ <b>30° 角所对直角边等于斜边一半</b>。',
    methods: [
      '① <b>双直角共斜边模型</b>：∠ABC = ∠ADC = 90° 且 E 为 AC 中点 ⇒ 立刻连 EB、ED ⇒ <b>EB = ED = ' + F('1', '2') + 'AC</b>，秒出等腰 △EBD！',
      '② <b>斜边中线造等腰 + 三线合一</b>：中线把直角三角形切成两个等腰三角形，再连底边中点 F 直接出 EF ⊥ BD。',
      '③ <b>30° 角的双向判定</b>：不仅 30° ⇒ 对边是一半，反过来 Rt△ 中一条直角边等于斜边一半 ⇒ 所对锐角必为 30°！',
    ],
    formulas: '斜边中线 CD = ' + F('1', '2') + 'AB = AD = BD；30°-60°-90° 三边比 = 1 : ' + R('3') + ' : 2；45°-45°-90° 三边比 = 1 : 1 : ' + R('2') + '。',
    pitfalls: [
      '斜边中线定理只对「斜边」上的中线成立，直角边上的中线没有这个性质。',
      '30° 角所对的直角边是一半，邻边不是一半（邻边是 ' + F(R('3'), '2') + ' 倍斜边）。',
      '双直角共斜边题干没连中线 EB、ED 时，孩子常干瞪眼找不到全等或等腰。',
    ],
    order: '① 确认图形里有几个 90° 直角与公共斜边 → ② 看到「斜边中点」条件反射连中线 → ③ 标出相等线段 EB = ED = EA = EC → ④ 用等腰三线合一或 30° 性质求证/求长。',
    cheat: '只要题目同时出现「两个直角」+「斜边中点」，闭眼先连两条斜边中线！立刻生出等腰三角形，90% 的思路瞬间打通。',
    exams: [
      {
        src: '2025 上海某区八上期末 · 解答题 #23（双直角共斜边）',
        svg: svg221_23(),
        stem: '23. 已知：如图，∠ABC = ∠ADC = 90°，点 E、F 分别是 AC、BD 的中点。<br/>（1）求证：EF ⊥ BD；<br/>（2）若 ∠BAD = 30°，AC = 8（B、D 在 AC 同侧），求 BD 的长。',
        ans: '（1）见解析；（2）BD = 4',
        analysis: '（1）连 BE、DE，由斜边中线得 BE = DE = ' + F('1', '2') + 'AC，再由等腰三线合一即证 EF ⊥ BD；（2）由等腰外角推出 ∠BED = 2∠BAD = 60° ⇒ 等边 △EBD！',
        detail: '（1）连接 BE、DE。∵ ∠ABC = ∠ADC = 90°，E 为 AC 中点，∴ BE = ' + F('1', '2') + 'AC = DE；又 F 为 BD 中点，由等腰三角形三线合一得 <b>EF ⊥ BD</b>；<br/>（2）∵ AE = BE = DE = 4，由等边对等角与外角关系得 ∠BED = 2∠BAD = 60° ⇒ △EBD 为等边三角形 ⇒ <b>BD = BE = 4</b>。',
      },
      {
        src: '2025 上海某区八上期末 · 压轴填空 #33（折叠分类）',
        svg: '',
        stem: '33. 在 △ABC 中，∠ABC = 30°，AB = AC = <span class="whitespace-nowrap">2' + R('3') + '</span>，点 D 是 BC 边上一点，将 △ACD 沿 AD 折叠得到 △AED，若 ∠CDE = 120°，求 CD 的长。',
        ans: '2 或 4',
        analysis: '等腰 30°-30°-120° 三角形底边 BC = 6；折叠得 ∠ADC = ∠ADE，注意 E 在 BC 上方或下方导致 ∠ADC = 60° 或 120° 两种情况！',
        detail: '① 作高 AH ⊥ BC，由 30° 性质得 AH = ' + R('3') + '，BH = HC = 3 ⇒ BC = 6；② 由折叠 ∠ADC = ∠ADE：情况一（折向内部），2∠ADC = 120° ⇒ ∠ADC = 60°，在 Rt△AHD 中 ∠HAD = 30° ⇒ DH = 1 ⇒ CD = HC − DH = <b>2</b>；情况二（折向外部），360° − 2∠ADC = 120° ⇒ ∠ADC = 120° ⇒ D 在 H 左侧 1 处 ⇒ CD = HC + DH = <b>4</b>。',
      },
    ],
  },
  {
    code: '20.7',
    name: '二次根式混合运算与化简求值',
    chapter: '第20章 二次根式',
    level: '必考',
    freq: '出现 56 次 / 68 套上海期末卷 · 期中期末送分防坑点',
    oneLiner: '混合运算就是「把根式当字母算」：平方差、完全平方照搬，<b>先化简再代入</b>，结果必化最简且分母不含根号。',
    methods: [
      '① <b>先化简单项再合并</b>：' + R('48') + ' = <span class="whitespace-nowrap">4' + R('3') + '</span>，' + R(F('1', '3')) + ' = ' + F(R('3'), '3') + '，变成同类二次根式后直接合并系数。',
      '② <b>分母有理化套平方差</b>：' + F('1', R('3') + ' − ' + R('2')) + ' 上下同乘 (' + R('3') + ' + ' + R('2') + ')，分母瞬间变成 3 − 2 = 1！',
      '③ <b>对称式整体代入</b>：已知 a、b 互为有理化因式时，先算 a + b 与 ab，再把目标式变形整体代入，绝不硬展开！',
    ],
    formulas: '(' + R('a') + ' + ' + R('b') + ')(' + R('a') + ' − ' + R('b') + ') = a − b；(' + R('a') + ' ± ' + R('b') + ')² = a + b ± 2' + R('ab') + '；' + F('1', R('n+1') + ' − ' + R('n')) + ' = ' + R('n+1') + ' + ' + R('n') + '。',
    pitfalls: [
      '完全平方中间项漏掉系数 2：(' + R('3') + ' + ' + R('2') + ')² 中间项是 <span class="whitespace-nowrap">2' + R('6') + '</span>，不是 ' + R('6') + '。',
      '化简求值不先化简直接硬代，算到一半符号和根号全乱。',
      '开方带字母忘判断正负：' + R('a²') + ' = |a|，当 a &lt; 0 时等于 −a 不是 a！',
    ],
    order: '① 括号内先化最简二次根式与分母有理化 → ② 能用平方差/完全平方先套公式 → ③ 合并同类二次根式 → ④ 求值题先变形成 a+b、ab 再整体代入。',
    cheat: '看到分母是「' + R('3') + ' − ' + R('2') + '」这种差或和，第一反应就是上下同乘它的“孪生兄弟”（改中间符号），分母立刻变整数！',
    exams: [
      {
        src: '2025 上海某区八上期末 · 计算解答 #19',
        svg: '',
        stem: '19. 计算：（' + R('48') + ' − 3' + R(F('1', '3')) + '）÷ ' + R('3') + ' +（' + R('2') + ' + 1）（' + R('2') + ' − 1）。',
        ans: '4',
        analysis: '前项先把括号里化简成同类二次根式再除以 ' + R('3') + '（或用分配律直接除），后项直接套平方差公式。',
        detail: '① 化简括号内：' + R('48') + ' = <span class="whitespace-nowrap">4' + R('3') + '</span>，3' + R(F('1', '3')) + ' = ' + R('3') + '，差为 <span class="whitespace-nowrap">3' + R('3') + '</span>；② <span class="whitespace-nowrap">3' + R('3') + '</span> ÷ ' + R('3') + ' = 3；③ 平方差：(' + R('2') + ' + 1)(' + R('2') + ' − 1) = 2 − 1 = 1；④ 原式 = 3 + 1 = <b>4</b>。',
      },
      {
        src: '2025 上海某区八上期末 · 化简求值 #23',
        svg: '',
        stem: '23. 已知 a = ' + F('1', R('3') + ' − ' + R('2')) + '，b = ' + F('1', R('3') + ' + ' + R('2')) + '，求代数式 a² − ab + b² 的值。',
        ans: '9',
        analysis: '千万别直接代入平方！先分别分母有理化得 a、b，再算出 a + b 与 ab，用 a² − ab + b² = (a + b)² − 3ab 一步到位。',
        detail: '① 分母有理化：a = ' + R('3') + ' + ' + R('2') + '，b = ' + R('3') + ' − ' + R('2') + '；② 算出整体量：a + b = <span class="whitespace-nowrap">2' + R('3') + '</span>，ab = 3 − 2 = 1；③ 原式 = (a + b)² − 3ab = (<span class="whitespace-nowrap">2' + R('3') + '</span>)² − 3×1 = 12 − 3 = <b>9</b>。',
      },
    ],
  },
  {
    code: '22.8',
    name: '等腰·等边三角形',
    chapter: '第22章 直角三角形',
    level: '必考',
    freq: '出现 61 次 / 68 套上海期末卷 · 分类讨论与折叠高发区',
    oneLiner: '等腰三角形「等边对等角、等角对等边」+「<b>三线合一</b>」；有一个角是 60° 的等腰三角形就是等边三角形。',
    methods: [
      '① <b>三线合一证垂直/平分</b>：只要确定 AB = AC，顶角平分线、底边中线、底边高知道任意一条，另外两条免费白送！',
      '② <b>折叠 + 斜边中线 ⇒ 等边三角形</b>：Rt△ 斜边中线生出等腰，再配合翻折角翻倍，常直接推出 60° 变等边！',
      '③ <b>无图分类讨论必画双图</b>：已知一角未指明顶角/底角、已知一腰上的高未指明锐角/钝角三角形，必分两种情况！',
    ],
    formulas: '等边三角形（边长 a）：高 h = ' + F(R('3'), '2') + 'a，面积 S = ' + F(R('3'), '4') + 'a²；等腰底角 = ' + F('180° − 顶角', '2') + '。',
    pitfalls: [
      '已知等腰两边求周长，忘记检验「两边之和大于第三边」（如 3、3、7 围不成三角形）。',
      '三线合一只针对「底边」上的三条线，腰上的中线和高并不重合。',
      '“一腰上的高与另一腰夹角为 30°”只画锐角三角形漏掉钝角三角形（高在三角形外部！）。',
    ],
    order: '① 先找相等边或相等角锁定等腰 → ② 有底边中点/高/角平分线立刻用三线合一 → ③ 有 60° 立刻升级等边三角形 → ④ 题干无图必查是否需分类讨论。',
    cheat: '等腰题丢分 80% 栽在「只写了一种情况」——凡是题干没配图、问“边长/角度是多少”，先问自己：锐角和钝角、腰和底是不是有两种画法？',
    exams: [
      {
        src: '2025 上海某区八上期末 · 填空压轴 #18（折叠 + 等边）',
        svg: svg228_18(),
        stem: '18. 如图，在 Rt△ABC 中，∠ACB = 90°，AC = 2，D 是 AB 的中点，把 △BCD 沿 CD 所在直线翻折，点 B 落在点 E 处。如果 CE ⊥ AB，那么 BE = ______。',
        ans: '<span class="whitespace-nowrap">2' + R('3') + '</span>',
        analysis: '斜边中线得 CD = BD ⇒ ∠BCD = ∠B；翻折得 ∠ECD = ∠BCD = ∠B；再由 CE ⊥ AB 列出 3∠B = 90° ⇒ ∠B = 30° ⇒ 等边 △BCE！',
        detail: '① ∵ ∠ACB = 90°，D 为 AB 中点，∴ CD = BD ⇒ ∠BCD = ∠B；② 翻折得 CE = CB，∠ECD = ∠BCD = ∠B ⇒ ∠BCE = 2∠B；③ ∵ CE ⊥ AB，在直角三角形中 ∠B + ∠BCE = 90° ⇒ 3∠B = 90° ⇒ ∠B = 30°；④ ∴ ∠BCE = 60°，且 CE = CB ⇒ △BCE 为等边三角形；又 AC = 2、∠B = 30° ⇒ AB = 4、BC = <span class="whitespace-nowrap">2' + R('3') + '</span> ⇒ <b>BE = BC = <span class="whitespace-nowrap">2' + R('3') + '</span></b>。',
      },
      {
        src: '2025 上海某区八上期末 · 分类讨论高频题型',
        svg: '',
        stem: '15. 已知等腰三角形一腰上的高与另一腰的夹角为 30°，则该等腰三角形的顶角度数为 ______。',
        ans: '60° 或 120°',
        analysis: '题干没说这是锐角还是钝角等腰三角形！高在内部时顶角是 90° − 30° = 60°；高在外部时顶角外角是 60°，顶角为 120°！',
        detail: '① <b>锐角等腰三角形（高在内部）</b>：腰上高 BD ⊥ AC，在 Rt△ABD 中，顶角 ∠A = 90° − 30° = <b>60°</b>；<br/>② <b>钝角等腰三角形（高在外部）</b>：高 BD 落于 CA 延长线上，Rt△ABD 中 ∠BAD = 90° − 30° = 60°，故钝角顶角 = 180° − 60° = <b>120°</b>。',
      },
    ],
  },
]

export const LOCKED_KPS = [
  ['第19章 实数（全章 7 考点）', ['19.1 平方根与算术平方根（28次）', '19.2 立方根（11次）', '19.3 无理数与实数分类（22次）', '19.4 实数与数轴（14次）', '19.5 绝对值·相反数·大小比较（9次）', '19.6 实数运算与估算（14次）', '19.7 科学记数法与近似数（15次）']],
  ['第20章 二次根式（其余考点）', ['20.1 概念与有意义（44次）', '20.2 最简二次根式（41次）', '20.3 同类二次根式（40次）', '20.4 分母有理化（29次）', '20.5 二次根式加减（8次）', '20.6 二次根式乘除（10次）', '20.8 性质与非负性（16次）']],
  ['第21章 一元二次方程（其余考点）', ['21.1 定义与一般形式（27次）', '21.2 因式分解法（21次）', '21.3 配方法（29次）', '21.4 公式法与开平方（18次）', '21.6 韦达定理（错题本已体验 · 31次）', '21.7 方程的解与求参（16次）', '21.8 实际应用（55次）', '21.9 分式方程与增根（41次）', '21.10 实数范围因式分解（44次）', '21.11 综合求解（95次）']],
  ['第22章 直角三角形（其余考点）', ['22.2 直角三角形判定（8次）', '22.3 勾股定理（首页已展示 · 168次）', '22.4 勾股定理逆定理（43次）', '22.5 角平分线与内心（77次）', '22.6 全等三角形·HL（43次）', '22.7 垂直平分线（38次）', '22.9 轨迹·尺规·折叠（58次）']],
]

export function createInitialMistakes() {
  return [
    {
      id: 'M001',
      qno: '第 5 题（选择）',
      kp: '19.7 科学记数法与近似数',
      photo: './demo-photos/M001.jpg',
      caption: 'M001 · 八上数学小练习第 5 题（真实纸质卷实拍裁剪 · 已脱敏）',
      studentAns: '选 B（1.5×10¹¹）',
      correctAns: 'A（1.5×10⁸）',
      wrong: '3×10⁸ × 500 算成了 1.5×10¹¹，直接拿这个数去选项里找 B。但题目的速度单位是 m/s，算出来是 1.5×10¹¹ m（米），括号里要的是 km（千米）——少做了一步 ÷1000，指数多留了 3。',
      why: '算完“距离 = 速度 × 时间”就直接选答案，没回头看括号里的单位 km。科学记数法题的坑几乎都在单位上：速度给 m/s、时间给 s，问的却是 km。',
      fix: '1）读题时把单位圈出来：m/s、s、km——不统一就先换算。2）1 km = 10³ m，m 化 km 是指数减 3：10¹¹ → 10⁸。3）选完在单位上停一秒再确认。',
      steps: '① s = vt = 3×10⁸ × 500 = 1.5×10¹¹ m；② 换单位：1.5×10¹¹ m = 1.5×10⁸ km；③ 检验常识：地球到太阳约 1.5 亿千米，选 A。',
      checks: [
        { id: 'm1-1', tag: '同考法 1 · 2025 上海某区期末模拟', stem: '已知光在真空中的传播速度约为 3×10⁸ m/s，太阳光到达地球约需 500 s，则地球到太阳的距离约为（  ）km。（科学记数法）', opts: 'A. 1.5×10⁸ &nbsp;&nbsp; B. 1.5×10¹¹ &nbsp;&nbsp; C. 0.15×10⁹ &nbsp;&nbsp; D. 15×10⁷', ans: 'A（1.5×10⁸ km，m → km 除以 10³）', res: '' },
        { id: 'm1-2', tag: '同考法 2 · 2025 上海某区期末模拟', stem: '某芯片光刻线宽为 7 nm（1 m = 10⁹ nm），用科学记数法表示 7 nm 等于（  ）m。', opts: 'A. 7×10⁻⁹ &nbsp;&nbsp; B. 7×10⁻⁸ &nbsp;&nbsp; C. 0.7×10⁻⁸ &nbsp;&nbsp; D. 7×10⁹', ans: 'A（7×10⁻⁹ m，先圈出 nm → m 换算）', res: '' },
        { id: 'm1-3', tag: '同考法 3 · 2025 上海某区期末模拟', stem: '声音在空气中速度约 340 m/s，雷声经 10 s 传到耳边，打雷处距人约（  ）km。', opts: 'A. 3.4×10³ &nbsp;&nbsp; B. 3.4 &nbsp;&nbsp; C. 3.4×10² &nbsp;&nbsp; D. 0.34', ans: 'B（3400 m = 3.4 km，切忌直接写 3.4×10³）', res: '' },
      ],
    },
    {
      id: 'M009',
      qno: '第 22 题（解答）',
      kp: '21.6 韦达定理 + Δ≥0 最值',
      photo: './demo-photos/M009.jpg',
      caption: 'M009 · 八上数学小练习第 22 题（真实纸质卷实拍裁剪 · 已脱敏）',
      studentAns: '仅配方写了 (x−p)²−2p+4=0，后面空白',
      correctAns: '49（当 p = 2 时取到）',
      wrong: '抄了一遍方程、把它配成 (x−p)² − 2p + 4 = 0 就卡住了：没有转而用韦达把 (m+5)(n+5) 用 p 表示，也没有用判别式 Δ ≥ 0 去卡 p 的范围。',
      why: '看到“m、n 是两根”没条件反射写 m+n、mn；更隐蔽的坑是配方得 (p+4)² + 13 后若不管 p 的范围会错答顶点值 13，含参方程必须靠 Δ ≥ 0 定范围（p ≥ 2）。',
      fix: '1）见两根先写韦达两式；2）目标式展开成 mn 与 m+n 整体代入；3）含参最值第一行必写 Δ ≥ 0 定范围，顶点不在范围内取端点！',
      steps: '① Δ = (−2p)² − 4(p²−2p+4) = 8p − 16 ≥ 0 ⇒ p ≥ 2；② m+n = 2p，mn = p²−2p+4；③ 原式 = p²+8p+29 = (p+4)²+13；④ ∵ p ≥ 2，取端点 p = 2 得最小值 49。',
      checks: [
        { id: 'm9-1', tag: '同考法 1 · 韦达对称式模拟', stem: '方程 x² − 4x + 1 = 0 两根为 a、b，则 a² + b² = ______。', opts: '', ans: '14（4² − 2×1）', res: '' },
        { id: 'm9-2', tag: '同考法 2 · Δ≥0 定范围模拟', stem: '关于 x 的方程 x² − 2mx + m² − 2m + 6 = 0 有两实根，m 的取值范围是 ______。', opts: '', ans: 'm ≥ 3', res: '' },
        { id: 'm9-3', tag: '同考法 3 · 端点取最值模拟', stem: '方程 x² − 2px + p² − 2p + 4 = 0 两根为 x₁、x₂，求 (x₁+1)(x₂+1) 的最小值。', opts: '', ans: '9（当 p = 2 时取到）', res: '' },
      ],
    },
  ]
}

export const COMPARE_ROWS = [
  ['学科与新教材覆盖', '✅ 上海八上五科全覆盖（数/物/化/英/语 115 考点）', '⚠️ 通用全国版，难对准上海五四新教材', '⚠️ 仅拍单题，无五科系统地图', '❌ 单科计费，五科成本极高'],
  ['付费与使用方式', '✅ 一次买断、无订阅续费，反复学习', '¥3,999 – ¥6,999', '按年连续订阅扣费', '¥300+/小时（按学期过万）'],
  ['一键打印 A4 空白错题卷', '✅ 自动藏红叉 + 留草稿区 + 家长详解页', '⚠️ 部分机型需另购打印机', '⚠️ 多数需额外开打印会员', '❌ 无'],
  ['是否严控新教材不超纲', '✅ 死锁上海八上五科课标 + 校本一键放行开关', '⚠️ 通用题库常混超纲解法', '❌ 经常用相似/三角比/九年级语法', '✅ 看老师水平'],
  ['互动工坊与剥洋葱拆解', '✅ 64 套原生互动工坊（几何/理化实验/精听/双栏阅读）', '❌ 多为录播视频不可步进', '❌ 只有静态文字解析', '✅ 现场手画'],
  ['手机拍卷 → 同考法 3 题', '✅ 同 Wi-Fi 一扫直传，3 题全对才过关', '⚠️ 需用自带摄像头/云端', '⚠️ 搜单题为主，难按考法配', '❌ 需人工整理'],
  ['隐私与数据掌控', '✅ 数据全存自家电脑，随时一键备份导出', '⚠️ 绑定云端账号', '❌ 强联网 + 上传照片', '—'],
]

export const FAQS = [
  { q: '不懂电脑和复杂配置，普通家长能直接上手吗？', a: '完全可以！本网页体验版打开就能直接试，免注册、免下载、免任何配置。桌面完整版的五科核心复习功能（115 个新教材考点、64 个互动专题与作文工坊、484 道零超纲母题与 A4 空白卷打印）同样 100% 离线打开即用；手机拍卷在推广期内也自带免配置官方免费通道，开箱即可直接拍！' },
  { q: '支持哪些学科？理化英语文也严格防超纲吗？', a: '上海八年级上五科（数学 / 物理 / 化学 / 英语 / 语文）已全部就绪！每科都有独立护眼主题色与新教材防超纲护栏（如数学禁相似/建系、物理默认拦截密度、化学默认拦截专题4水、英语拦截九年级从句、语文拦截旧教材《昆虫记》与八下古诗文），且支持家长按自家学校进度一键放行校本超前项。' },
  { q: '支持 Windows、Mac 还是 iPad？家里两台设备怎么算授权？', a: '当前优先提供 Windows 10/11 绿色便携版（双击即用，macOS 原生版可在本页免费登记预约）。1 枚激活码支持绑定 2 台电脑，家里同一 Wi-Fi 下的手机和 iPad 扫码即可拍卷或大屏浏览，不占用电脑授权名额。' },
  { q: '不放心独立软件，买完不合适能退吗？换电脑错题会丢吗？', a: '正式发售将配套「先免费体验 + 7 天无理由退款 + 作者一对一售后」保障。孩子的五科全部错题、实拍照片与打卡记录全部存在本地 user_data/ 目录，软件内支持一键导出 .zip 完整备份，换新电脑一键恢复 100% 不丢失。' },
  { q: '内置题目和精讲内容有版权风险吗？后续年级怎么升级？', a: '对外发行的桌面版与本体验站 100% 不包含任何第三方教辅解析截图或扫描卷。所有考点精讲、互动工坊、21 页仿真期末真卷地图与原创母题均为自主重构编写并通过零超纲校验。当前上海八上五科已完整就绪，后续将按年级/学期陆续推出（优先八下），老用户享有专属老客折扣，全程一次买断无订阅。' },
]
