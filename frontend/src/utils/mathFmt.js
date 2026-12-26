/**
 * 学径 LearnBox · 全局离线印刷级数学公式渲染器（与 backend/math_fmt.py 100% 同步）。
 *
 * 自动把全项目任意文本中的：
 * 1) 裸根号 √(...)、√3、√20、√a -> 带完整顶部横线的真根号；
 * 2) 数学分数 (1/2)、1/(√3-√2)、(a+b)/2、AC/2、-b/a、24/5 -> 标准上下分子分母分式；
 * 3) [c1:...]..[c4:...] -> 彩色条件底纹 + 右上角圆形数字角标；
 * 4) 保护 URL、路径、日期、物理单位 m/s 与计数比例（如 40/68 套、51/51 题）不被误伤。
 */

const COUNT_UNITS = '套题个张页次人天步模型考点待通开放册分'

function escHtml(s) {
  return String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function readDelimited(s, start, openCh, closeCh) {
  if (start >= s.length || s[start] !== openCh) return ['', start]
  let depth = 0
  for (let i = start; i < s.length; i++) {
    if (s[i] === openCh) depth++
    else if (s[i] === closeCh) {
      depth--
      if (depth === 0) return [s.slice(start + 1, i), i + 1]
    }
  }
  return [s.slice(start + 1), s.length]
}

function upgradeRadicals(text) {
  let out = ''
  let i = 0
  const n = text.length
  while (i < n) {
    if (text[i] === '√') {
      if (i + 1 < n && text[i + 1] === '(') {
        const [inner, nxt] = readDelimited(text, i + 1, '(', ')')
        out += `\\sqrt{${upgradeRadicals(inner)}}`
        i = nxt
        continue
      }
      const m = text.slice(i + 1).match(/^([0-9]+(?:\.[0-9]+)?|[A-Za-zΔπ][₀₁₂0-9²³]*(?:\^[0-9]+)?|\|[^|\n]+\|)/)
      if (m) {
        out += `\\sqrt{${m[1]}}`
        i += 1 + m[1].length
        continue
      }
    }
    out += text[i]
    i++
  }
  return out
}

const UNICODE_FRACS = {
  '½': '\\frac{1}{2}',
  '⅓': '\\frac{1}{3}',
  '⅔': '\\frac{2}{3}',
  '¼': '\\frac{1}{4}',
  '¾': '\\frac{3}{4}',
  '⅕': '\\frac{1}{5}',
  '⅖': '\\frac{2}{5}',
  '⅗': '\\frac{3}{5}',
  '⅘': '\\frac{4}{5}',
  '⅙': '\\frac{1}{6}',
  '⅚': '\\frac{5}{6}',
  '⅛': '\\frac{1}{8}',
  '⅜': '\\frac{3}{8}',
  '⅝': '\\frac{5}{8}',
  '⅞': '\\frac{7}{8}',
}

const TERM_SRC = '(?:[0-9]*\\\\sqrt\\{[^{}]+\\}|[0-9]+[A-Za-z]{1,2}[₀₁₂0-9²³]*|[A-Za-z]{1,2}[₀₁₂0-9²³]*|[0-9]+)'
const TERM_END_RE = new RegExp(TERM_SRC + '$')
const TERM_START_RE = new RegExp('^' + TERM_SRC)
const PAREN_TERM_FRAC_RE = new RegExp('\\(\\s*(' + TERM_SRC + ')\\s*\\/\\s*(' + TERM_SRC + ')\\s*\\)', 'g')
const SIMPLE_FRAC_RE = new RegExp('(^|[^A-Za-z0-9_/\\\\])(' + TERM_SRC + ')\\/(?!\\/)(' + TERM_SRC + ')(?![A-Za-z0-9_/])', 'g')

function readDelimitedBack(s, endPos, openCh, closeCh) {
  if (endPos < 0 || endPos >= s.length || s[endPos] !== closeCh) return ['', endPos]
  let depth = 0
  for (let i = endPos; i >= 0; i--) {
    if (s[i] === closeCh) depth++
    else if (s[i] === openCh) {
      depth--
      if (depth === 0) return [s.slice(i, endPos + 1), i]
    }
  }
  return ['', endPos]
}

function upgradeBracketFracs(s) {
  let changed = true
  let guard = 0
  while (changed && guard < 12) {
    changed = false
    guard++
    for (let i = 0; i < s.length; i++) {
      if (s[i] === '/' && (i === 0 || s[i - 1] !== '/') && (i + 1 >= s.length || s[i + 1] !== '/')) {
        let lEnd = i - 1
        while (lEnd >= 0 && s[lEnd] === ' ') lEnd--
        let numStart = -1
        let numExpr = ''
        let hasLeftGroup = false
        if (lEnd >= 0) {
          let expSuf = ''
          let scanEnd = lEnd
          while (scanEnd >= 0 && (s[scanEnd] === '²' || s[scanEnd] === '³')) {
            expSuf = s[scanEnd] + expSuf
            scanEnd--
          }
          if (scanEnd >= 0 && (s[scanEnd] === ')' || s[scanEnd] === ']')) {
            const och = s[scanEnd] === ')' ? '(' : '['
            const [grp, st] = readDelimitedBack(s, scanEnd, och, s[scanEnd])
            const isCond = och === '[' && grp.length >= 4 && grp[1] === 'c' && '1234'.includes(grp[2]) && grp[3] === ':'
            if (grp && !isCond && !grp.includes('\n')) {
              numStart = st
              numExpr = expSuf ? grp + expSuf : grp.slice(1, -1).trim()
              hasLeftGroup = true
            }
          }
          if (!hasLeftGroup) {
            const mLeft = s.slice(0, lEnd + 1).match(TERM_END_RE)
            if (mLeft) {
              const st = lEnd + 1 - mLeft[0].length
              if (st === 0 || !/[A-Za-z0-9_/\\]/.test(s[st - 1])) {
                numStart = st
                numExpr = mLeft[0]
              }
            }
          }
        }

        let rStart = i + 1
        while (rStart < s.length && s[rStart] === ' ') rStart++
        let denEnd = -1
        let denExpr = ''
        let hasRightGroup = false
        if (rStart < s.length && (s[rStart] === '(' || s[rStart] === '[')) {
          const cch = s[rStart] === '(' ? ')' : ']'
          const isCond = s[rStart] === '[' && rStart + 3 < s.length && s[rStart + 1] === 'c' && '1234'.includes(s[rStart + 2]) && s[rStart + 3] === ':'
          if (!isCond) {
            const [inner, nxt0] = readDelimited(s, rStart, s[rStart], cch)
            let nxt = nxt0
            if (nxt > rStart + 1 && !inner.includes('\n')) {
              let expSuf = ''
              while (nxt < s.length && (s[nxt] === '²' || s[nxt] === '³')) {
                expSuf += s[nxt]
                nxt++
              }
              denEnd = nxt
              denExpr = expSuf ? s[rStart] + inner + cch + expSuf : inner.trim()
              hasRightGroup = true
            }
          }
        }
        if (!hasRightGroup) {
          const mRight = s.slice(rStart).match(TERM_START_RE)
          if (mRight) {
            const nxt = rStart + mRight[0].length
            if (nxt >= s.length || !/[A-Za-z0-9_/]/.test(s[nxt])) {
              denEnd = nxt
              denExpr = mRight[0]
            }
          }
        }

        if (numStart >= 0 && denEnd > i && (hasLeftGroup || hasRightGroup)) {
          const hasCnNum = /[\u4e00-\u9fff]/.test(numExpr)
          const hasCnDen = /[\u4e00-\u9fff]/.test(denExpr)
          const badCn =
            (hasCnNum && hasCnDen) ||
            (hasCnNum && (!hasLeftGroup || numExpr.length > 14 || /[，。；：！？、]/.test(numExpr))) ||
            (hasCnDen && (!hasRightGroup || denExpr.length > 14 || /[，。；：！？、]/.test(denExpr)))
          if (!badCn) {
            s = s.slice(0, numStart) + `\\frac{${numExpr}}{${denExpr}}` + s.slice(denEnd)
            changed = true
            break
          }
        }
      }
    }
  }
  return s
}

export function normalizeMathSyntax(text) {
  if (!text) return ''
  let s = String(text)
  const saved = []
  s = s.replace(/https?:\/\/\S+|\/api\/\S+|\b\d{4}\/\d{1,2}\/\d{1,2}\b|\b\d+(?:\/\d+){2,}\b/g, (m) => {
    const id = saved.length
    saved.push(m)
    return `\u0000P${id}\u0000`
  })

  for (const [uch, rep] of Object.entries(UNICODE_FRACS)) {
    if (s.includes(uch)) s = s.split(uch).join(rep)
  }

  s = upgradeRadicals(s)

  // (1/2) -> \frac{1}{2}
  s = s.replace(PAREN_TERM_FRAC_RE, (_, a, b) => `\\frac{${a.trim()}}{${b.trim()}}`)

  // 含括号/方括号/幂次的复杂分式
  s = upgradeBracketFracs(s)

  // 带空格的根式除法：\sqrt{a} / \sqrt{b}
  s = s.replace(/([0-9]*\\sqrt\{[^{}]+\})\s+\/\s+([0-9]*\\sqrt\{[^{}]+\})/g, (_, a, b) => `\\frac{${a}}{${b}}`)

  // 常规 token/token（支持 24\sqrt{13}/13、3\sqrt{2}/2、2BM/\sqrt{3}、3PB²/4、b/2a 等，跳过物理化学单位、化学式并列、常见英文双字母词与计数比例）
  const unitSet = new Set(['m/s', 'km/h', 'km/s', 'cm/s', 'm/min', 'g/ml', 'g/cm', 'mg/l', 'ml/min', 'ml/s', 'g/l'])
  const enTwoLetter = new Set(['am', 'an', 'as', 'at', 'be', 'by', 'do', 'go', 'he', 'if', 'in', 'is', 'it', 'me', 'my', 'no', 'of', 'ok', 'on', 'or', 'so', 'to', 'up', 'us', 'we'])
  const chemTokenRe = /^(?:[A-Z][A-Za-z₀₁₂₃₄₅₆₇₈₉]*[₀₁₂₃₄₅₆₇₈₉][A-Za-z₀₁₂₃₄₅₆₇₈₉]*|CO|CuO|MgO|CaO|HCl|NaCl|PM|Ca|Cl|Cu|Fe|Mg|Na|Zn|Al|Si|Mn|Ag|Ba|Hg|He)$/
  s = s.replace(SIMPLE_FRAC_RE, (full, lead, num, den, offset, src) => {
    if (unitSet.has(`${num.toLowerCase()}/${den.toLowerCase()}`)) return full
    if (enTwoLetter.has(num.toLowerCase()) || enTwoLetter.has(den.toLowerCase())) return full
    if (/^[A-F]$/.test(num) && /^[A-F]$/.test(den) && den.charCodeAt(0) === num.charCodeAt(0) + 1) return full
    if (chemTokenRe.test(num) || chemTokenRe.test(den)) return full
    if (/^\d+$/.test(num) && /^\d+$/.test(den)) {
      const after = src.slice(offset + full.length, offset + full.length + 4).trimStart()
      const before = src.slice(Math.max(0, offset - 4), offset + lead.length)
      if (after && COUNT_UNITS.includes(after[0])) return full
      if (/覆盖|已学|已做|共|第|通关|开放|检验|通过/.test(before)) return full
    }
    return `${lead}\\frac{${num}}{${den}}`
  })

  for (let idx = 0; idx < saved.length; idx++) {
    s = s.replace(`\u0000P${idx}\u0000`, saved[idx])
  }
  return s
}

const UNI_SUB_PAIRS = [
  ['₀', '0'], ['₁', '1'], ['₂', '2'], ['₃', '3'], ['₄', '4'],
  ['₅', '5'], ['₆', '6'], ['₇', '7'], ['₈', '8'], ['₉', '9'],
]

function renderPlain(seg) {
  let esc = escHtml(seg)
  // 化学反应条件箭头：—点燃→、—MnO₂→、—加热→、—MnO₂/加热→、—通电→、—高温→
  esc = esc.replace(
    /—([^—→\n]{1,14})→/g,
    '<span class="chem-arrow"><span class="chem-cond">$1</span><span class="chem-shaft">───→</span></span>',
  )
  esc = esc.replace(/²/g, '<sup class="m-sup">2</sup>').replace(/³/g, '<sup class="m-sup">3</sup>')
  esc = esc.replace(/\^\{([^}]+)\}/g, '<sup class="m-sup">$1</sup>')
  esc = esc.replace(/\^(-?[0-9]+|[a-zA-Z])/g, '<sup class="m-sup">$1</sup>')
  esc = esc.replace(/_\{([^}]+)\}/g, '<sub class="m-sub">$1</sub>')
  esc = esc.replace(/([A-Za-z])_([0-9])/g, '$1<sub class="m-sub">$2</sub>')
  // 常见 ASCII 化学式下标自动美化（兼容 AI 拍卷 OCR 输出的 H2O2/CO2/CaCO3/MnO2 等）
  esc = esc.replace(/\b(H2O2|H2O|H2CO3|CO2|SO2|NO2|MnO2|KClO3|KMnO4|K2MnO4|CaCO3|Fe3O4|P2O5|Al2O3|Fe2O3|O2|O3|N2|H2|Cl2|CH4|NH3)\b/g, (m) =>
    m.replace(/(\d+)/g, '<sub class="m-sub">$1</sub>'),
  )
  for (const [uch, dch] of UNI_SUB_PAIRS) {
    if (esc.includes(uch)) esc = esc.split(uch).join(`<sub class="m-sub">${dch}</sub>`)
  }
  return esc
}

