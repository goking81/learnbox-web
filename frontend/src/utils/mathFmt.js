/**
 * 零外网依赖印刷级数学公式与彩色条件角标渲染器（与 backend/math_fmt.py 完全对齐）。
 * 支持嵌套 \frac{分子}{分母}、完整顶部横线 \sqrt{内容}、上下标、以及 [c1:...] 条件角标。
 */

function escHtml(s) {
  return String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function readBraced(s, start) {
  if (start >= s.length || s[start] !== '{') return ['', start]
  let depth = 0
  for (let i = start; i < s.length; i++) {
    if (s[i] === '{') depth++
    else if (s[i] === '}') {
      depth--
      if (depth === 0) return [s.slice(start + 1, i), i + 1]
    }
  }
  return [s.slice(start + 1), s.length]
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
      const [numS, j] = readBraced(text, i + 5)
      const [denS, k] = readBraced(text, j)
      out.push(
        `<span class="m-frac"><span class="m-num">${renderInner(numS)}</span><span class="m-den">${renderInner(denS)}</span></span>`,
      )
      i = k
      continue
    }
    if (text.startsWith('\\sqrt{', i)) {
      flush()
      const [bodyS, j] = readBraced(text, i + 5)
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
  return String(text)
    .split('\n')
    .map((ln) => renderInner(ln))
    .join('<br/>')
}
