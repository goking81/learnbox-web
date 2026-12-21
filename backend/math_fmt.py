# -*- coding: utf-8 -*-
"""学径 LearnBox · 全局零外网依赖印刷级数学公式与条件角标 HTML 渲染器。

全局自动升维规则（normalize_math_syntax）：
1. 自动把所有历史纯文本里的根号 √(...)、√3、√20、√a 转为带完整顶部横线的 \\sqrt{...}；
2. 自动把所有数学分数 (1/2)、1/(√3-√2)、(a+b)/2、AC/2、-b/a、24/5 转为上下堆叠 \\frac{分子}{分母}；
3. 严格保护非数学斜杠：URL、路径、日期、中文并列（错在哪 / 为什么错）以及计数比例（40/68 套、51/51 题、3/41 开放）绝不误伤！
"""
from __future__ import annotations

import html
import re
from typing import Tuple

MATH_CSS = """
.math-rich {
  line-height: 2.15;
  overflow: visible;
}
.m-frac {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  vertical-align: middle;
  margin: 0 3px;
  line-height: 1.15;
  font-size: 0.92em;
}
.m-frac > .m-num {
  display: block;
  width: 100%;
  box-sizing: border-box;
  padding: 0 5px 2px;
  border-bottom: 1.35px solid currentColor;
  text-align: center;
  white-space: nowrap;
}
.m-frac > .m-den {
  display: block;
  width: 100%;
  box-sizing: border-box;
  padding: 2px 5px 0;
  text-align: center;
  white-space: nowrap;
}
.m-sqrt {
  display: inline-flex;
  align-items: stretch;
  vertical-align: middle;
  margin: 2px 3px 0;
  line-height: 1.35;
}
.m-sqrt-hook {
  width: 11px;
  flex-shrink: 0;
  overflow: visible;
  display: block;
}
.m-sqrt-body {
  display: inline-block;
  border-top: 1.45px solid currentColor;
  padding: 4px 5px 1px 2px;
  margin-left: -0.5px;
  white-space: nowrap;
}
.m-sup {
  font-size: 0.72em;
  vertical-align: 0.42em;
  line-height: 0;
  margin-left: 0.5px;
}
.m-sub {
  font-size: 0.72em;
  vertical-align: -0.22em;
  line-height: 0;
  margin-left: 0.5px;
}
.cond-tag {
  display: inline-block;
  vertical-align: middle;
  padding: 2px 6px 3px;
  border-radius: 7px;
  font-weight: 600;
  margin: 2px 2px;
  line-height: 1.5;
}
.cond-c1 { background: #e6f6ee; color: #14533c; border-bottom: 2px solid #1f6f54; }
.cond-c2 { background: #e8f1ff; color: #1e40af; border-bottom: 2px solid #2563eb; }
.cond-c3 { background: #fef2f2; color: #991b1b; border-bottom: 2px solid #dc2626; }
.cond-c4 { background: #f3e8ff; color: #6b21a8; border-bottom: 2px solid #9333ea; }
.cond-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 15px;
  height: 15px;
  border-radius: 9999px;
  font-size: 10px;
  font-weight: 800;
  color: #fff;
  vertical-align: super;
  margin-left: 2px;
  line-height: 1;
}
.cond-c1 .cond-num { background: #1f6f54; }
.cond-c2 .cond-num { background: #2563eb; }
.cond-c3 .cond-num { background: #dc2626; }
.cond-c4 .cond-num { background: #9333ea; }
"""

_COUNT_UNITS = "套题个张页次人天步模型考点待通开放册分"


def _read_delimited(s: str, start: int, open_ch: str, close_ch: str) -> Tuple[str, int]:
    if start >= len(s) or s[start] != open_ch:
        return "", start
    depth = 0
    i = start
    while i < len(s):
        if s[i] == open_ch:
            depth += 1
        elif s[i] == close_ch:
            depth -= 1
            if depth == 0:
                return s[start + 1 : i], i + 1
        i += 1
    return s[start + 1 :], len(s)


