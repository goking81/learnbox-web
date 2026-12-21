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

export function normalizeMathSyntax(text) {
  if (!text) return ''
  let s = String(text)
  const saved = []
  s = s.replace(/https?:\/\/\S+|\/api\/\S+|\b\d{4}\/\d{1,2}\/\d{1,2}\b/g, (m) => {
    const id = saved.length
    saved.push(m)
    return `\u0000P${id}\u0000`
  })

  s = upgradeRadicals(s)

  // (1/2) -> \frac{1}{2}
  s = s.replace(/\(\s*([A-Za-z0-9₁₂²³]+)\s*\/\s*([A-Za-z0-9₁₂²³]+)\s*\)/g, (_, a, b) => `\\frac{${a}}{${b}}`)
  // 1/(√3 - √2)
  s = s.replace(/([A-Za-z0-9₁₂²³]+|\\sqrt\{[^{}]+\})\s*\/\s*\(([^()\n]+)\)/g, (_, a, b) => `\\frac{${a}}{${b.trim()}}`)
  // (a+b)/(c+d)
  s = s.replace(/\(([^()\n]+)\)\s*\/\s*\(([^()\n]+)\)/g, (_, a, b) => `\\frac{${a.trim()}}{${b.trim()}}`)
  // (a+b)/2
  s = s.replace(/\(([^()\n]+)\)\s*\/\s*([A-Za-z0-9₁₂²³]+|\\sqrt\{[^{}]+\})/g, (_, a, b) => `\\frac{${a.trim()}}{${b}}`)

  // token/token（跳过物理单位与中文计数比例）
  const unitSet = new Set(['m/s', 'km/h', 'km/s', 'cm/s', 'm/min'])
  s = s.replace(
    /(^|[^A-Za-z0-9_/\\])(\\sqrt\{[^{}]+\}|[A-Za-z]{1,2}[₀₁₂0-9²³]*|[0-9]+)\/(?!\/)(\\sqrt\{[^{}]+\}|[A-Za-z]{1,2}[₀₁₂0-9²³]*|[0-9]+)(?![A-Za-z0-9_/])/g,
    (full, lead, num, den, offset, src) => {
      if (unitSet.has(`${num.toLowerCase()}/${den.toLowerCase()}`)) return full
      if (/^\d+$/.test(num) && /^\d+$/.test(den)) {
        const after = src.slice(offset + full.length, offset + full.length + 4).trimStart()
        const before = src.slice(Math.max(0, offset - 4), offset + lead.length)
        if (after && COUNT_UNITS.includes(after[0])) return full
        if (/覆盖|已学|已做|共|第|通关|开放|检验|通过/.test(before)) return full
      }
      return `${lead}\\frac{${num}}{${den}}`
    },
  )

  for (let idx = 0; idx < saved.length; idx++) {
    s = s.replace(`\u0000P${idx}\u0000`, saved[idx])
  }
  return s
}

function renderPlain(seg) {
  let esc = escHtml(seg)
  esc = esc.replace(/²/g, '<sup class="m-sup">2</sup>').replace(/³/g, '<sup class="m-sup">3</sup>')
  esc = esc.replace(/\^\{([^}]+)\}/g, '<sup class="m-sup">$1</sup>')
  esc = esc.replace(/\^([0-9a-zA-Z\-]+)/g, '<sup class="m-sup">$1</sup>')
  esc = esc.replace(/_\{([^}]+)\}/g, '<sub class="m-sub">$1</sub>')
  esc = esc.replace(/([A-Za-z])_([0-9])/g, '$1<sub class="m-sub">$2</sub>')
  esc = esc.replace(/₁/g, '<sub class="m-sub">1</sub>').replace(/₂/g, '<sub class="m-sub">2</sub>')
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