function renderInner(text) {
  const out = []
  let buf = ''
  let i = 0
  const n = text.length
  const flush = () => {
    if (buf) {
      out.push(renderPlain(buf))
      buf = ''
    }
  }

  while (i < n) {
    if (text.startsWith('\\frac{', i)) {
      flush()
      const [numS, j] = readDelimited(text, i + 5, '{', '}')
      const [denS, k] = readDelimited(text, j, '{', '}')
      out.push(
        `<span class="m-frac"><span class="m-num">${renderInner(numS)}</span><span class="m-den">${renderInner(denS)}</span></span>`,
      )
      i = k
      continue
    }
    if (text.startsWith('\\sqrt{', i)) {
      flush()
      const [bodyS, j] = readDelimited(text, i + 5, '{', '}')
      out.push(
        '<span class="m-sqrt">' +
          '<svg class="m-sqrt-hook" viewBox="0 0 11 24" preserveAspectRatio="none" aria-hidden="true">' +
          '<path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" ' +
          'fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/>' +
          '</svg>' +
          `<span class="m-sqrt-body">${renderInner(bodyS)}</span>` +
          '</span>',
      )
      i = j
      continue
    }
    if (text[i] === '[' && i + 4 < n && text[i + 1] === 'c' && '1234'.includes(text[i + 2]) && text[i + 3] === ':') {
      const cid = text[i + 2]
      let depth = 1
      let j = i + 4
      while (j < n && depth > 0) {
        if (text[j] === '[') depth++
        else if (text[j] === ']') depth--
        j++
      }
      if (depth === 0) {
        flush()
        const inner = text.slice(i + 4, j - 1)
        out.push(`<span class="cond-tag cond-c${cid}">${renderInner(inner)}<span class="cond-num">${cid}</span></span>`)
        i = j
        continue
      }
    }
    buf += text[i]
    i++
  }
  flush()
  return out.join('')
}

export function renderMathHtml(text) {
  if (!text) return ''
  return normalizeMathSyntax(text)
    .split('\n')
    .map((ln) => renderInner(ln))
    .join('<br/>')
}
