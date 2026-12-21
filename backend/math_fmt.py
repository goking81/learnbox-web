# -*- coding: utf-8 -*-
"""学径 LearnBox · 零外网依赖印刷级数学公式与条件角标 HTML 渲染器。

支持语法（支持嵌套）：
- \\frac{分子}{分母}  -> 标准上下堆叠分式（永不用 / 斜杠）
- \\sqrt{内容}       -> 完整 SVG 根号钩 + 顶部覆盖横线（padding-top 防裁切，绝不掐掉顶线）
- [c1:条件文本]..[c4:...] -> 彩色柔和底纹 + 右上角圆形数字角标 ①②③④
- x_1, x_2, C_1      -> 规范下标
- x^2, (a+b)^2, 10^8 -> 规范上标（同时兼容 ² / ³）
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


def _read_braced(s: str, start: int) -> Tuple[str, int]:
    """从 s[start] == '{' 起读取配对大括号内容，返回 (inner, next_index)。"""
    if start >= len(s) or s[start] != "{":
        return "", start
    depth = 0
    i = start
    while i < len(s):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1 : i], i + 1
        i += 1
    return s[start + 1 :], len(s)


def _render_plain_segment(seg: str) -> str:
    """渲染不含 \\frac / \\sqrt / [cN:...] 的纯文本段（处理上下标与 HTML 转义）。"""
    esc = html.escape(seg)
    # 替换 ² / ³ 为统一上标，避免某些字体上标偏小
    esc = esc.replace("²", '<sup class="m-sup">2</sup>').replace("³", '<sup class="m-sup">3</sup>')
    # 替换 ^{...} / ^数字
    esc = re.sub(r"\^\{([^}]+)\}", r'<sup class="m-sup">\1</sup>', esc)
    esc = re.sub(r"\^([0-9a-zA-Z\-]+)", r'<sup class="m-sup">\1</sup>', esc)
    # 替换 _{...} / 字母_数字（避开 Q_REC 等大段标识符）
    esc = re.sub(r"_\{([^}]+)\}", r'<sub class="m-sub">\1</sub>', esc)
    esc = re.sub(r"([A-Za-z])_([0-9])", r'\1<sub class="m-sub">\2</sub>', esc)
    # 替换 Unicode 下标 ₁₂ 统一为清晰下标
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
        # 1) \frac{a}{b}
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

        # 2) \sqrt{a}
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

        # 3) [c1:...] ~ [c4:...] 条件高亮角标（支持内部含 \frac / \sqrt）
        if text[i] == "[" and i + 4 < n and text[i + 1] == "c" and text[i + 2] in "1234" and text[i + 3] == ":":
            cid = text[i + 2]
            # 查找配对 ']'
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
    """将含 \\frac / \\sqrt / [c1:...] 的数学文本转换为印刷级 HTML（保留换行）。"""
    if not text:
        return ""
    lines = text.split("\n")
    return "<br/>".join(_render_inner(ln) for ln in lines)


def strip_cond_tags(text: str) -> str:
    """去除 [c1:...] 角标包裹，保留纯文本公式（供超纲检查或纯文本回退）。"""
    return re.sub(r"\[c[1-4]:([^\]]+)\]", r"\1", text or "")