def _upgrade_radicals(text: str) -> str:
    """将所有裸 √(...) 与 √数字/字母 升级为规范 \\sqrt{...}（支持嵌套）。"""
    out = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "√":
            if i + 1 < n and text[i + 1] == "(":
                inner, nxt = _read_delimited(text, i + 1, "(", ")")
                out.append(f"\\sqrt{{{_upgrade_radicals(inner)}}}")
                i = nxt
                continue
            m = re.match(r"([0-9]+(?:\.[0-9]+)?|[A-Za-zΔπ][₀₁₂0-9²³]*(?:\^[0-9]+)?|\|[^|\n]+\|)", text[i + 1 :])
            if m:
                out.append(f"\\sqrt{{{m.group(1)}}}")
                i = i + 1 + len(m.group(1))
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def normalize_math_syntax(text: str) -> str:
    """全局自动规范化：把所有历史纯文本里的 √ 与数学 / 升级为 \\sqrt{} 与 \\frac{}{}。"""
    if not text:
        return ""
    s = text

    # 保护 URL 与本地路径，避免其中的 '/' 被当作分数
    protected = []

    def _protect(m: re.Match) -> str:
        idx = len(protected)
        protected.append(m.group(0))
        return f"\x00P{idx}\x00"

    s = re.sub(r"https?://\S+|/api/\S+|\b\d{4}/\d{1,2}/\d{1,2}\b", _protect, s)

    # 1. 先升级所有裸 √(...) 与 √3 / √20 / √a 为 \sqrt{...}
    s = _upgrade_radicals(s)

    # 2. (分子/分母) 整体括号分数，如 S = (1/2)ab = (1/2)ch -> \frac{1}{2}ab
    s = re.sub(
        r"\((\s*[A-Za-z0-9₁₂²³]+)\s*/\s*([A-Za-z0-9₁₂²³]+\s*)\)",
        lambda m: f"\\frac{{{m.group(1).strip()}}}{{{m.group(2).strip()}}}",
        s,
    )

    # 3. 分子 / (分母表达式)，如 1/(√3 - √2) 或 1/(\sqrt{3} - \sqrt{2})
    s = re.sub(
        r"([A-Za-z0-9₁₂²³]+|\\sqrt\{[^{}]+\})\s*/\s*\(([^()\n]+)\)",
        lambda m: f"\\frac{{{m.group(1)}}}{{{m.group(2).strip()}}}",
        s,
    )

    # 4. (分子表达式) / 分母，如 (a+b)/2、(x₁+x₂)/(x₁x₂)
    s = re.sub(
        r"\(([^()\n]+)\)\s*/\s*\(([^()\n]+)\)",
        lambda m: f"\\frac{{{m.group(1).strip()}}}{{{m.group(2).strip()}}}",
        s,
    )
    s = re.sub(
        r"\(([^()\n]+)\)\s*/\s*([A-Za-z0-9₁₂²³]+|\\sqrt\{[^{}]+\})",
        lambda m: f"\\frac{{{m.group(1).strip()}}}{{{m.group(2)}}}",
        s,
    )

    # 5. 常规数学分式 token/token（如 24/5, AC/2, b/a, 1/x₁, \sqrt{3}/2），跳过计数比例如 40/68 套、3/4 题、m/s
    def _simple_frac(m: re.Match) -> str:
        num, den = m.group(1), m.group(2)
        end_pos = m.end()
        start_pos = m.start()
        # 跳过常见物理速度单位 m/s, km/h
        if (num.lower(), den.lower()) in {("m", "s"), ("km", "h"), ("km", "s"), ("cm", "s"), ("m", "min")}:
            return m.group(0)
        # 跳过「覆盖 40/68 套」「51/51 题」「0/4 开放」「第 1/4 步」等计数比例
        after = s[end_pos : end_pos + 4].lstrip()
        before = s[max(0, start_pos - 4) : start_pos]
        if num.isdigit() and den.isdigit():
            if after and after[0] in _COUNT_UNITS:
                return m.group(0)
            if any(k in before for k in ("覆盖", "已学", "已做", "共", "第", "通关", "开放", "检验", "通过")):
                return m.group(0)
        return f"\\frac{{{num}}}{{{den}}}"

    s = re.sub(
        r"(?<![A-Za-z0-9_/\\])(\\sqrt\{[^{}]+\}|[A-Za-z]{1,2}[₀₁₂0-9²³]*|[0-9]+)/(?!/)(\\sqrt\{[^{}]+\}|[A-Za-z]{1,2}[₀₁₂0-9²³]*|[0-9]+)(?![A-Za-z0-9_/])",
        _simple_frac,
        s,
    )

    for idx, orig in enumerate(protected):
        s = s.replace(f"\x00P{idx}\x00", orig)
    return s


