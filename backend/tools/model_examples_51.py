# -*- coding: utf-8 -*-
"""上海新教材沪教版八年级上（第 19~22 章）16 大高频压轴模型 × 3 题 = 48 道完整题干、精确 SVG 配图与对板解答。

合规、课纲对齐与数学质量红线：
1. 100% 对齐上海新教材沪教版八上四章（19 实数 / 20 二次根式 / 21 一元二次方程 / 22 直角三角形）：
   彻底移除旧教材/八下的正比例与反比例函数、平面直角坐标系、二元方程组，0 超纲词。
2. 100% 题型对板：每组模型的 3 道例题（1 精讲 + 2 跟练）均紧扣本模型标题与破题逻辑，修复所有历史串台题。
3. 100% 交互内嵌绑定：带 `"lab"` 标记的例题直接在题干下方渲染对应的可拖动 SVG 交互实验室，告别上下割裂。
4. 100% 印刷级公式兼容：所有 SVG 内根号均手绘完整顶线；所有文本根号与分式由 renderMathHtml 渲染。
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

# 仅保留上海新教材八上四章纯正考点与模型（剔除旧教材跨册 X1~X6 与旧教材函数模型 M07）
EXCLUDED_KPS = {"X1", "X2", "X3", "X4", "X5", "X6"}
EXCLUDED_MODELS = {"M07"}


def _svg(body: str, w: int = 340, h: int = 205) -> str:
    return (
        f'<svg viewBox="0 0 {w} {h}" class="w-full max-w-[380px] h-auto mx-auto block '
        f'bg-[#fafaf7] border border-[#e6ece8] rounded-xl" '
        f'xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    )


def _ra(vx: float, vy: float, ax: float, ay: float, bx: float, by: float, sz: float = 9.0, color: str = "#1f6f54") -> str:
    da = math.hypot(ax - vx, ay - vy) or 1.0
    db = math.hypot(bx - vx, by - vy) or 1.0
    ux, uy = (ax - vx) / da * sz, (ay - vy) / da * sz
    wx, wy = (bx - vx) / db * sz, (by - vy) / db * sz
    p1x, p1y = vx + ux, vy + uy
    p2x, p2y = vx + ux + wx, vy + uy + wy
    p3x, p3y = vx + wx, vy + wy
    return (
        f'<polyline points="{p1x:.1f},{p1y:.1f} {p2x:.1f},{p2y:.1f} {p3x:.1f},{p3y:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="1.4"/>'
    )


def _dot(x: float, y: float, label: str = "", dx: float = 0, dy: float = -8, color: str = "#17261f", r: float = 2.8) -> str:
    s = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'
    if label:
        s += (
            f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" font-size="12" font-weight="700" '
            f'fill="{color}" text-anchor="middle">{label}</text>'
        )
    return s


def _seg(x1: float, y1: float, x2: float, y2: float, color: str = "#17261f", w: float = 1.8, dash: str = "") -> str:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}/>'


def _txt(x: float, y: float, text: str, color: str = "#475569", size: int = 11, bold: bool = False) -> str:
    fw = ' font-weight="700"' if bold else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{fw} fill="{color}" text-anchor="middle">{text}</text>'


def _rad(x: float, y: float, body: str, prefix: str = "", suffix: str = "", color: str = "#17261f", size: float = 11.0) -> str:
    """在 SVG 中绘制带完整顶线的印刷级根号标签（0 裸根号）。"""
    bw = max(9.0, len(body) * (size * 0.62) + 3.0)
    h = size * 0.96
    top_y = y - h
    out = []
    if prefix:
        out.append(
            f'<text x="{x - 2:.1f}" y="{y:.1f}" font-size="{size}" font-weight="700" '
            f'fill="{color}" text-anchor="end">{prefix}</text>'
        )
    out.append(
        f'<path d="M {x:.1f} {y - h*0.42:.1f} L {x + 2.2:.1f} {y - h*0.48:.1f} '
        f'L {x + 4.4:.1f} {y + 0.6:.1f} L {x + 8.0:.1f} {top_y:.1f} L {x + 8.0 + bw:.1f} {top_y:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    out.append(
        f'<text x="{x + 8.0 + bw/2:.1f}" y="{y:.1f}" font-size="{size}" font-weight="700" '
        f'fill="{color}" text-anchor="middle">{body}</text>'
    )
    if suffix:
        out.append(
            f'<text x="{x + 9.5 + bw:.1f}" y="{y:.1f}" font-size="{size}" font-weight="700" '
            f'fill="{color}" text-anchor="start">{suffix}</text>'
        )
    return "".join(out)


# ==============================================================================
# 精确坐标 SVG 生成器（全部 100% 属于上海新教材八上几何）
# ==============================================================================

def _svg_m15_0() -> str:
    A, C, B, D = (75, 172), (211, 172), (211, 36), (143, 172)
    E, F = (117.5, 129.5), (160.0, 104.0)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {C[0]},{C[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.9"/>',
        f'<polygon points="{D[0]},{D[1]} {E[0]},{E[1]} {F[0]},{F[1]}" fill="#fef3c7" fill-opacity="0.55" stroke="#d97706" stroke-width="1.6"/>',
        _seg(F[0], F[1], C[0], C[1], "#dc2626", 1.5, "4,3"),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _ra(E[0], E[1], D[0], D[1], F[0], F[1], 8.0, "#d97706"),
        _dot(*A, "A", -10, 4), _dot(*C, "C", 10, 4), _dot(*B, "B", 10, 4),
        _dot(*D, "D", 0, 15, "#1f6f54"), _dot(*E, "E", -12, -2, "#2563eb"), _dot(*F, "F", 8, -8, "#dc2626"),
        _txt(143, 194, "AC = BC = 4，AD = DC = 2，∠A = 45°", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m15_1() -> str:
    B, C, A, D = (60, 165), (260, 165), (260, 45), (160, 105)
    E, F = (124, 165), (196, 165)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*D, *E, "#2563eb", 1.7), _seg(*D, *F, "#dc2626", 1.8), _seg(*D, *C, "#94a3b8", 1.2, "4,3"),
        _ra(C[0], C[1], B[0], B[1], A[0], A[1]),
        _ra(D[0], D[1], B[0], B[1], F[0], F[1], 8.0, "#dc2626"),
        _dot(*B, "B", -10, 4), _dot(*C, "C", 11, 4), _dot(*A, "A", 11, 4),
        _dot(*D, "D", -8, -9, "#1f6f54"), _dot(*E, "E", 0, 15, "#2563eb"), _dot(*F, "F", 0, 15, "#dc2626"),
        _txt(93, 157, "α", "#1f6f54", 11, True), _txt(160, 137, "2α", "#dc2626", 10.5, True),
        _txt(160, 194, "D 为斜边 AB 中点，DE 绕 D 旋 2α 得 DF", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m15_2() -> str:
    A, D, C, B = (62, 32), (238, 32), (238, 164), (62, 164)
    E, F, G = (150, 32), (183.8, 113.2), (238, 90.7)
    parts = [
        '<rect x="62" y="32" width="176" height="132" fill="#f8fafc" stroke="#17261f" stroke-width="1.8"/>',
        f'<polygon points="{B[0]},{B[1]} {E[0]},{E[1]} {F[0]},{F[1]}" fill="#fde68a" fill-opacity="0.55" stroke="#d97706" stroke-width="1.8"/>',
        _seg(*B, *G, "#dc2626", 1.7), _seg(*E, *G, "#2563eb", 1.4, "4,3"), _seg(*A, *F, "#1f6f54", 1.3, "3,3"),
        _ra(F[0], F[1], B[0], B[1], E[0], E[1], 8.0, "#d97706"),
        _dot(*A, "A", -11, 2), _dot(*D, "D", 11, 2), _dot(*C, "C", 11, 6), _dot(*B, "B", -11, 6),
        _dot(*E, "E", 0, -9, "#2563eb"), _dot(*F, "F", -3, 15, "#d97706"), _dot(*G, "G", 11, 3, "#dc2626"),
        _txt(46, 100, "6", "#17261f", 11, True), _txt(106, 23, "4", "#2563eb", 10.5, True), _txt(194, 23, "4", "#2563eb", 10.5, True),
        _txt(150, 191, "沿 BE 折叠 △ABE 得 △FBE，延长 BF 交 CD 于 G", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m09_0() -> str:
    # 双图分类讨论：左锐角等腰（顶角60°，高BD在形内）+ 右钝角等腰（顶角120°，高BD在CA延长线上）
    # Left: A=(85,38), B=(36,123), C=(134,123) (equilateral side 98), D=mid(A,C)=(109.5,80.5)
    A1, B1, C1, D1 = (85, 38), (36, 123), (134, 123), (109.5, 80.5)
    # Right: A=(258,108), C=(324,108) (AC=66), ∠BAC=120° => B at 120° from +x: (258-33, 108-57.2)=(225,50.8)
    # Line CA ext along -x: D=(225,108)! Exact! ∠ABD=30°!
    A2, B2, C2, D2 = (258, 118), (225, 60.8), (324, 118), (225, 118)
    parts = [
        f'<polygon points="{A1[0]},{A1[1]} {B1[0]},{B1[1]} {C1[0]},{C1[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.7"/>',
        _seg(*B1, *D1, "#dc2626", 1.7),
        _ra(D1[0], D1[1], A1[0], A1[1], B1[0], B1[1], 7.0, "#dc2626"),
        _dot(*A1, "A", 0, -9), _dot(*B1, "B", -9, 10), _dot(*C1, "C", 9, 10), _dot(*D1, "D", 10, -2, "#dc2626"),
        _txt(62, 104, "30°", "#dc2626", 10, True),
        _txt(85, 152, "情况①：顶角锐角（60°）", "#1f6f54", 10.5, True),
        f'<polygon points="{A2[0]},{A2[1]} {B2[0]:.1f},{B2[1]:.1f} {C2[0]},{C2[1]}" fill="#fef3c7" fill-opacity="0.55" stroke="#17261f" stroke-width="1.7"/>',
        _seg(*A2, *D2, "#64748b", 1.4, "4,3"),
        _seg(*B2, *D2, "#dc2626", 1.7),
        _ra(D2[0], D2[1], A2[0], A2[1], B2[0], B2[1], 7.0, "#dc2626"),
        _dot(*A2, "A", 2, 14), _dot(*B2, "B", -8, -7), _dot(*C2, "C", 9, 4), _dot(*D2, "D", -9, 13, "#dc2626"),
        _txt(238, 86, "30°", "#dc2626", 10, True),
        _txt(264, 152, "情况②：顶角钝角（120°）", "#b45309", 10.5, True),
        _txt(174, 180, "题干未指明锐角/钝角，必须画双图分类讨论！", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 194)


def _svg_m09_1() -> str:
    # Rt△ABC, ∠C=90°, AC=6, BC=8, AB=10; ray CB extends right; P1 on BC (PA=PB, CP=7/4), P2 beyond B (BP=10, CP=18)
    # Scale 13px/unit: C=(46,148), A=(46,70) (AC=78), B=(150,148) (BC=104), P1=(68.8,148), P2=(280,148)
    C, A, B = (46, 148), (46, 70), (150, 148)
    P1, P2 = (68.8, 148), (280, 148)
    parts = [
        _seg(C[0], C[1], 314, C[1], "#64748b", 1.4, "4,3"),
        f'<polygon points="{C[0]},{C[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*A, *P1, "#2563eb", 1.5, "4,3"),
        _seg(*A, *P2, "#dc2626", 1.5, "4,3"),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0),
        _dot(*C, "C", -10, 5), _dot(*A, "A", -10, -2), _dot(*B, "B", 0, 15),
        _dot(*P1, "P₁", 2, 15, "#2563eb"), _dot(*P2, "P₂", 0, 15, "#dc2626"),
        _txt(30, 112, "6", "#17261f", 11, True), _txt(106, 102, "10", "#1f6f54", 11, True),
        _txt(174, 184, "射线 CB 上动点 P：分 PA=PB 与 BP=BA 两类讨论", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 196)


def _svg_m09_2() -> str:
    # 等边手拉手：A=(48,162), C=(152,162) (AC=104), B=(292,162) (BC=140)
    # D=(100, 162 - 52*√3)=(100, 71.9), E=(222, 162 - 70*√3)=(222, 40.8)
    A, C, B = (48, 162), (152, 162), (292, 162)
    D, E = (100, 71.9), (222, 40.8)
    # Intersection O of AE and BD:
    # A->E=(174,-121.2), B->D=(-192,-90.1)
    # Solve 48+174t = 292-192s, 162-121.2t = 162-90.1s => s = 121.2/90.1 t = 1.3452 t
    # 174t + 192*1.3452 t = 244 => 432.27 t = 244 => t = 0.5645 => O=(146.2, 93.6)
    O = (146.2, 93.6)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {C[0]},{C[1]} {D[0]},{D[1]:.1f}" fill="#dcfce7" fill-opacity="0.55" stroke="#1f6f54" stroke-width="1.8"/>',
        f'<polygon points="{C[0]},{C[1]} {B[0]},{B[1]} {E[0]},{E[1]:.1f}" fill="#dbeafe" fill-opacity="0.55" stroke="#2563eb" stroke-width="1.8"/>',
        _seg(*A, *E, "#dc2626", 1.7),
        _seg(*B, *D, "#d97706", 1.7),
        _dot(*A, "A", -10, 5), _dot(*C, "C", 0, 15), _dot(*B, "B", 10, 5),
        _dot(*D, "D", -8, -8, "#1f6f54"), _dot(*E, "E", 8, -8, "#2563eb"), _dot(*O, "O", 11, 5, "#dc2626"),
        _txt(170, 192, "共顶点等边“手拉手”：证 △ACE ≌ △DCB (SAS)", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m08_0() -> str:
    B, A, C = (85, 165), (245, 165), (85, 45)
    P = (180, 165)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {A[0]},{A[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _ra(B[0], B[1], A[0], A[1], C[0], C[1]),
        _dot(*B, "B", -11, 5), _dot(*A, "A", 11, 5), _dot(*C, "C", -11, 2), _dot(*P, "P", 0, -10, "#dc2626", 3.6),
        _txt(165, 184, "AB = 8（← 动点 P 速度 2/秒）", "#475569", 10.5),
        _txt(65, 108, "BC=6", "#1f6f54", 11, True), _txt(182, 95, "AC = 10", "#2563eb", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m08_1() -> str:
    A = (48, 108)
    th = math.radians(24)
    c, s = math.cos(th), math.sin(th)
    AE, BE = 160.0, 42.0
    E = (A[0] + AE * c, A[1] - AE * s)
    F = (A[0] + AE * c, A[1] + AE * s)
    B = (A[0] + (AE + BE) * c, A[1] - (AE + BE) * s)
    D = (A[0] + (AE - BE) * c, A[1] + (AE - BE) * s)
    C = (A[0] + AE / c, A[1])
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f} {D[0]:.1f},{D[1]:.1f}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*D, *F, "#17261f", 1.4, "4,3"), _seg(*C, *E, "#dc2626", 1.6), _seg(*C, *F, "#dc2626", 1.6),
        _seg(*A, *C, "#1f6f54", 1.5, "4,3"),
        _ra(E[0], E[1], A[0], A[1], C[0], C[1], 7.5, "#dc2626"),
        _ra(F[0], F[1], A[0], A[1], C[0], C[1], 7.5, "#dc2626"),
        _dot(*A, "A", -11, 4), _dot(*B, "B", 6, -7), _dot(*C, "C", 12, 4, "#1f6f54"),
        _dot(*D, "D", -8, 14), _dot(*E, "E", -5, -9, "#dc2626"), _dot(*F, "F", 5, 14, "#dc2626"),
        _txt(266, 62, "BC=CD", "#2563eb", 10.5, True), _txt(266, 152, "BE=DF", "#dc2626", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m08_2() -> str:
    A, B, C = (165, 58), (112, 142), (228, 142)
    parts = [
        _seg(75, 142, 275, 142, "#94a3b8", 1.2, "4,3"),
        _seg(192, 16, 86, 183, "#94a3b8", 1.2, "4,3"),
        _seg(136, 19, 258, 182, "#94a3b8", 1.2, "4,3"),
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.7" stroke="#17261f" stroke-width="2"/>',
        _dot(*A, "A", 0, -10), _dot(*B, "B", -12, 13), _dot(*C, "C", 12, 13),
        _txt(170, 195, "在 △ABC 外部寻找所有到三边所在直线等距的点", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m10_0() -> str:
    # 无图双解高：AB=15, AC=13, 高 AD=12 -> BD=9, CD=5 -> BC=14(形内) 或 BC=4(形外)
    # Scale 10px: D=(188,162), A=(188,42) (AD=120), B=(98,162) (BD=90), C1=(238,162) (CD=50), C2=(138,162) (CD=50)
    D, A, B, C1, C2 = (188, 162), (188, 42), (98, 162), (238, 162), (138, 162)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C1[0]},{C1[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*A, *D, "#2563eb", 1.6, "4,3"),
        _seg(*A, *C2, "#dc2626", 1.8, "5,3"),
        _ra(D[0], D[1], A[0], A[1], C1[0], C1[1], 8.0, "#2563eb"),
        _dot(*A, "A", 0, -9), _dot(*B, "B", -10, 5), _dot(*D, "D", 0, 15, "#2563eb"),
        _dot(*C1, "C₁(锐角)", 18, 15, "#1f6f54"), _dot(*C2, "C₂(钝角)", -12, 15, "#dc2626"),
        _txt(130, 96, "15", "#17261f", 11, True), _txt(224, 98, "13", "#1f6f54", 11, True),
        _txt(203, 106, "高12", "#2563eb", 10.5, True),
        _txt(170, 195, "BC = 9+5 = 14（高在形内）或 9−5 = 4（高在形外）", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 206)


def _svg_m10_1() -> str:
    # △ABC: AB=13, BC=14, AC=15, AD⊥BC => BD=5, DC=9, AD=12
    # Scale 12px: B=(76,164), D=(136,164), C=(244,164), A=(136,20)? Wait 12*12=144 -> scale 10px:
    # B=(90,162), D=(140,162), C=(230,162), A=(140,42)
    B, D, C, A = (90, 162), (140, 162), (230, 162), (140, 42)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*A, *D, "#dc2626", 1.8, "5,3"),
        _ra(D[0], D[1], A[0], A[1], C[0], C[1], 8.0, "#dc2626"),
        _dot(*A, "A", 0, -9), _dot(*B, "B", -10, 5), _dot(*C, "C", 10, 5), _dot(*D, "D", 0, 15, "#dc2626"),
        _txt(102, 98, "13", "#17261f", 11, True), _txt(198, 96, "15", "#17261f", 11, True),
        _txt(115, 178, "x", "#2563eb", 10.5, True), _txt(185, 178, "14 − x", "#2563eb", 10.5, True),
        _txt(155, 108, "AD=?", "#dc2626", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m10_2() -> str:
    # 左：4×3×2 长方体立体示意（A 到对角 C1）；右：最佳展开图（底4 × 侧面(3+2=5) -> √41）
    # Left 3D box
    A, B, F, E = (34, 146), (114, 146), (114, 102), (34, 102)
    D, C, C1, D1 = (68, 122), (148, 122), (148, 78), (68, 78)
    # Right unfolded rect: width 4*22=88, height (3+2)*22=110 -> (210,46) to (298,156), fold at y=46+44=90
    parts = [
        _seg(*A, *D, "#94a3b8", 1.2, "3,3"), _seg(*D, *C, "#94a3b8", 1.2, "3,3"), _seg(*D, *D1, "#94a3b8", 1.2, "3,3"),
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {F[0]},{F[1]} {E[0]},{E[1]}" fill="#eef6f2" fill-opacity="0.6" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {C1[0]},{C1[1]} {F[0]},{F[1]}" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{E[0]},{E[1]} {F[0]},{F[1]} {C1[0]},{C1[1]} {D1[0]},{D1[1]}" fill="#fef3c7" fill-opacity="0.45" stroke="#17261f" stroke-width="1.6"/>',
        _dot(*A, "A", -9, 6, "#dc2626"), _dot(*C1, "C₁", 11, -4, "#dc2626"),
        _txt(74, 160, "长 4", "#17261f", 10), _txt(144, 142, "宽 3", "#17261f", 10), _txt(159, 102, "高 2", "#17261f", 10),
        _txt(88, 182, "长方体立体图", "#475569", 10.5),
        # Right unfolded
        '<rect x="210" y="46" width="88" height="110" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.7"/>',
        _seg(210, 90, 298, 90, "#64748b", 1.3, "4,3"),
        _seg(210, 156, 298, 46, "#dc2626", 2.0),
        _ra(298, 156, 210, 156, 298, 46, 8.0),
        _dot(210, 156, "A", -10, 5, "#dc2626"), _dot(298, 46, "C₁", 11, -3, "#dc2626"),
        _txt(254, 171, "4", "#17261f", 10.5, True), _txt(314, 70, "2", "#2563eb", 10.5, True), _txt(314, 126, "3", "#2563eb", 10.5, True),
        _txt(254, 186, "最优展开图（3+2=5）", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts), 348, 198)


def _svg_m12_0() -> str:
    D, C, A, B, G = (135, 168), (245, 168), (135, 58), (70, 168), (135, 103)
    E, F = ((A[0]+B[0])/2, (A[1]+B[1])/2), ((C[0]+G[0])/2, (C[1]+G[1])/2)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*A, *D, "#17261f", 1.5), _seg(*C, *G, "#2563eb", 1.6), _seg(*D, *E, "#dc2626", 1.7), _seg(*D, *F, "#dc2626", 1.7),
        _ra(D[0], D[1], A[0], A[1], C[0], C[1]),
        _dot(*A, "A", 0, -10), _dot(*B, "B", -11, 4), _dot(*C, "C", 11, 4),
        _dot(*D, "D", 0, 15, "#1f6f54"), _dot(*G, "G", 11, -3, "#2563eb"), _dot(*E, "E", -11, -3, "#dc2626"), _dot(*F, "F", 9, -6, "#dc2626"),
        _txt(214, 160, "45°", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m12_1() -> str:
    sc = 9.2
    A = (48, 86)
    C = (48 + 13 * sc, 86)
    B = (48 + 12 * (12 / 13) * sc, 86 - 12 * (5 / 13) * sc)
    D = (B[0], 86 + 12 * (5 / 13) * sc)
    E = (C[0] + 4 * (5 / 13) * sc, C[1] + 4 * (12 / 13) * sc)
    F = (D[0] - 9 * (5 / 13) * sc, D[1] + 9 * (12 / 13) * sc)
    parts = [
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f} {D[0]:.1f},{D[1]:.1f}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*C, *E, "#17261f", 1.5, "4,3"), _seg(*D, *F, "#17261f", 1.5, "4,3"),
        _seg(*A, *C, "#1f6f54", 1.5), _seg(*A, *E, "#2563eb", 1.5, "4,3"), _seg(*A, *F, "#2563eb", 1.5, "4,3"),
        _ra(B[0], B[1], A[0], A[1], C[0], C[1], 7.5), _ra(D[0], D[1], A[0], A[1], C[0], C[1], 7.5),
        _dot(*A, "A", -11, 4), _dot(*B, "B", 2, -9), _dot(*C, "C", 11, -3),
        _dot(*D, "D", 11, 2), _dot(*E, "E", 11, 5, "#2563eb"), _dot(*F, "F", -11, 8, "#2563eb"),
        _txt(268, 72, "CE = 4", "#475569", 10.5), _txt(268, 92, "CF = 14", "#475569", 10.5), _txt(268, 112, "AC = 13", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts), 340, 218)


def _svg_m12_2() -> str:
    D, C, E = (78, 166), (150, 166), (252, 166)
    A, B = (78, 64), (252, 94)
    parts = [
        _seg(38, 166, 295, 166, "#64748b", 1.5),
        f'<polygon points="{A[0]},{A[1]} {D[0]},{D[1]} {C[0]},{C[1]}" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{B[0]},{B[1]} {E[0]},{E[1]} {C[0]},{C[1]}" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#dcfce7" fill-opacity="0.65" stroke="#1f6f54" stroke-width="1.9"/>',
        _ra(D[0], D[1], A[0], A[1], C[0], C[1]), _ra(E[0], E[1], B[0], B[1], C[0], C[1]), _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.5, "#dc2626"),
        _dot(*A, "A", -10, -4), _dot(*B, "B", 11, -3), _dot(*D, "D", 0, 15), _dot(*C, "C", 0, 15, "#dc2626"), _dot(*E, "E", 0, 15),
        _txt(302, 170, "l", "#475569", 12, True), _txt(65, 118, "b", "#2563eb", 11, True), _txt(264, 134, "a", "#2563eb", 11, True),
        _txt(114, 180, "a", "#17261f", 10.5, True), _txt(201, 180, "b", "#17261f", 10.5, True),
        _txt(124, 112, "c", "#1f6f54", 11, True), _txt(206, 126, "c", "#1f6f54", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m13_0() -> str:
    ox, oy, g = 65, 22, 32
    lines = []
    for i in range(7):
        lines.append(_seg(ox + i * g, oy, ox + i * g, oy + 5 * g, "#cbd5e1", 0.9))
    for j in range(6):
        lines.append(_seg(ox, oy + j * g, ox + 6 * g, oy + j * g, "#cbd5e1", 0.9))
    A, B, C, E = (ox + g, oy + 4 * g), (ox + 5 * g, oy + 2 * g), (ox + 2 * g, oy + g), (ox + 3 * g, oy + 3 * g)
    lines += [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="2"/>',
        _dot(*A, "A", -11, 5), _dot(*B, "B", 11, 3), _dot(*C, "C", 0, -9), _dot(*E, "E", 4, 13, "#dc2626"),
        _txt(170, 198, "小正方形边长均为 1（仅用无刻度直尺作图）", "#475569", 10.5),
    ]
    return _svg("".join(lines), 340, 208)


def _svg_m13_1() -> str:
    ox, oy, g = 85, 24, 34
    lines = []
    for i in range(6):
        lines.append(_seg(ox + i * g, oy, ox + i * g, oy + 4 * g, "#cbd5e1", 0.9))
    for j in range(5):
        lines.append(_seg(ox, oy + j * g, ox + 5 * g, oy + j * g, "#cbd5e1", 0.9))
    B, A, C = (ox + g, oy + 3 * g), (ox + 4 * g, oy + 3 * g), (ox + g, oy)
    lines += [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.6" stroke="#17261f" stroke-width="2"/>',
        _dot(*B, "B", -11, 5), _dot(*A, "A", 11, 5), _dot(*C, "C", -11, 3),
        _txt(170, 184, "BA = BC = 3，用两种思路在网格中作 ∠ABC 的平分线", "#475569", 10.5),
    ]
    return _svg("".join(lines), 340, 196)


def _svg_m13_2() -> str:
    P1, P2, P3, P4 = (26, 30), (136, 30), (136, 140), (26, 140)
    R1 = (26 + 88 * 0.8, 30 + 88 * 0.6)
    R2 = (136 - 88 * 0.6, 30 + 88 * 0.8)
    R3 = (136 - 88 * 0.8, 140 - 88 * 0.6)
    R4 = (26 + 88 * 0.6, 140 - 88 * 0.8)
    B, C, A, H = (192, 142), (324, 142), (258, 54), (239.5, 78.6)
    parts = [
        '<rect x="26" y="30" width="110" height="110" fill="#dbeafe" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        f'<polygon points="{R1[0]:.1f},{R1[1]:.1f} {R2[0]:.1f},{R2[1]:.1f} {R3[0]:.1f},{R3[1]:.1f} {R4[0]:.1f},{R4[1]:.1f}" fill="#fef3c7" stroke="#d97706" stroke-width="1.4"/>',
        _seg(*P1, *R1, "#17261f", 1.4), _seg(*P2, *R2, "#17261f", 1.4), _seg(*P3, *R3, "#17261f", 1.4), _seg(*P4, *R4, "#17261f", 1.4),
        _txt(81, 22, "c", "#17261f", 11, True), _txt(55, 62, "b", "#2563eb", 10.5, True), _txt(116, 62, "a", "#dc2626", 10.5, True),
        _txt(81, 162, "图 1 · 赵爽弦图", "#475569", 10.5),
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*C, *H, "#dc2626", 1.8), _ra(H[0], H[1], B[0], B[1], C[0], C[1], 7.5, "#dc2626"),
        _dot(*A, "A", 0, -9), _dot(*B, "B", -10, 4), _dot(*C, "C", 10, 4), _dot(*H, "H", -10, -2, "#dc2626"),
        _txt(214, 114, "500", "#17261f", 10), _txt(302, 94, "500", "#17261f", 10), _txt(258, 156, "600", "#17261f", 10),
        _txt(258, 174, "图 2 · 绿地最短路 CH", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 188)


def _svg_m14_0() -> str:
    # 将军饮马静图备份（交互模式下由 M14 可拖动组件替代）
    C, D = (88, 134), (264, 134)
    A, B, Bp = (88, 90), (264, 46), (264, 194)
    P = (146.7, 134)
    parts = [
        _seg(34, 134, 308, 134, "#2563eb", 1.8),
        _seg(*A, *C, "#94a3b8", 1.2, "3,3"), _seg(*B, *Bp, "#94a3b8", 1.2, "3,3"),
        _seg(*A, *P, "#dc2626", 1.9), _seg(*P, *B, "#d97706", 1.9), _seg(*P, *Bp, "#16a34a", 1.7, "4,3"),
        _dot(*A, "A", -10, -3), _dot(*B, "B", 10, -3), _dot(*Bp, "B′", 12, 4, "#16a34a"), _dot(*P, "P", 0, 15, "#dc2626"),
        _txt(74, 114, "2", "#475569", 10.5), _txt(278, 94, "4", "#475569", 10.5), _txt(198, 149, "CD = 8", "#2563eb", 10.5),
    ]
    return _svg("".join(parts), 340, 210)


def _svg_m14_1() -> str:
    # 正方形 ABCD (边长 6 -> 132px): A=(94,30), B=(94,162), C=(226,162), D=(226,30)
    # E on BC with BE=2 -> E=(94+44, 162)=(138,162); BD diagonal; optimal P = AE ∩ BD:
    # Line BD: y = 162 - (x-94); Line AE: from (94,30) to (138,162) slope 3 -> y = 30 + 3(x-94)
    # 162 - u = 30 + 3u => 4u = 132 => u = 33 => P=(127, 129)
    A, B, C, D = (94, 30), (94, 162), (226, 162), (226, 30)
    E, P = (138, 162), (127, 129)
    parts = [
        '<rect x="94" y="30" width="132" height="132" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*B, *D, "#2563eb", 1.7),
        _seg(*P, *E, "#dc2626", 1.8), _seg(*P, *C, "#d97706", 1.8),
        _seg(*A, *P, "#16a34a", 1.6, "4,3"),
        _dot(*A, "A", -10, -2), _dot(*B, "B", -10, 6), _dot(*C, "C", 10, 6), _dot(*D, "D", 10, -2),
        _dot(*E, "E", 0, 15, "#dc2626"), _dot(*P, "P", -11, -3, "#2563eb"),
        _txt(78, 100, "6", "#17261f", 11, True), _txt(116, 178, "BE=2", "#dc2626", 10.5, True),
        _txt(268, 96, "对称轴 BD", "#2563eb", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m14_2() -> str:
    C, A, B = (72, 162), (264, 162), (72, 66)
    D, P = (136, 98), (136, 162)
    parts = [
        f'<polygon points="{C[0]},{C[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#1f6f54", 1.7), _seg(*D, *P, "#dc2626", 1.6, "4,3"),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _dot(*C, "C", -11, 5), _dot(*A, "A", 11, 5), _dot(*B, "B", -11, 2),
        _dot(*D, "D", 9, -6, "#1f6f54"), _dot(*P, "P(动点)", 4, 15, "#dc2626"),
        _txt(50, 118, "BC=3", "#17261f", 11, True), _txt(196, 178, "AC = 6", "#17261f", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m11_0() -> str:
    B, D, M = (80, 104), (250, 104), (165, 104)
    A, C = (188.8, 22.4), (122.5, 177.6)
    parts = [
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]},{B[1]} {C[0]:.1f},{C[1]:.1f} {D[0]},{D[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*B, *D, "#1f6f54", 1.6, "4,3"), _seg(*M, *A, "#dc2626", 1.3, "3,3"), _seg(*M, *C, "#dc2626", 1.3, "3,3"),
        _ra(A[0], A[1], B[0], B[1], D[0], D[1], 8.0),
        _dot(*A, "A", 4, -8), _dot(*B, "B", -12, 4), _dot(*C, "C", -4, 15), _dot(*D, "D", 12, 4), _dot(*M, "M", 12, 13, "#dc2626"),
        _txt(122, 54, "160", "#17261f", 10.5, True), _txt(232, 58, "120", "#17261f", 10.5, True),
        _txt(86, 152, "100", "#2563eb", 10.5, True), _rad(212, 154, "3", prefix="100", color="#2563eb", size=10.5),
    ]
    return _svg("".join(parts))


def _svg_m11_1() -> str:
    A, B, D, E, C = (50, 158), (290, 158), (170, 158), (90, 158), (90, 68.6)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]:.1f}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#1f6f54", 1.8), _seg(*C, *E, "#dc2626", 1.6),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0), _ra(E[0], E[1], C[0], C[1], B[0], B[1], 7.5, "#dc2626"),
        _dot(*A, "A", -10, 5), _dot(*B, "B", 10, 5), _dot(*C, "C", 0, -10),
        _dot(*E, "E", 0, 15, "#dc2626"), _dot(*D, "D", 0, 15, "#1f6f54"),
        _txt(170, 192, "CD 为斜边中线，CE ⊥ AB，S△ACE : S△ECD = 1 : 2", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m11_2() -> str:
    A, B, C = (48, 158), (288, 158), (245.1, 66.1)
    D, E = (C[0], 158), ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]:.1f},{C[1]:.1f}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#2563eb", 1.6), _seg(*D, *E, "#dc2626", 1.7),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0), _ra(D[0], D[1], C[0], C[1], A[0], A[1], 7.5, "#2563eb"),
        _dot(*A, "A", -10, 5), _dot(*B, "B", 10, 5), _dot(*C, "C", 4, -9),
        _dot(*D, "D", 0, 15, "#2563eb"), _dot(*E, "E", -8, -8, "#dc2626"),
        _txt(259, 108, "25°", "#2563eb", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m16_0() -> str:
    A, D, E = (65, 164), (170, 164), (235, 164)
    B, C, F, G, P = (65, 59), (170, 59), (235, 99), (170, 99), (130, 164)
    parts = [
        '<rect x="65" y="59" width="105" height="105" fill="#eef6f2" stroke="#17261f" stroke-width="1.8"/>',
        '<rect x="170" y="99" width="65" height="65" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*B, *P, "#dc2626", 1.7, "4,3"), _seg(*F, *P, "#dc2626", 1.7, "4,3"),
        _ra(P[0], P[1], B[0], B[1], F[0], F[1], 8.0, "#dc2626"),
        _dot(*A, "A", -8, 14), _dot(*D, "D", 0, 15), _dot(*E, "E", 8, 14),
        _dot(*B, "B", -10, -4), _dot(*C, "C", 4, -8), _dot(*F, "F", 10, -4), _dot(*G, "G", -9, -4), _dot(*P, "P", 0, 15, "#dc2626"),
        _txt(52, 115, "a", "#1f6f54", 11.5, True), _txt(247, 134, "b", "#2563eb", 11.5, True),
    ]
    return _svg("".join(parts))


def _svg_m16_1() -> str:
    B, C, M, P, A = (60, 162), (250, 162), (155, 162), (155, 107.2), (218, 70.8)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]:.1f}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(M[0], 45, M[0], 176, "#2563eb", 1.4, "4,3"), _seg(*P, *C, "#dc2626", 1.6),
        _ra(M[0], M[1], P[0], P[1], C[0], C[1], 7.5, "#2563eb"),
        _dot(*B, "B", -11, 5), _dot(*C, "C", 11, 5), _dot(*A, "A", 4, -9),
        _dot(*M, "M", -10, 14, "#2563eb"), _dot(*P, "P", -10, -6, "#dc2626"),
        _txt(96, 154, "30°", "#1f6f54", 11, True), _txt(155, 186, "BC = 4，PB = PC", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m16_2() -> str:
    O, R = (170, 102), 46
    P1, P2 = (170 + R, 102), (170 - R * 0.7, 102 - R * 0.714)
    parts = [
        f'<circle cx="{P1[0]:.1f}" cy="{P1[1]:.1f}" r="{R}" fill="none" stroke="#93c5fd" stroke-width="1.4"/>',
        f'<circle cx="{P2[0]:.1f}" cy="{P2[1]:.1f}" r="{R}" fill="none" stroke="#93c5fd" stroke-width="1.4"/>',
        f'<circle cx="{O[0]}" cy="{O[1]}" r="{R}" fill="none" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5,4"/>',
        _seg(*O, *P1, "#1f6f54", 1.5),
        _dot(*O, "O", -10, 13, "#17261f"), _dot(*P1, "P₁", 12, 4, "#dc2626"), _dot(*P2, "P₂", -10, -8, "#dc2626"),
        _txt(193, 95, "r=6", "#1f6f54", 10.5, True),
        _txt(170, 192, "所有过定点 O 且半径为 6 的圆，其圆心 P 满足 PO = 6", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m17_0() -> str:
    # 差根方程配图：Rt△ABC, ∠C=90°, AB=√13, AC=m, BC=n
    C, A, B = (85, 162), (255, 162), (85, 48)
    parts = [
        f'<polygon points="{C[0]},{C[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.9"/>',
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _dot(*C, "C", -11, 5), _dot(*A, "A", 11, 5), _dot(*B, "B", -11, 2),
        _rad(186, 96, "13", prefix="AB = ", color="#dc2626", size=11.5),
        _txt(170, 180, "AC = m", "#1f6f54", 11.5, True), _txt(62, 108, "BC = n", "#2563eb", 11.5, True),
    ]
    return _svg("".join(parts))


def _svg_m18_0() -> str:
    parts = [
        '<rect x="70" y="22" width="150" height="150" fill="#dbeafe" fill-opacity="0.45" stroke="#2563eb" stroke-width="1.6"/>',
        '<rect x="70" y="54" width="118" height="118" fill="#dcfce7" fill-opacity="0.55" stroke="#1f6f54" stroke-width="1.6"/>',
        '<rect x="70" y="86" width="86" height="86" fill="#fef3c7" fill-opacity="0.7" stroke="#d97706" stroke-width="1.7"/>',
        _txt(113, 134, "S₁", "#b45309", 12, True), _txt(171, 74, "S₂", "#1f6f54", 12, True), _txt(203, 42, "S₃", "#2563eb", 12, True),
        _txt(113, 186, "a", "#b45309", 11, True),
        _rad(171, 186, "b", prefix="+", color="#1f6f54", size=10.5),
        _rad(205, 186, "b", prefix="+", color="#2563eb", size=10.5),
        _rad(298, 96, "b", prefix="Sₙ=[a+(n−1)", suffix="]²", color="#475569", size=10.0),
    ]
    return _svg("".join(parts), 348, 198)


def _svg_m18_1() -> str:
    A1, C1, M1 = (26, 96), (150, 96), (88, 96)
    B1, D1 = (88, 34), (122.7, 147.4)
    N1 = ((B1[0]+D1[0])/2, (B1[1]+D1[1])/2)
    A2, C2, M2 = (194, 124), (318, 124), (256, 124)
    B2, D2 = (300.6, 80.9), (234.8, 65.7)
    N2 = ((B2[0]+D2[0])/2, (B2[1]+D2[1])/2)
    parts = [
        f'<polygon points="{A1[0]},{A1[1]} {B1[0]},{B1[1]} {C1[0]},{C1[1]} {D1[0]:.1f},{D1[1]:.1f}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.6"/>',
        _seg(*A1, *C1, "#17261f", 1.4), _seg(*B1, *D1, "#2563eb", 1.5),
        _seg(*M1, *B1, "#1f6f54", 1.2, "3,3"), _seg(*M1, *D1, "#1f6f54", 1.2, "3,3"), _seg(*M1, *N1, "#dc2626", 1.6),
        _dot(*A1, "A", -9, 4), _dot(*C1, "C", 9, 4), _dot(*B1, "B", 0, -8), _dot(*D1, "D", 4, 13),
        _dot(*M1, "M", -9, 12, "#1f6f54"), _dot(*N1, "N", 10, -2, "#dc2626"),
        _txt(88, 178, "图 1（B、D 在 AC 两侧）", "#475569", 10.5),
        _seg(*A2, *C2, "#17261f", 1.5), _seg(*A2, *B2, "#17261f", 1.5), _seg(*C2, *B2, "#17261f", 1.5),
        _seg(*A2, *D2, "#17261f", 1.5), _seg(*C2, *D2, "#17261f", 1.5), _seg(*B2, *D2, "#2563eb", 1.5),
        _seg(*M2, *B2, "#1f6f54", 1.2, "3,3"), _seg(*M2, *D2, "#1f6f54", 1.2, "3,3"), _seg(*M2, *N2, "#dc2626", 1.6),
        _dot(*A2, "A", -9, 4), _dot(*C2, "C", 9, 4), _dot(*B2, "B", 9, -4), _dot(*D2, "D", -5, -8),
        _dot(*M2, "M", 0, 14, "#1f6f54"), _dot(*N2, "N", 0, -9, "#dc2626"),
        _txt(256, 178, "图 2（B、D 在 AC 同侧）", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 192)


def _svg_m18_2() -> str:
    A, B, C, D = (46, 158), (286, 158), (226, 54.1), (226, 158)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]:.1f}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#2563eb", 1.7),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0), _ra(D[0], D[1], C[0], C[1], A[0], A[1], 7.5, "#2563eb"),
        _dot(*A, "A", -11, 5), _dot(*B, "B", 11, 5), _dot(*C, "C", 0, -10), _dot(*D, "D", 0, 15, "#2563eb"),
        _txt(262, 150, "∠B = 2∠BCD", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts))


# ==============================================================================
# 模型元信息净化修正（彻底清除“函数 / 解析式 / 相似”等非八上新教材字眼）
# ==============================================================================
MODEL_META_FIXES: Dict[str, Dict[str, str]] = {
    "M13": {
        "infer": "建在直角三角形三边上的正方形、半圆或等边三角形，均满足「两直角边上图形面积之和 = 斜边上图形面积」（勾股定理的面积版）。网格里两点距离用横向格数² + 竖向格数² 再开方。",
    },
    "M14": {
        "tip": "看到「最短、最小」，脑子里立刻蹦出两个字：对称。把其中一个点关于动点所在直线翻过去变成对称点，再连直线，交点就是答案。别一上来就硬设未知数列复杂方程，轴对称拉直才是最快路径。",
    },
    "M17": {
        "name": "新定义 / 规律探究：别怕新词，按规则翻译成八上方程与根式",
    },
    "M18": {
        "infer": "压轴大题的第 (1) 问通常是送分（求一个具体线段长、角度或代数式值），第 (2)(3) 问会延续第 (1) 问的辅助线与结论。前面做不出来也要把能推出的条件全部写上。",
        "chain": "① 先只做第 (1) 问，别往后看 → ② 做不出就把题型对号入座（折叠？等腰？勾股？方程？）→ ③ 按对应模型的第一步写条件、作辅助线 → ④ 每一步都写明课内定理依据 → ⑤ 后面的小问即使不会，也把能列的关系式先写出来拿步骤分。",
        "like_txt": "旋转加等腰加勾股的三问综合题；共斜边双直角三角形分类探究；阅读新材料后解决方程与根式综合题。",
    },
}


# ==============================================================================
# 5 组重构对板模型的严格零超纲分步解答（覆盖源库串台/超纲旧解答）
# ==============================================================================
MODEL_SOLUTIONS_OVERRIDE: Dict[str, Dict[str, Any]] = {
    "M14": {
        "demo": {
            "steps": [
                ["识别“将军饮马”模型", "A、B 两定点在动点 P 所在直线 l 的同一侧，求两段折线 AP + PB 的最小值，核心动作是「作对称点，化折为直」。"],
                ["作对称点转化线段", "作点 B 关于直线 l 的对称点 B′（在 BD 的延长线上），则 BD = B′D = 4，且直线 l 垂直平分 BB′。由垂直平分线性质，对 l 上任意点 P 都有 PB = PB′。"],
                ["三点共线取最小值", "所以 AP + PB = AP + PB′ ≥ AB′（两点之间线段最短）。当且仅当 A、P、B′ 三点共线（即 P 为直线 AB′ 与 l 的交点）时取到最小值 AB′。"],
                ["构造直角三角形用勾股求 AB′", "过点 A 作 AE ⊥ BB′ 交 BD 延长线于 E，则四边形 ACDE 为矩形：AE = CD = 8，DE = AC = 2，故 B′E = B′D + DE = 4 + 2 = 6。在 Rt△AEB′ 中，AB′ = √(AE² + B′E²) = √(8² + 6²) = 10。"],
                ["面积法求此时 CP 的长", "设 CP = x，则 PD = 8 − x。因为 A、P、B′ 共线，△ACP 与 △B′DP 中，利用 △ACB′ 的面积拆分（或底高比例 AC : B′D = 2 : 4 = 1 : 2）得 CP : PD = 1 : 2，故 x / (8 − x) = 1/2，解得 x = 8/3。"],
            ],
            "ans": "AP + PB 的最小值为 10，此时 CP = 8/3。",
        },
        "prac": [
            {
                "ans": "PE + PC 的最小值为 2√10。",
                "steps": [
                    "正方形 ABCD 关于对角线 BD 成轴对称，因此点 C 关于 BD 的对称点恰好就是点 A。",
                    "对于 BD 上任意动点 P，由轴对称性质得 PC = PA，因此 PE + PC = PE + PA。",
                    "连接 AE 交 BD 于点 P，由「两点之间线段最短」，当 P 落在线段 AE 与 BD 的交点处时，PE + PA 取得最小值 AE。",
                    "在 Rt△ABE 中，∠B = 90°，AB = 6，BE = 2，由勾股定理得 AE = √(AB² + BE²) = √(6² + 2²) = √40 = 2√10。",
                ],
            },
            {
                "ans": "DP 的最小值为 2。",
                "steps": [
                    "Rt△ABC 中 ∠C = 90°、AC = 6、BC = 3。CD 平分 ∠ACB，由角平分线的性质，点 D 到 AC、BC 的距离相等，记为 d。",
                    "点 P 在 AC 上运动，由「垂线段最短」，当 DP ⊥ AC 时 DP 最短，此时 DP = d。",
                    "用面积法：S△ABC = (1/2)×6×3 = 9；又 S△ABC = S△ACD + S△BCD = (1/2)×6d + (1/2)×3d = (9/2)d，解得 d = 2。故 DP 最小值为 2。",
                ],
            },
        ],
    },
    "M10": {
        "demo": {
            "steps": [
                ["先算两段垂足投影长", "因为 AD ⊥ BC，所以 △ABD 和 △ACD 都是直角三角形。Rt△ABD 中 BD = √(AB² − AD²) = √(15² − 12²) = 9；Rt△ACD 中 CD = √(AC² − AD²) = √(13² − 12²) = 5。"],
                ["警惕“无图题必分两类”", "题干没有配图，也没有说明 △ABC 是锐角还是钝角三角形，高 AD 可能落在边 BC 上（形内），也可能落在 BC 的延长线上（形外）。"],
                ["情况 ①：高在形内（锐角三角形）", "点 D 在线段 BC 上，此时 BC = BD + CD = 9 + 5 = 14；面积 S = (1/2)×14×12 = 84。"],
                ["情况 ②：高在形外（钝角三角形）", "点 D 在线段 BC 的延长线上，此时 BC = BD − CD = 9 − 5 = 4；面积 S = (1/2)×4×12 = 24。"],
            ],
            "ans": "BC = 14（面积 84）或 BC = 4（面积 24）。",
        },
        "prac": [
            {
                "ans": "AD = 12，S△ABC = 84。",
                "steps": [
                    "AD ⊥ BC 把 △ABC 分成两个共直角边 AD 的直角三角形：Rt△ABD 与 Rt△ACD。",
                    "设 BD = x，则 CD = 14 − x。分别在两个直角三角形里用勾股定理表示 AD²：AD² = 13² − x² = 15² − (14 − x)²。",
                    "展开化简：169 − x² = 225 − (196 − 28x + x²) = 29 + 28x − x²，两边消去 −x² 得 28x = 140，解得 x = 5。",
                    "代回得 AD = √(13² − 5²) = 12，故 △ABC 面积 S = (1/2)×BC×AD = (1/2)×14×12 = 84。",
                ],
            },
            {
                "ans": "蚂蚁爬行的最短路程为 √41 cm。",
                "steps": [
                    "立体表面求最短路径的核心是「展成平面，转化为直角三角形斜边，分三种展开方式比大小」。",
                    "展开方式 ①（跨过长 4、宽 3 的面）：两直角边为 4 + 3 = 7 与 2，距离² = 7² + 2² = 53。",
                    "展开方式 ②（跨过长 4、高 2 的面）：两直角边为 4 + 2 = 6 与 3，距离² = 6² + 3² = 45。",
                    "展开方式 ③（跨过宽 3、高 2 的面）：两直角边为 3 + 2 = 5 与 4，距离² = 5² + 4² = 41。",
                    "比较 41 < 45 < 53（口诀：把较短的两条棱加在一起当直角边，斜边最短），故最短路程为 √41 cm。",
                ],
            },
        ],
    },
    "M09": {
        "demo": {
            "steps": [
                ["读题防坑：腰上高分形内/形外", "题干说“一腰上的高与另一腰所在直线的夹角为 30°”，没有说明顶角是锐角还是钝角，必须画双图分类讨论。"],
                ["情况 ①：顶角为锐角（高 BD 在三角形内部）", "BD ⊥ AC 于 D，在 Rt△ABD 中 ∠ADB = 90°，∠ABD = 30°，故顶角 ∠BAC = 90° − 30° = 60°。"],
                ["情况 ②：顶角为钝角（高 BD 落在 CA 延长线上）", "BD ⊥ CA 延长线于 D，在 Rt△ABD 中 ∠ADB = 90°，∠ABD = 30°，故外角 ∠BAD = 60°，顶角 ∠BAC = 180° − 60° = 120°。"],
                ["求面积（两种情况面积相同）", "两种情况下在 Rt△ABD 中均有 AB = 6、∠ABD = 30°，30° 所对直角边 AD = 3，由勾股得高 BD = √(6² − 3²) = 3√3；以 AC = 6 为底，面积 S = (1/2)×6×3√3 = 9√3。"],
            ],
            "ans": "顶角 ∠BAC = 60° 或 120°；△ABC 的面积为 9√3。",
        },
        "prac": [
            {
                "ans": "CP = 18 或 7/4。",
                "steps": [
                    "在 Rt△ABC 中，∠C = 90°，AC = 6，BC = 8，由勾股定理得 AB = √(6² + 8²) = 10。",
                    "△ABP 为等腰三角形，按腰的不同分三类讨论（P 在射线 CB 上，设 CP = x > 0 且 P ≠ B）：",
                    "① 当 BP = BA = 10 时：因为 BC = 8 < 10，点 P 只能落在 CB 的延长线上，此时 CP = CB + BP = 8 + 10 = 18。",
                    "② 当 PA = PB 时：点 P 在线段 BC 上（0 < x < 8），PB = 8 − x，由 Rt△ACP 得 PA² = 6² + x²；令 36 + x² = (8 − x)²，化简得 16x = 28，解得 x = 7/4。",
                    "③ 当 AP = AB = 10 时：在 Rt△ACP 中 CP = √(10² − 6²) = 8，此时点 P 与点 B 重合，构不成三角形，舍去。综上，CP = 18 或 7/4。",
                ],
            },
            {
                "ans": "① 证 △ACE ≌ △DCB (SAS) 得 AE = BD；② ∠AOB = 120°。",
                "steps": [
                    "由等边 △ACD 与等边 △BCE 得：AC = DC，CE = CB，且 ∠ACD = ∠BCE = 60°。",
                    "① 求证全等：因为 A、C、B 共线，所以 ∠DCE = 180° − 60° − 60° = 60°。于是 ∠ACE = ∠ACD + ∠DCE = 120°，∠DCB = ∠BCE + ∠DCE = 120°，即 ∠ACE = ∠DCB。由 SAS 得 △ACE ≌ △DCB，故 AE = BD。",
                    "② 求 ∠AOB：由 △ACE ≌ △DCB 得 ∠EAC = ∠BDC（即 ∠OAB = ∠BDC）。在 △BCD 中 ∠BDC + ∠DBA = 180° − ∠DCB = 180° − 120° = 60°；因此在 △AOB 中 ∠OAB + ∠OBA = ∠BDC + ∠DBA = 60°，故 ∠AOB = 180° − 60° = 120°。",
                ],
            },
        ],
    },
    "M06": {
        # demo & prac[0] 沿用原库（在 build_clean_pack.py 中只覆盖 prac[1]！）
        "_override_prac_1": {
            "ans": "(1) m ≤ 2；(2) m = 0。",
            "steps": [
                "(1) 方程有两个实数根，必须满足判别式 Δ ≥ 0：Δ = [−2(m − 1)]² − 4×1×(m² − 3) = 4(m² − 2m + 1) − 4m² + 12 = −8m + 16 ≥ 0，解得 m ≤ 2。",
                "(2) 由韦达定理：x₁ + x₂ = 2(m − 1)，x₁x₂ = m² − 3。",
                "将目标式用两根和与积表示：x₁² + x₂² = (x₁ + x₂)² − 2x₁x₂ = 4(m − 1)² − 2(m² − 3) = 2m² − 8m + 10。",
                "令 2m² − 8m + 10 = 10，整理得 2m(m − 4) = 0，解得 m₁ = 0，m₂ = 4。",
                "必做检验：结合第 (1) 问前提 m ≤ 2，m = 4 会导致 Δ < 0（无实根），必须舍去！故 m = 0。",
            ],
        },
    },
    "M17": {
        "demo": {
            "steps": [
                ["读懂“差根方程”新定义", "把新词翻译成八上数学式子：两实数根之差的绝对值等于 1，即 |x₁ − x₂| = 1。"],
                ["第 (1) 问：直接求根检验", "① x² − x = 0 的两根是 0 和 1，|1 − 0| = 1，是；② x² − 1 = 0 的两根是 ±1，|1 − (−1)| = 2 ≠ 1，不是。故填 ①。"],
                ["第 (2) 问：因式分解求参数", "x² + 2ax = x(x + 2a) = 0，两根为 0 与 −2a。由 |0 − (−2a)| = |2a| = 1，解得 a = ±1/2。"],
                ["第 (3) 问：把“差 1”和勾股连起来", "设直角边 AC = m、BC = n（m、n > 0）。由勾股定理 m² + n² = AB² = 13；由差根条件 |m − n| = 1，两边平方得 m² + n² − 2mn = 1。"],
                ["求两根和与积写出方程", "代入 13 − 2mn = 1 得 mn = 6；于是 (m + n)² = 13 + 2×6 = 25，得 m + n = 5。以 m、n 为根、二次项系数为 1 的方程是 x² − 5x + 6 = 0。"],
            ],
            "ans": "(1) ①；(2) a = ±1/2；(3) x² − 5x + 6 = 0。",
        },
        "prac": [
            {
                "ans": "(1) 4；(2) 1；(3) 证明见步骤。",
                "steps": [
                    "(1) 解 2x² − 5x + 2 = 0，因式分解得 (2x − 1)(x − 2) = 0，两根为 2 和 1/2。2 ÷ (1/2) = 4，故为 4 倍“梅石花方程”。",
                    "(2) 设两正根为 x 与 nx（n 为正整数）。由韦达定理 b = (n + 1)x，c = nx²。则 b²/(4c) = (n + 1)²/(4n) = (n² + 2n + 1)/(4n) = 1 + (n − 1)²/(4n) ≥ 1，当 n = 1 时取得最小值 1。",
                    "(3) 方程 −y² + 3y − 2 = m 整理为 y² − 3y + (2 + m) = 0，由韦达得 y₁ + y₂ = 3；且把 y₁ 代回得 m = −(y₁ − 1)(y₁ − 2)。所以 (y₁ − 1)²/m = (y₁ − 1)²/[−(y₁ − 1)(y₁ − 2)] = (1 − y₁)/(y₁ − 2)；又 1 − y₁ = y₂ − 2，故原等式得证。",
                ],
            },
            {
                "ans": "B。",
                "steps": [
                    "把前几项统一改写成「符号 × (√(n+1) − √n)」结构：a₁ = 1 − √2 = −(√2 − √1)，a₂ = +(√3 − √2)，a₃ = √3 − 2 = −(√4 − √3)，a₄ = √5 − 2 = +(√5 − √4)。",
                    "奇数项为负、偶数项为正，符号因子为 (−1)^n；括号内统一为 √(n+1) − √n。",
                    "故通项公式为 a_n = (−1)^n(√(n+1) − √n)，选 B。",
                ],
            },
        ],
    },
}


# ==============================================================================
# 16 模型 × 3 题 = 48 道全对板题干与配图总表
# `"lab"` 字段指定内嵌到该道例题卡片里的可拖动 SVG 交互实验室模式！
# ==============================================================================
MODEL_EXAMPLES_51: Dict[str, List[Dict[str, str]]] = {
    "M15": [
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠C = 90°，∠A = 45°，AC = 4]，[c2:点 D 是 AC 的中点]，"
                "点 E 是斜边 AB 上的动点（设 AE = a），[c3:将线段 ED 绕点 E 逆时针旋转 90° 得到线段 EF]，连接 DF、CF。\n"
                "(1) 当点 E 与点 A 重合时，求线段 CF 的长；\n"
                "(2) 用含 a 的代数式表示 DF²；\n"
                "(3) 当 △DFC 是以 DF 为腰的等腰三角形时，求 AE 的长。"
            ),
            "svg": _svg_m15_0(),
            "lab": "M15_rotate",
        },
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠ACB = 90°，∠B = α，点 D 是斜边 AB 的中点]。"
                "点 E 是边 BC 上一点，[c2:将线段 DE 绕点 D 旋转 2α 得到线段 DF]。\n"
                "(1) 当点 F 落在边 BC 上时，求证：① DF ⊥ AB；② BF² = AC² + BE²；\n"
                "(2) 当点 F 落在直线 BC 上且位于 △ABC 外部时，结论 BF² = AC² + BE² 是否仍然成立？请说明理由。"
            ),
            "svg": _svg_m15_1(),
        },
        {
            "stem": (
                "如图，在矩形 ABCD 中，[c1:AB = 6，AD = 8]，点 E 是边 AD 上一点，"
                "[c2:将 △ABE 沿折痕 BE 翻折，使点 A 落在矩形内部的点 F 处]，延长 BF 交边 CD 于点 G。\n"
                "(1) 当点 E 是 AD 的中点时：① 求证 DG = FG，并求 DG 的长；② 连接 AF，求 AF 的长；\n"
                "(2) 当点 E 在边 AD 上运动时，△EDF 能否成为等腰直角三角形？若能，写出 AE 的长。"
            ),
            "svg": _svg_m15_2(),
            "lab": "M15_fold",
        },
    ],
    "M09": [
        {
            "stem": (
                "已知等腰 △ABC 中 [c1:AB = AC = 6]，[c2:一腰上的高 BD 与另一腰 AC 所在直线的夹角为 30°]（即 ∠ABD = 30°）。\n"
                "(1) 求等腰 △ABC 顶角 ∠BAC 的度数；\n"
                "(2) 求 △ABC 的面积。"
            ),
            "svg": _svg_m09_0(),
        },
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠C = 90°，AC = 6，BC = 8]。"
                "点 P 是[c2:射线 CB 上的一动点]（点 P 不与点 B 重合），当 [c3:△ABP 为等腰三角形]时，求线段 CP 的长。"
            ),
            "svg": _svg_m09_1(),
        },
        {
            "stem": (
                "如图，点 C 是线段 AB 上一点，分别以 AC、BC 为边在 AB 同侧作[c1:等边 △ACD 和等边 △BCE]，"
                "连接 AE、BD 相交于点 O。\n"
                "(1) 求证：AE = BD；\n"
                "(2) 求 ∠AOB 的度数。"
            ),
            "svg": _svg_m09_2(),
        },
    ],
    "M08": [
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠ABC = 90°，AC = 10，BC = 6]。"
                "动点 P 从点 A 出发，沿 A → B → C → A 方向[c2:以每秒 2 个单位长度的速度]运动一周，设运动时间为 t 秒。\n"
                "(1) 分别用含 t 的代数式表示点 P 在边 AB 上和在边 BC 上运动时线段 BP 的长；\n"
                "(2) 当点 P 运动到 ∠BAC 的平分线与边 BC 的交点 D 处时，求 t 的值；\n"
                "(3) 在整个运动过程中，当 △BPC 为等腰三角形时，求 t 的值。"
            ),
            "svg": _svg_m08_0(),
        },
        {
            "stem": (
                "如图，在四边形 ABCD 中，[c1:BC = CD]，过点 C 作 [c2:CE ⊥ AB 于点 E（E 在线段 AB 上），"
                "CF ⊥ AD 交 AD 的延长线于点 F]，且 [c3:BE = DF]。\n"
                "(1) 求证：AC 平分 ∠DAB；\n"
                "(2) 求证：AB + AD = 2AE。"
            ),
            "svg": _svg_m08_1(),
        },
        {
            "stem": (
                "已知 △ABC（如图所示）。\n"
                "(1) 在 △ABC 的外部，利用角平分线作图找出[c1:所有到直线 AB、BC、CA 距离相等的点 P₁、P₂、P₃]；\n"
                "(2) 顺次连接 P₁、P₂、P₃ 得到 △P₁P₂P₃，判断 △P₁P₂P₃ 按角分类是什么三角形，并指出 △ABC 与它的几何关系。"
            ),
            "svg": _svg_m08_2(),
        },
    ],
    "M10": [
        {
            "stem": (
                "在 △ABC 中（题目未配图，未指明锐角或钝角），已知 [c1:AB = 15，AC = 13]，"
                "[c2:边 BC 上的高 AD = 12]，求底边 BC 的长及 △ABC 的面积。"
            ),
            "svg": _svg_m10_0(),
        },
        {
            "stem": (
                "如图，在 △ABC 中，三边长分别为 [c1:AB = 13，BC = 14，AC = 15]，"
                "[c2:过点 A 作 AD ⊥ BC 于点 D]，求高 AD 的长及 △ABC 的面积。"
            ),
            "svg": _svg_m10_1(),
        },
        {
            "stem": (
                "如图，一个长方体盒子的长、宽、高分别为 [c1:4 cm、3 cm、2 cm]。"
                "一只蚂蚁从下底面顶点 A 出发，[c2:沿长方体表面爬行到相对的顶面顶点 C₁]，求蚂蚁爬行的最短路程。"
            ),
            "svg": _svg_m10_2(),
        },
    ],
    "M12": [
        {
            "stem": (
                "如图，在 △ABC 中，[c1:AD ⊥ BC 于点 D，∠ACB = 45°]，[c2:点 G 在线段 AD 上且 DG = BD]，连接 CG。"
                "若[c3:点 E 是 AB 的中点，点 F 是 CG 的中点]，求证：DE = DF。"
            ),
            "svg": _svg_m12_0(),
        },
        {
            "stem": (
                "如图，已知 [c1:AB ⊥ BC，AD ⊥ CD]，点 E 在 BC 的延长线上，点 F 在 CD 的延长线上，且 [c2:AE = AF，BE = DF]。\n"
                "(1) 求证：∠BCA = ∠DCA；\n"
                "(2) 若 [c3:CE = 4，CF = 14，AC = 13]，求 AD 的长。"
            ),
            "svg": _svg_m12_1(),
        },
        {
            "stem": (
                "如图（新教材第 22 章勾股定理面积证法），在等腰 Rt△ABC 中，[c1:∠ACB = 90°，AC = BC = c]，过直角顶点 C 作一条不穿过三角形内部的直线 l，"
                "[c2:过点 A 作 AD ⊥ l 于点 D，过点 B 作 BE ⊥ l 于点 E]。\n"
                "(1) 求证：∠DAC = ∠BCE；\n"
                "(2) ① 求证：CD = BE；② 设 CD = BE = a，AD = CE = b，请用两种不同方式表示直角梯形 ABED 的面积，从而证明勾股定理 a² + b² = c²。"
            ),
            "svg": _svg_m12_2(),
        },
    ],
    "M13": [
        {
            "stem": (
                "如图，在正方形网格中，每个小正方形的边长均为 1，△ABC 的三个顶点均在格点上（仅使用无刻度直尺完成作图，保留作图痕迹）。\n"
                "(1) 在网格内，能使 [c1:△ACD 是以 AC 为腰的等腰三角形]的格点 D 共有 ______ 个；\n"
                "(2) 在网格中先找出格点 Q，使 [c2:AQ = AB 且 AQ ⊥ AB]，再利用网格作出 △ABC 中边 AB 上的高 CH；\n"
                "(3) 点 E 是边 AB 上一格点，请在边 BC 上确定一点 F，使得 [c3:∠EFC = ∠C]。"
            ),
            "svg": _svg_m13_0(),
        },
        {
            "stem": (
                "如图，在每个小正方形边长为 1 的网格中，格点 △ABC 满足 [c1:BA = BC]，且边 AB 沿网格线占 3 个单位长度（仅用无刻度直尺作图）。\n"
                "(1) 线段 AB 的长为 ______；\n"
                "(2) 请在网格中找格点 Q 使 [c2:QA = QC = 3]，连接 BQ 作出 ∠ABC 的平分线，并简述依据；\n"
                "(3) 请换用“角平分线的判定”思路，在网格中另找一个[c3:到 BA、BC 距离均为 1 的格点 Q]，作出 ∠ABC 的平分线。"
            ),
            "svg": _svg_m13_1(),
        },
        {
            "stem": (
                "勾股定理的面积证明与实际应用：\n"
                "(1) 如图 1（赵爽弦图），由 4 个全等直角三角形（直角边为 a、b，斜边为 c，且 a < b）与中间小正方形拼成边长为 c 的大正方形，请用面积法证明 [c1:a² + b² = c²]；\n"
                "(2) 结合“面积双求法”（整体面积等于各分块面积之和），写出另一种勾股定理面积证明思路；\n"
                "(3) 如图 2，某三角形绿地 △ABC 中，[c2:AB = AC = 500 米，BC = 600 米]，现计划从点 C 修一条[c3:到边 AB 最短的直路 CH]，求小路 CH 的长度。"
            ),
            "svg": _svg_m13_2(),
        },
    ],
    "M14": [
        {
            "stem": (
                "如图（“将军饮马”经典模型），[c1:点 A、B 位于河岸直线 l 的同一侧]，过 A、B 分别作直线 l 的垂线，垂足为 C、D，"
                "测得 [c2:AC = 2，BD = 4，CD = 8]。动点 P 在河岸直线 l 上移动。\n"
                "(1) 求折线路径 [c3:AP + PB 的最小值]（可直接在下方拖动红点 P 体验并验证）；\n"
                "(2) 当 AP + PB 取得最小值时，求垂足间距 CP 的长。"
            ),
            "svg": _svg_m14_0(),
            "lab": "M14",
        },
        {
            "stem": (
                "如图，在[c1:边长为 6 的正方形 ABCD] 中，[c2:点 E 在边 BC 上且 BE = 2]，"
                "点 P 是[c3:对角线 BD 上的动点]，连接 PE、PC，求 PE + PC 的最小值。"
            ),
            "svg": _svg_m14_1(),
        },
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠C = 90°，AC = 6，BC = 3]，[c2:CD 平分 ∠ACB 交 AB 于点 D]，"
                "点 P 是直角边 AC 上的一动点，则线段 [c3:DP 的最小值]为 ______。"
            ),
            "svg": _svg_m14_2(),
        },
    ],
    "M11": [
        {
            "stem": (
                "如图，某社区规划了一块四边形绿地 ABCD，测得 [c1:∠BAD = 90°，AB = 160 米，AD = 120 米]，"
                "[c2:BC = 100 米，CD = 100√3 米]。\n"
                "(1) 求这块四边形绿地 ABCD 的总面积；\n"
                "(2) 设计师小海提出：如果把凉亭建在[c3:对角线 BD 的中点 M 处]，那么凉亭到四个出口 A、B、C、D 的距离完全相等。你同意他的说法吗？请说明理由。"
            ),
            "svg": _svg_m11_0(),
        },
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠ACB = 90°]，[c2:CD 是斜边 AB 上的中线，CE ⊥ AB 于点 E]。"
                "若高 CE 将 △ACD 分成面积比为 [c3:S△ACE : S△ECD = 1 : 2] 的两部分，则 AC/CD 的值为 ______。"
            ),
            "svg": _svg_m11_1(),
        },
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠ACB = 90°，CD ⊥ AB 于点 D]，[c2:∠BCD = 25°]，"
                "[c3:点 E 是直角边 AC 的中点]，连接 DE，则 ∠CED = ______。"
            ),
            "svg": _svg_m11_2(),
        },
    ],
    "M06": [
        {
            "stem": (
                "利用一元二次方程的根进行实数范围内的因式分解：\n"
                "(1) 已知 [c1:x − (√17 − 3)/4 是二次三项式 2x² + 3x + t 的一个因式]，求常数 t 的值，并将 2x² + 3x + t 在实数范围内因式分解；\n"
                "(2) 若 [c2:x − 3 是二次三项式 3x² − px + q 的一个因式]，求代数式 3p − q 的值。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "定义：对于三个实数，如果其中某两个数乘积的算术平方根恰好等于第三个数，则称这三个数为一组“组合平方数”。\n"
                "(1) 判断 3、6、12 是否为一组“组合平方数”；\n"
                "(2) 若 −2、4、n 是一组“组合平方数”，求实数 n 的值；\n"
                "(3) 已知关于 x 的一元二次方程 [c1:ax² + bx + c = 0（a > 0）] 的两根之和为 p、两根之积为 −1/p（p ≠ 0），求证：a、b、c 是一组“组合平方数”；\n"
                "(4) 若正数 [c2:a = 1，b > 0，c > 0] 是一组“组合平方数”，且满足 [c3:b² + 2c² = 15 且 bc ≠ 1]，求数对 (b, c) 的值。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "已知关于 x 的一元二次方程 [c1:x² − 2(m − 1)x + m² − 3 = 0] 有[c2:两个实数根 x₁、x₂]。\n"
                "(1) 求实数 m 的取值范围；\n"
                "(2) 若 [c3:x₁² + x₂² = 10]，求实数 m 的值。"
            ),
            "svg": "",
        },
    ],
    "M05": [
        {
            "stem": (
                "某文创商店销售一款进价为 [c1:25 元/件] 的笔记本，按原价 [c1:35 元/件] 销售时，平均每天可售出 48 件。"
                "经市场调研发现，[c2:每降价 1 元，平均每天可多售出 6 件]。设每件降价 x 元（x > 0）。\n"
                "(1) 用含 x 的代数式表示降价后每天的销售量；\n"
                "(2) 若该商店希望每天的销售利润达到 [c3:432 元]，且售价不得低于成本价，求每件应降价多少元。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "某制造企业正在进行扩产规划，请完成以下两项测算任务：\n"
                "【任务一】该厂第一季度产值为 [c1:200 万元]，经过两个季度的连续增长，第三季度产值达到 [c1:288 万元]。若每季度的平均增长率相同，求每季度的平均增长率；\n"
                "【任务二】该厂原有 1 条生产线，单线年产能为 [c2:300 万元]；每增加 1 条生产线，每条生产线的年产能将减少 20 万元。若要求扩产后[c3:年总产能不低于 1200 万元]，且尽量节省投入（新增生产线尽可能少），应增加几条生产线？"
            ),
            "svg": "",
        },
        {
            "stem": (
                "高空抛物危害极大。物体从高空自由下落时，下落时间 t（秒）与下落高度 h（米）近似满足公式 [c1:t = √(h/5)]。\n"
                "(1) 小明认为：“从 120 米高处落下的时间，是从 60 米高处落下时间的 2 倍。”他的说法正确吗？请通过计算说明理由；\n"
                "(2) 一枚质量 [c2:m = 0.06 千克] 的鸡蛋从高楼自由坠落，经过 [c2:t = 5 秒] 落地。已知冲击能量公式为 [c3:E = 10mh（单位：J）]，且能量超过 65 J 即可砸伤无防护行人。请计算此次坠落的冲击能量，并判断是否会砸伤人。"
            ),
            "svg": "",
        },
    ],
    "M04": [
        {
            "stem": (
                "甲、乙两地相距 [c1:300 千米]。一辆汽车从甲地匀速驶往乙地；"
                "返程时，[c2:先按去时原速行驶 1 小时，因故障停车检修 20 分钟]，"
                "修好后为了按时返回，[c3:将车速提高 20 千米/时]，结果返程总用时与去程时间恰好相等。求汽车去时的行驶速度。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "某企业计划向 A、B 两家工厂合计采购 [c1:32 万件] 配套零件，"
                "其中向 [c2:A 厂支付货款 128 万元，向 B 厂支付货款 272 万元]。"
                "已知 [c3:A 厂的零件单价比 B 厂便宜 9 元/件]，求 A、B 两厂的零件单价分别是多少元？"
            ),
            "svg": "",
        },
        {
            "stem": (
                "解关于 x 的含参数分式方程（请按参数 m 的取值进行分类讨论，并注意检验增根）：\n"
                "[c1:2x/(x + 1) − (m + 1)/(x² + x) = (x + 1)/x]"
            ),
            "svg": "",
        },
    ],
    "M03": [
        {
            "stem": (
                "探索二次根式差与完全平方数的关系：\n"
                "(1) 已知非负数 a、b 满足 [c1:√b − √a = 1]，请补全推导：由 √b = √a + 1，两边平方得 b = ______；\n"
                "(2) 若 [c2:√m 与 √(m + 11) 是两个相邻的正整数]，求正整数 m 的值；\n"
                "(3) 若 [c3:√n 与 √(n + 216) 均为正整数，且相差 4]，求正整数 n 的值。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "观察以下二次根式化简规律：\n"
                "√(1 + 1/1² + 1/2²) = 1 + 1/(1×2)，√(1 + 1/2² + 1/3²) = 1 + 1/(2×3)，…，[c1:√(1 + 1/n² + 1/(n+1)²) = 1 + 1/[n(n+1)]]。\n"
                "请利用该规律计算：[c2:√(1 + 1/1² + 1/2²) + √(1 + 1/2² + 1/3²) + … + √(1 + 1/2024² + 1/2025²)] = ______。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "解关于 x 的一元一次不等式：[c1:−√3x ≥ 3√3 + 3x]，则 x 的取值范围是 ______（结果需分母有理化）。"
            ),
            "svg": "",
        },
    ],
    "M02": [
        {
            "stem": (
                "已知 [c1:t 是无理数]，且 [c2:(t + 3)(t − 1) 是有理数]，则下列代数式中一定是有理数的是（  ）。\n"
                "A. 2t − 3　　　　B. t² − 3　　　　C. (t − 3)(t + 1)　　　　D. (t + 1)² − 3"
            ),
            "svg": "",
        },
        {
            "stem": (
                "已知 [c1:x + 4 的平方根是 ±3]，[c2:3x + y − 1 的立方根是 3]，则 [c3:y² − x² 的算术平方根]是（  ）。\n"
                "A. ±12　　　　B. 144　　　　C. 12　　　　D. 14"
            ),
            "svg": "",
        },
        {
            "stem": (
                "若实数 x、y 满足 [c1:√(x + 3) + (y − 2)² = 0]，则 [c2:x^y 的平方根]是（  ）。\n"
                "A. 3　　　　B. 9　　　　C. ±3　　　　D. −3"
            ),
            "svg": "",
        },
    ],
    "M16": [
        {
            "stem": (
                "如图，边长分别为 a 和 b（a > b）的两个正方形并排放置，[c1:底边 A、D、E 在同一直线上]，AB = a、EF = b 且 AB ⊥ AE、EF ⊥ AE。"
                "请仅用尺规作图在[c2:线段 AE 上确定一点 P]，使得沿 BP、FP 剪开后能拼成一个新的大正方形，"
                "写出作法并证明拼成的大正方形边长为 [c3:√(a² + b²)]。"
            ),
            "svg": _svg_m16_0(),
        },
        {
            "stem": (
                "如图，在 △ABC 中，[c1:∠B = 30°，BC = 4]，若在边 AB 上找一点 P，使得 [c2:PB = PC]（到两定点等距的轨迹），求线段 PB 的长。"
            ),
            "svg": _svg_m16_1(),
            "lab": "M16_perp",
        },
        {
            "stem": (
                "在平面内，[c1:经过定点 O 且半径为 6] 的所有圆的圆心 P 所组成的轨迹是 ______（可在下方拖动红点 P 留痕验证）。"
            ),
            "svg": _svg_m16_2(),
            "lab": "M16_circle",
        },
    ],
    "M17": [
        {
            "stem": (
                "定义：如果一个一元二次方程的两个实数根之差的绝对值等于 1（即 |x₁ − x₂| = 1），那么称这个方程为“差根方程”。\n"
                "(1) 下列方程中，是“差根方程”的是 ______（填序号）：① x² − x = 0；② x² − 1 = 0；\n"
                "(2) 若关于 x 的一元二次方程 [c1:x² + 2ax = 0 是“差根方程”]，求实数 a 的值；\n"
                "(3) 如图，在 Rt△ABC 中，[c2:∠C = 90°，斜边 AB = √13]，若两直角边 AC、BC 的长恰好是某个二次项系数为 1 的一元二次“差根方程”的两个根，求这个一元二次方程。"
            ),
            "svg": _svg_m17_0(),
        },
        {
            "stem": (
                "定义：若一个一元二次方程有两个正实数根，且较大根是较小根的 n 倍（n 为正整数），则称该方程为“n 倍梅石花方程”。\n"
                "(1) 方程 [c1:2x² − 5x + 2 = 0] 是 ______ 倍“梅石花方程”；\n"
                "(2) 若关于 x 的方程 [c2:x² − bx + c = 0（b > 0，c > 0）] 是“n 倍梅石花方程”，求代数式 b²/(4c) 的最小值；\n"
                "(3) 若关于 y 的方程 [c3:−y² + 3y − 2 = m（m ≠ 0）] 有两个实数根 y₁、y₂，求证：(y₁ − 1)²/m = (y₂ − 2)/(y₁ − 2)。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "观察按一定规律排列的一列实数：[c1:1 − √2，√3 − √2，√3 − 2，√5 − 2，…]，则第 n 个数 a_n 为（  ）。\n"
                "A. (−1)^(n+1)(√(n+1) − √n)　　　　B. (−1)^n(√(n+1) − √n)\n"
                "C. √(n+1) − √n　　　　　　　　　　D. (−1)^n(√n − √(n−1))"
            ),
            "svg": "",
        },
    ],
    "M18": [
        {
            "stem": (
                "如图，有一系列边长依次递增的正方形，第 n 个正方形的边长为 [c1:a + (n − 1)√b]（a > 0，b > 0，n 为正整数），面积记为 S_n = [a + (n − 1)√b]²。\n"
                "(1) 当 [c2:a = 1，b = 3] 时，分别求 S₃ − S₂ 与 S₄ − S₃ 的值；\n"
                "(2) 猜想 S_{n+1} − S_n 的一般表达式，并加以证明；\n"
                "(3) 当 [c3:a = 2，b = 5] 时，记 t_n = S_{n+1} − S_n，令 T_n = t₁ + t₂ + … + t_n。若 T_n − 4√5n = 28n + 12，求正整数 n 的值。"
            ),
            "svg": _svg_m18_0(),
        },
        {
            "stem": (
                "如图，在 Rt△ABC 和 Rt△ADC 中，[c1:∠ABC = ∠ADC = 90°]，共斜边 AC，[c2:点 M 是 AC 的中点，点 N 是 BD 的中点]，连接 BM、DM、MN。\n"
                "(1) 如图 1，当点 B、D 位于 AC 两侧时：① 求证 MN ⊥ BD；② 若 [c3:∠BAC = 45°，∠DAC = 28°]，求 ∠BMN 的度数；\n"
                "(2) 如图 2，当点 B、D 位于 AC 同侧，且 ∠BAC = α、∠DAC = β（β > α）时，用含 α、β 的代数式表示 ∠BMN。"
            ),
            "svg": _svg_m18_1(),
        },
        {
            "stem": (
                "如图，在 Rt△ABC 中，[c1:∠ACB = 90°，CD ⊥ AB 于点 D]，若 [c2:∠B = 2∠BCD]，则 ∠A = ______。"
            ),
            "svg": _svg_m18_2(),
        },
    ],
}
