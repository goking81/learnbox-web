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
.chem-arrow {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  vertical-align: middle;
  margin: 0 6px;
  line-height: 1;
}
.chem-cond {
  font-size: 0.72em;
  font-weight: 700;
  color: #883662;
  margin-bottom: -1px;
  white-space: nowrap;
}
.chem-shaft {
  font-size: 0.95em;
  letter-spacing: -1px;
  white-space: nowrap;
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


_UNICODE_FRACS = {
    "½": "\\frac{1}{2}",
    "⅓": "\\frac{1}{3}",
    "⅔": "\\frac{2}{3}",
    "¼": "\\frac{1}{4}",
    "¾": "\\frac{3}{4}",
    "⅕": "\\frac{1}{5}",
    "⅖": "\\frac{2}{5}",
    "⅗": "\\frac{3}{5}",
    "⅘": "\\frac{4}{5}",
    "⅙": "\\frac{1}{6}",
    "⅚": "\\frac{5}{6}",
    "⅛": "\\frac{1}{8}",
    "⅜": "\\frac{3}{8}",
    "⅝": "\\frac{5}{8}",
    "⅞": "\\frac{7}{8}",
}

# 单个数学项：支持 24\sqrt{13}、\sqrt{a}、2BM、3PB²、2a、x₁、13 等（不误伤 SSS/SAS 这类 3 字母全大写缩写）
_TERM = r"(?:[0-9]*\\sqrt\{[^{}]+\}|[0-9]+[A-Za-z]{1,2}[₀₁₂0-9²³]*|[A-Za-z]{1,2}[₀₁₂0-9²³]*|[0-9]+)"


def _read_delimited_back(s: str, end_pos: int, open_ch: str, close_ch: str) -> Tuple[str, int]:
    """从闭括号位置 end_pos（包含 close_ch）向左匹配配对开括号，返回 (含括号文本, 起始下标)。"""
    if end_pos < 0 or end_pos >= len(s) or s[end_pos] != close_ch:
        return "", end_pos
    depth = 0
    i = end_pos
    while i >= 0:
        if s[i] == close_ch:
            depth += 1
        elif s[i] == open_ch:
            depth -= 1
            if depth == 0:
                return s[i : end_pos + 1], i
        i -= 1
    return "", end_pos


def _upgrade_bracket_fracs(s: str) -> str:
    """处理含嵌套括号/方括号与幂次的复杂数学分式，如 [(a²+b²)²−(a²−b²)²]/(4a²)、(a+b)²/2、1/[n(n+1)]、1/(n(n+1))。"""
    changed = True
    guard = 0
    while changed and guard < 12:
        changed = False
        guard += 1
        i = 0
        while i < len(s):
            if s[i] == "/" and (i == 0 or s[i - 1] != "/") and (i + 1 >= len(s) or s[i + 1] != "/"):
                # 1. 解析左侧分子（跳过前导空格仅当右侧或左侧紧邻括号）
                l_end = i - 1
                while l_end >= 0 and s[l_end] == " ":
                    l_end -= 1
                num_start = -1
                num_expr = ""
                has_left_group = False
                if l_end >= 0:
                    exp_suffix = ""
                    scan_end = l_end
                    while scan_end >= 0 and s[scan_end] in "²³":
                        exp_suffix = s[scan_end] + exp_suffix
                        scan_end -= 1
                    if scan_end >= 0 and s[scan_end] in ")]":
                        och = "(" if s[scan_end] == ")" else "["
                        grp, st = _read_delimited_back(s, scan_end, och, s[scan_end])
                        # 跳过条件标签 [c1:...] 误匹配
                        if grp and not (och == "[" and len(grp) >= 4 and grp[1] == "c" and grp[2] in "1234" and grp[3] == ":"):
                            if "\n" not in grp:
                                num_start = st
                                num_expr = (grp + exp_suffix) if exp_suffix else grp[1:-1].strip()
                                has_left_group = True
                    if not has_left_group:
                        # 尝试匹配左侧单个数学项（允许紧邻空格仅当右侧将匹配括号分组）
                        m_left = re.search(_TERM + r"$", s[: l_end + 1])
                        if m_left:
                            st = m_left.start()
                            # 左侧若紧接字母/数字/下划线/斜杠（如 SSS/SAS 或 4/9/16）则跳过
                            if st == 0 or not re.match(r"[A-Za-z0-9_/\\]", s[st - 1]):
                                num_start = st
                                num_expr = m_left.group(0)

                # 2. 解析右侧分母
                r_start = i + 1
                while r_start < len(s) and s[r_start] == " ":
                    r_start += 1
                den_end = -1
                den_expr = ""
                has_right_group = False
                if r_start < len(s) and s[r_start] in "([":
                    cch = ")" if s[r_start] == "(" else "]"
                    if not (s[r_start] == "[" and r_start + 3 < len(s) and s[r_start + 1] == "c" and s[r_start + 2] in "1234" and s[r_start + 3] == ":"):
                        inner, nxt = _read_delimited(s, r_start, s[r_start], cch)
                        if nxt > r_start + 1 and "\n" not in inner:
                            exp_suf = ""
                            while nxt < len(s) and s[nxt] in "²³":
                                exp_suf += s[nxt]
                                nxt += 1
                            den_end = nxt
                            den_expr = (s[r_start] + inner + cch + exp_suf) if exp_suf else inner.strip()
                            has_right_group = True
                if not has_right_group:
                    m_right = re.match(_TERM, s[r_start:])
                    if m_right:
                        nxt = r_start + m_right.end()
                        if nxt >= len(s) or not re.match(r"[A-Za-z0-9_/]", s[nxt]):
                            den_end = nxt
                            den_expr = m_right.group(0)

                # 仅在至少一侧为括号/方括号分组时在此 pass 替换（普通 token/token 交由下一步保护规则）
                if num_start >= 0 and den_end > i and (has_left_group or has_right_group):
                    # 允许一侧为简短中文数学量（如 (180° - 顶角)/2 或 2S/(周长)），但禁止把整句中文标点吃进来
                    has_cn_num = bool(re.search(r"[\u4e00-\u9fff]", num_expr))
                    has_cn_den = bool(re.search(r"[\u4e00-\u9fff]", den_expr))
                    bad_cn = (
                        (has_cn_num and has_cn_den)
                        or (has_cn_num and (not has_left_group or len(num_expr) > 14 or bool(re.search(r"[，。；：！？、]", num_expr))))
                        or (has_cn_den and (not has_right_group or len(den_expr) > 14 or bool(re.search(r"[，。；：！？、]", den_expr))))
                    )
                    if not bad_cn:
                        rep = f"\\frac{{{num_expr}}}{{{den_expr}}}"
                        s = s[:num_start] + rep + s[den_end:]
                        changed = True
                        break
            i += 1
    return s


def normalize_math_syntax(text: str) -> str:
    """全局自动规范化：把所有历史纯文本里的 √、½ 与数学 / 升级为 \\sqrt{} 与 \\frac{}{}。"""
    if not text:
        return ""
    s = text

    # 保护 URL、本地路径、日期、以及 4/9/16/25 这类连续斜杠列举，避免误伤
    protected = []

    def _protect(m: re.Match) -> str:
        idx = len(protected)
        protected.append(m.group(0))
        return f"\x00P{idx}\x00"

    s = re.sub(r"https?://\S+|/api/\S+|\b\d{4}/\d{1,2}/\d{1,2}\b|\b\d+(?:/\d+){2,}\b", _protect, s)

    # 0. Unicode 分数字符 ½ ⅓ ¼ -> \frac{1}{2} 等
    for uch, rep in _UNICODE_FRACS.items():
        if uch in s:
            s = s.replace(uch, rep)

    # 1. 先升级所有裸 √(...) 与 √3 / √20 / √a 为 \sqrt{...}
    s = _upgrade_radicals(s)

    # 2. (分子/分母) 整体括号分数，如 S = (1/2)ab = (1/2)ch -> \frac{1}{2}ab
    s = re.sub(
        r"\(\s*(" + _TERM + r")\s*/\s*(" + _TERM + r")\s*\)",
        lambda m: f"\\frac{{{m.group(1).strip()}}}{{{m.group(2).strip()}}}",
        s,
    )

    # 3. 含括号/方括号/幂次的复杂分式（支持嵌套括号与方括号，如 1/[n(n+1)]、(a+b)²/2、[(a²+b²)²−(a²−b²)²]/(4a²)）
    s = _upgrade_bracket_fracs(s)

    # 4. 带空格的根式除法，如 \sqrt{a} / \sqrt{b}
    s = re.sub(
        r"([0-9]*\\sqrt\{[^{}]+\})\s+/\s+([0-9]*\\sqrt\{[^{}]+\})",
        lambda m: f"\\frac{{{m.group(1)}}}{{{m.group(2)}}}",
        s,
    )

    # 5. 常规数学分式 token/token（如 24\sqrt{13}/13, 3\sqrt{2}/2, 2BM/\sqrt{3}, 3PB²/4, b/2a, 24/5），跳过单位与计数比例
    def _simple_frac(m: re.Match) -> str:
        num, den = m.group(1), m.group(2)
        end_pos = m.end()
        start_pos = m.start()
        if (num.lower(), den.lower()) in {
            ("m", "s"), ("km", "h"), ("km", "s"), ("cm", "s"), ("m", "min"),
            ("g", "ml"), ("g", "cm"), ("mg", "l"), ("ml", "min"), ("ml", "s"), ("g", "l"),
        }:
            return m.group(0)
        chem_re = r"^(?:[A-Z][A-Za-z₀₁₂₃₄₅₆₇₈₉]*[₀₁₂₃₄₅₆₇₈₉][A-Za-z₀₁₂₃₄₅₆₇₈₉]*|CO|CuO|MgO|CaO|HCl|NaCl|PM|Ca|Cl|Cu|Fe|Mg|Na|Zn|Al|Si|Mn|Ag|Ba|Hg|He)$"
        if re.match(chem_re, num) or re.match(chem_re, den):
            return m.group(0)
        after = s[end_pos : end_pos + 4].lstrip()
        before = s[max(0, start_pos - 4) : start_pos]
        if num.isdigit() and den.isdigit():
            if after and after[0] in _COUNT_UNITS:
                return m.group(0)
            if any(k in before for k in ("覆盖", "已学", "已做", "共", "第", "通关", "开放", "检验", "通过")):
                return m.group(0)
        return f"\\frac{{{num}}}{{{den}}}"

    s = re.sub(
        r"(?<![A-Za-z0-9_/\\])(" + _TERM + r")/(?!/)" + r"(" + _TERM + r")(?![A-Za-z0-9_/])",
        _simple_frac,
        s,
    )

    for idx, orig in enumerate(protected):
        s = s.replace(f"\x00P{idx}\x00", orig)
    return s


def _read_braced(s: str, start: int) -> Tuple[str, int]:
    return _read_delimited(s, start, "{", "}")


_UNI_SUB_MAP = str.maketrans("", "")


def _render_plain_segment(seg: str) -> str:
    esc = html.escape(seg)
    # 化学反应条件箭头：—点燃→、—MnO₂→、—加热→、—MnO₂/加热→、—通电→、—高温→
    esc = re.sub(
        r"—([^—→\n]{1,14})→",
        r'<span class="chem-arrow"><span class="chem-cond">\1</span><span class="chem-shaft">───→</span></span>',
        esc,
    )
    esc = esc.replace("²", '<sup class="m-sup">2</sup>').replace("³", '<sup class="m-sup">3</sup>')
    esc = re.sub(r"\^\{([^}]+)\}", r'<sup class="m-sup">\1</sup>', esc)
    esc = re.sub(r"\^(-?[0-9]+|[a-zA-Z])", r'<sup class="m-sup">\1</sup>', esc)
    esc = re.sub(r"_\{([^}]+)\}", r'<sub class="m-sub">\1</sub>', esc)
    esc = re.sub(r"([A-Za-z])_([0-9])", r'\1<sub class="m-sub">\2</sub>', esc)
    for uch, dch in zip("₀₁₂₃₄₅₆₇₈₉", "0123456789"):
        if uch in esc:
            esc = esc.replace(uch, f'<sub class="m-sub">{dch}</sub>')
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