def _read_braced(s: str, start: int) -> Tuple[str, int]:
    return _read_delimited(s, start, "{", "}")


def _render_plain_segment(seg: str) -> str:
    esc = html.escape(seg)
    esc = esc.replace("²", '<sup class="m-sup">2</sup>').replace("³", '<sup class="m-sup">3</sup>')
    esc = re.sub(r"\^\{([^}]+)\}", r'<sup class="m-sup">\1</sup>', esc)
    esc = re.sub(r"\^([0-9a-zA-Z\-]+)", r'<sup class="m-sup">\1</sup>', esc)
    esc = re.sub(r"_\{([^}]+)\}", r'<sub class="m-sub">\1</sub>', esc)
    esc = re.sub(r"([A-Za-z])_([0-9])", r'\1<sub class="m-sub">\2</sub>', esc)
    esc = esc.replace("₁", '<sub class="m-sub">1</sub>').replace("₂", '<sub class="m-sub">2</sub>')
    return esc


def _render_inner(text: str) -> str:
    out = []
    buf = []
    i = 0
    n = len(text)

    def flush():
        if buf:
            out.append(_render_plain_segment("".join(buf)))
            buf.clear()

    while i < n:
        if text.startswith("\\frac{", i):
            flush()
            num_s, j = _read_braced(text, i + 5)
            den_s, k = _read_braced(text, j)
            out.append(
                f'<span class="m-frac">'
                f'<span class="m-num">{_render_inner(num_s)}</span>'
                f'<span class="m-den">{_render_inner(den_s)}</span>'
                f"</span>"
            )
            i = k
            continue

        if text.startswith("\\sqrt{", i):
            flush()
            body_s, j = _read_braced(text, i + 5)
            out.append(
                '<span class="m-sqrt">'
                '<svg class="m-sqrt-hook" viewBox="0 0 11 24" preserveAspectRatio="none" aria-hidden="true">'
                '<path d="M 0.8 14 L 3.4 12.6 L 5.8 22.4 L 10.6 0.72 L 11.2 0.72" '
                'fill="none" stroke="currentColor" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/>'
                "</svg>"
                f'<span class="m-sqrt-body">{_render_inner(body_s)}</span>'
                "</span>"
            )
            i = j
            continue

        if text[i] == "[" and i + 4 < n and text[i + 1] == "c" and text[i + 2] in "1234" and text[i + 3] == ":":
            cid = text[i + 2]
            depth = 1
            j = i + 4
            while j < n and depth > 0:
                if text[j] == "[":
                    depth += 1
                elif text[j] == "]":
                    depth -= 1
                j += 1
            if depth == 0:
                flush()
                inner = text[i + 4 : j - 1]
                out.append(
                    f'<span class="cond-tag cond-c{cid}">{_render_inner(inner)}'
                    f'<span class="cond-num">{cid}</span></span>'
                )
                i = j
                continue

        buf.append(text[i])
        i += 1

    flush()
    return "".join(out)


def render_math_html(text: str) -> str:
    """全局入口：先自动升维历史根号与斜杠分数，再渲染为印刷级 HTML（保留换行）。"""
    if not text:
        return ""
    norm = normalize_math_syntax(text)
    lines = norm.split("\n")
    return "<br/>".join(_render_inner(ln) for ln in lines)


def strip_cond_tags(text: str) -> str:
    return re.sub(r"\[c[1-4]:([^\]]+)\]", r"\1", text or "")
