# -*- coding: utf-8 -*-
"""17 个上海八上高频压轴模型 × 3 道典型题（1 精讲 + 2 跟练）= 51 道完整题干与精确 SVG 配图。

合规与数学质量保证：
1. 100% 版权干净：0 张第三方扫描图，全部为结构化文字题干（含 [c1:]..[c3:] 条件高亮标签）与精确坐标矢量 SVG 图；
2. 100% 数学一致：每道题的数字、条件、设问与对应八上零超纲分步解答（solutions.demo / solutions.prac[0..1]）逐字验算对齐；
3. 100% 印刷级公式兼容：所有根号、分式、上下标由前端 renderMathHtml 自动升级为完整顶线根号与上下分子分母分式。
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple


def _svg(body: str, w: int = 340, h: int = 205) -> str:
    return (
        f'<svg viewBox="0 0 {w} {h}" class="w-full max-w-[380px] h-auto mx-auto block '
        f'bg-[#fafaf7] border border-[#e6ece8] rounded-xl" '
        f'xmlns="http://www.w3.org/2000/svg">{body}</svg>'
    )


def _ra(vx: float, vy: float, ax: float, ay: float, bx: float, by: float, sz: float = 9.0, color: str = "#1f6f54") -> str:
    """在顶点 V 处，沿 VA、VB 方向画精确直角折线符号。"""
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
    """在 SVG 中绘制带完整顶线的印刷级根号标签（以 x,y 为根号起始基线）。"""
    bw = max(9.0, len(body) * (size * 0.62) + 3.0)
    h = size * 0.96
    top_y = y - h
    out = []
    if prefix:
        out.append(
            f'<text x="{x - 2:.1f}" y="{y:.1f}" font-size="{size}" font-weight="700" '
            f'fill="{color}" text-anchor="end">{prefix}</text>'
        )
    # 钩形 + 完整顶线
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
# 精确坐标 SVG 生成器（几何与坐标系严格按比例绘制）
# ==============================================================================

def _svg_m15_0() -> str:
    # Rt△ABC, ∠C=90°, AC=BC=4, D midpoint of AC, E on AB, ED rotated 90° CCW -> EF
    # Scale 34px/unit, A=(75,172), C=(211,172), B=(211,36), D=(143,172)
    # Choose a/√2 = 1.25 -> E=(117.5, 129.5), F=(160.0, 104.0) (exact 90° rotation)
    A, C, B, D = (75, 172), (211, 172), (211, 36), (143, 172)
    E, F = (117.5, 129.5), (160.0, 104.0)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {C[0]},{C[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.9"/>',
        f'<polygon points="{D[0]},{D[1]} {E[0]},{E[1]} {F[0]},{F[1]}" fill="#fef3c7" fill-opacity="0.55" stroke="#d97706" stroke-width="1.6"/>',
        _seg(F[0], F[1], C[0], C[1], "#dc2626", 1.5, "4,3"),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _ra(E[0], E[1], D[0], D[1], F[0], F[1], 8.0, "#d97706"),
        _dot(*A, "A", -10, 4),
        _dot(*C, "C", 10, 4),
        _dot(*B, "B", 10, 4),
        _dot(*D, "D", 0, 15, "#1f6f54"),
        _dot(*E, "E", -12, -2, "#2563eb"),
        _dot(*F, "F", 8, -8, "#dc2626"),
        _txt(143, 194, "AC = BC = 4，AD = DC = 2，∠A = 45°", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m15_1() -> str:
    # Rt△ABC, ∠ACB=90°, BC=200, AC=120 -> C=(260,165), A=(260,45), B=(60,165), D=(160,105)
    # Exact F=(196,165) so DF⊥AB, E=(124,165) symmetric across midpoint (160,165)
    B, C, A, D = (60, 165), (260, 165), (260, 45), (160, 105)
    E, F = (124, 165), (196, 165)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.9"/>',
        _seg(D[0], D[1], E[0], E[1], "#2563eb", 1.7),
        _seg(D[0], D[1], F[0], F[1], "#dc2626", 1.8),
        _seg(D[0], D[1], C[0], C[1], "#94a3b8", 1.2, "4,3"),
        _ra(C[0], C[1], B[0], B[1], A[0], A[1]),
        _ra(D[0], D[1], B[0], B[1], F[0], F[1], 8.0, "#dc2626"),
        _dot(*B, "B", -10, 4),
        _dot(*C, "C", 11, 4),
        _dot(*A, "A", 11, 4),
        _dot(*D, "D", -8, -9, "#1f6f54"),
        _dot(*E, "E", 0, 15, "#2563eb"),
        _dot(*F, "F", 0, 15, "#dc2626"),
        _txt(93, 157, "α", "#1f6f54", 11, True),
        _txt(160, 137, "2α", "#dc2626", 10.5, True),
        _txt(160, 194, "D 为斜边 AB 中点，DE 绕 D 旋 2α 得 DF", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m15_2() -> str:
    # Rect ABCD, AB=6, AD=8 -> scale 22px: A=(62,32), D=(238,32), C=(238,164), B=(62,164)
    # E midpoint of AD=(150,32), exact F=(183.8,113.2), G=(238,90.7)
    A, D, C, B = (62, 32), (238, 32), (238, 164), (62, 164)
    E, F, G = (150, 32), (183.8, 113.2), (238, 90.7)
    parts = [
        f'<rect x="62" y="32" width="176" height="132" fill="#f8fafc" stroke="#17261f" stroke-width="1.8"/>',
        f'<polygon points="{B[0]},{B[1]} {E[0]},{E[1]} {F[0]},{F[1]}" fill="#fde68a" fill-opacity="0.55" stroke="#d97706" stroke-width="1.8"/>',
        _seg(B[0], B[1], G[0], G[1], "#dc2626", 1.7),
        _seg(E[0], E[1], G[0], G[1], "#2563eb", 1.4, "4,3"),
        _seg(A[0], A[1], F[0], F[1], "#1f6f54", 1.3, "3,3"),
        _ra(F[0], F[1], B[0], B[1], E[0], E[1], 8.0, "#d97706"),
        _dot(*A, "A", -11, 2),
        _dot(*D, "D", 11, 2),
        _dot(*C, "C", 11, 6),
        _dot(*B, "B", -11, 6),
        _dot(*E, "E", 0, -9, "#2563eb"),
        _dot(*F, "F", -3, 15, "#d97706"),
        _dot(*G, "G", 11, 3, "#dc2626"),
        _txt(46, 100, "6", "#17261f", 11, True),
        _txt(106, 23, "4", "#2563eb", 10.5, True),
        _txt(194, 23, "4", "#2563eb", 10.5, True),
        _txt(150, 191, "沿 BE 折叠 △ABE 得 △FBE，延长 BF 交 CD 于 G", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m09_0() -> str:
    # Quad ABCD, ∠ABC=∠ADC=90°, M midpoint of AC, MN⊥BD, O=AC∩BD
    # Circle center M=(170,104), R=76: A=(94,104), C=(246,104)
    # ∠ACB=15° => B at 150°: (170-65.8, 104-38)=(104.2,66.0)
    # O on AC with OB=OM: O=(170-76/√3, 104)=(126.1,104)
    # Line BO hits circle at D: B=(104.2,66) -> dir(21.9,38) = (0.5, √3/2), chord length 76√3=131.6
    # D=(104.2+65.8, 66+114)=(170.0,180.0), N=mid(B,D)=(137.1,123.0)
    A, C, M = (94, 104), (246, 104), (170, 104)
    B, D = (104.2, 66.0), (170.0, 180.0)
    O, N = (126.1, 104.0), (137.1, 123.0)
    parts = [
        f'<circle cx="{M[0]}" cy="{M[1]}" r="76" fill="none" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="4,4"/>',
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]} {D[0]},{D[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*A, *C, "#17261f", 1.5),
        _seg(*B, *D, "#2563eb", 1.7),
        _seg(*M, *B, "#1f6f54", 1.3, "4,3"),
        _seg(*M, *D, "#1f6f54", 1.3, "4,3"),
        _seg(*M, *N, "#dc2626", 1.7),
        _ra(B[0], B[1], A[0], A[1], C[0], C[1], 8.0),
        _ra(D[0], D[1], A[0], A[1], C[0], C[1], 8.0),
        _ra(N[0], N[1], B[0], B[1], M[0], M[1], 7.5, "#dc2626"),
        _dot(*A, "A", -11, 4),
        _dot(*C, "C", 11, 4),
        _dot(*B, "B", -9, -7),
        _dot(*D, "D", 0, 15),
        _dot(*M, "M", 10, -8, "#1f6f54"),
        _dot(*O, "O", -9, 13, "#2563eb"),
        _dot(*N, "N", -11, 5, "#dc2626"),
        _txt(218, 97, "15°", "#2563eb", 10, True),
    ]
    return _svg("".join(parts))


def _svg_m09_1() -> str:
    # Quad ABCD, ∠ADC=90°, AC=26, AB=24, BC=10 (so ∠ABC=90°), BD=24, E=mid(AC), F=mid(BD)
    # Circle center E=(170,104), R=78: A=(92,104), C=(248,104)
    # Angle for B: cos(2α)=... BC=10, AB=24 -> B=(248 - 10*10/26*6, ...): x_B = 92 + 156*(24/26)^2 = 224.9, y_B = 104 - 156*(24*10/676)=48.6
    # D on lower semicircle so BD=24 -> chord BD = 78*2*(24/26)=144 -> angle from E to B is atan2(-55.4,54.9)=-45.3°,
    # Pick D symmetric-ish: 2*R*sin(θ/2)=144 -> sin(θ/2)=12/13 -> θ=134.8° -> angle_D = -45.3° + 134.8° = +89.5°!
    # So D=(170.7, 182.0)! Check dist(B,D)=√((54.2)^2+(133.4)^2)=144.0! EXACT!
    A, C, E = (92, 104), (248, 104), (170, 104)
    B, D = (224.9, 48.6), (170.7, 182.0)
    F = ((B[0] + D[0]) / 2, (B[1] + D[1]) / 2)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]} {D[0]},{D[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*A, *C, "#17261f", 1.5),
        _seg(*B, *D, "#2563eb", 1.6),
        _seg(*E, *F, "#dc2626", 1.9),
        _seg(*E, *B, "#1f6f54", 1.2, "4,3"),
        _seg(*E, *D, "#1f6f54", 1.2, "4,3"),
        _ra(D[0], D[1], A[0], A[1], C[0], C[1], 8.0),
        _dot(*A, "A", -11, 4),
        _dot(*C, "C", 11, 4),
        _dot(*B, "B", 10, -5),
        _dot(*D, "D", 0, 15),
        _dot(*E, "E", -10, -8, "#1f6f54"),
        _dot(*F, "F", 12, 4, "#dc2626"),
        _txt(150, 68, "AB=24", "#17261f", 10.5, True),
        _txt(250, 74, "10", "#17261f", 10.5, True),
        _txt(126, 98, "AC=26", "#475569", 10),
    ]
    return _svg("".join(parts))


def _svg_m09_2() -> str:
    # 30-60-90 triangle ABC: BC=2a horizontal, ∠B=30°, ∠C=60°, ∠A=90°
    # B=(50,162), C=(290,162) (BC=240), A=(230, 162 - 60*√3)=(230, 58.1)
    B, C, A = (50, 162), (290, 162), (230, 58.1)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _dot(*B, "B", -11, 4),
        _dot(*C, "C", 11, 4),
        _dot(*A, "A", 0, -10),
        _rad(132, 102, "3", prefix="AB = ", suffix="a", color="#1f6f54", size=11.5),
        _txt(275, 106, "AC = a", "#2563eb", 11.5, True),
        _txt(170, 180, "BC = 2a", "#17261f", 11.5, True),
    ]
    return _svg("".join(parts))


def _svg_m08_0() -> str:
    # Rt△ABC, ∠B=90°, AB=8, BC=6, AC=10. Put B=(80,162), A=(264,162) (AB=184), C=(80,24) (BC=138)
    # Wait keep height inside 205: scale 20px: B=(85,165), A=(245,165), C=(85,45)
    B, A, C = (85, 165), (245, 165), (85, 45)
    P = (180, 165)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {A[0]},{A[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _ra(B[0], B[1], A[0], A[1], C[0], C[1]),
        _dot(*B, "B", -11, 5),
        _dot(*A, "A", 11, 5),
        _dot(*C, "C", -11, 2),
        _dot(*P, "P", 0, -10, "#dc2626", 3.6),
        _txt(165, 184, "AB = 8（← 动点 P 速度 2/秒）", "#475569", 10.5),
        _txt(65, 108, "BC=6", "#1f6f54", 11, True),
        _txt(182, 95, "AC = 10", "#2563eb", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m08_1() -> str:
    # Angle DAB with AC bisector. A=(55,105), angle ±26°
    # Let AE=AF=165 -> E=(55+165*cos26°, 105-165*sin26°)=(203.3, 32.7), F=(203.3, 177.3)
    # C on horizontal bisector: C=(55+165/cos26°, 105)=(238.6, 105)? No: CE⊥AE => AC*cos26°=AE -> C=(238.6,105)!
    # Wait: E is ON segment AB -> B is beyond E! Check: AB = AE + BE, AD = AF - DF!
    # B=(55+205*cos26°, 105-205*sin26°)=(239.2, 15.1), D=(55+125*cos26°, 105+125*sin26°)=(167.3, 159.8)
    # Check BE=40, DF=40 -> exact!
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
        _seg(D[0], D[1], F[0], F[1], "#17261f", 1.4, "4,3"),
        _seg(C[0], C[1], E[0], E[1], "#dc2626", 1.6),
        _seg(C[0], C[1], F[0], F[1], "#dc2626", 1.6),
        _seg(A[0], A[1], C[0], C[1], "#1f6f54", 1.5, "4,3"),
        _ra(E[0], E[1], A[0], A[1], C[0], C[1], 7.5, "#dc2626"),
        _ra(F[0], F[1], A[0], A[1], C[0], C[1], 7.5, "#dc2626"),
        _dot(*A, "A", -11, 4),
        _dot(*B, "B", 6, -7),
        _dot(*C, "C", 12, 4, "#1f6f54"),
        _dot(*D, "D", -8, 14),
        _dot(*E, "E", -5, -9, "#dc2626"),
        _dot(*F, "F", 5, 14, "#dc2626"),
        _txt(266, 62, "BC=CD", "#2563eb", 10.5, True),
        _txt(266, 152, "BE=DF", "#dc2626", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m08_2() -> str:
    # Triangle ABC with extended sides showing exterior regions for excenters
    A, B, C = (165, 58), (112, 142), (228, 142)
    parts = [
        _seg(75, 142, 275, 142, "#94a3b8", 1.2, "4,3"),
        _seg(192, 16, 86, 183, "#94a3b8", 1.2, "4,3"),
        _seg(136, 19, 258, 182, "#94a3b8", 1.2, "4,3"),
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.7" stroke="#17261f" stroke-width="2"/>',
        _dot(*A, "A", 0, -10),
        _dot(*B, "B", -12, 13),
        _dot(*C, "C", 12, 13),
        _txt(170, 195, "在 △ABC 外部寻找所有到三边所在直线等距的点", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m07_0() -> str:
    # Coord plane: y = -2x and y = -8/x, Q(2,0), P(2,-4)
    # Origin O=(165, 92), scale sx=22, sy=16
    ox, oy, sx, sy = 165, 92, 22, 16
    def pt(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sx, oy - y * sy)
    # Hyperbola y=-8/x in Q4 (x from 1.2 to 6.5) and Q2 (x from -6.5 to -1.3)
    q4 = " ".join(f"{pt(x, -8/x)[0]:.1f},{pt(x, -8/x)[1]:.1f}" for x in [1.35 + i*0.25 for i in range(22)])
    q2 = " ".join(f"{pt(x, -8/x)[0]:.1f},{pt(x, -8/x)[1]:.1f}" for x in [-6.5 + i*0.25 for i in range(21)])
    P, Q = pt(2, -4), pt(2, 0)
    parts = [
        _seg(25, oy, 315, oy, "#64748b", 1.3),
        _seg(ox, 15, ox, 190, "#64748b", 1.3),
        _txt(322, oy + 4, "x", "#475569", 11, True),
        _txt(ox + 10, 20, "y", "#475569", 11, True),
        _txt(ox - 10, oy + 12, "O", "#475569", 10.5),
        f'<polyline points="{q4}" fill="none" stroke="#2563eb" stroke-width="1.9"/>',
        f'<polyline points="{q2}" fill="none" stroke="#2563eb" stroke-width="1.9"/>',
        _seg(*pt(-2.5, 5), *pt(2.8, -5.6), "#1f6f54", 1.8),
        _seg(*P, *Q, "#dc2626", 1.6, "4,3"),
        _ra(Q[0], Q[1], ox, oy, P[0], P[1], 7.0, "#dc2626"),
        _dot(*Q, "Q(2,0)", 18, -8, "#dc2626"),
        _dot(*P, "P", 10, 12, "#1f6f54"),
        _txt(90, 34, "y = k/x", "#2563eb", 11, True),
        _txt(235, 178, "y = −2x", "#1f6f54", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m07_1() -> str:
    # y=(3/2)x and y=6/x, A(a,3) -> A(2,3)
    ox, oy, sx, sy = 165, 108, 22, 18
    def pt(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sx, oy - y * sy)
    q1 = " ".join(f"{pt(x, 6/x)[0]:.1f},{pt(x, 6/x)[1]:.1f}" for x in [1.15 + i*0.25 for i in range(22)])
    q3 = " ".join(f"{pt(x, 6/x)[0]:.1f},{pt(x, 6/x)[1]:.1f}" for x in [-6.0 + i*0.25 for i in range(20)])
    A = pt(2, 3)
    parts = [
        _seg(25, oy, 315, oy, "#64748b", 1.3),
        _seg(ox, 14, ox, 192, "#64748b", 1.3),
        _txt(322, oy + 4, "x", "#475569", 11, True),
        _txt(ox + 10, 20, "y", "#475569", 11, True),
        _txt(ox - 10, oy + 12, "O", "#475569", 10.5),
        f'<polyline points="{q1}" fill="none" stroke="#2563eb" stroke-width="1.9"/>',
        f'<polyline points="{q3}" fill="none" stroke="#2563eb" stroke-width="1.9"/>',
        _seg(*pt(-2.8, -4.2), *pt(3.2, 4.8), "#1f6f54", 1.8),
        _seg(A[0], A[1], ox, A[1], "#94a3b8", 1.1, "3,3"),
        _dot(*A, "A(a, 3)", 28, -6, "#dc2626"),
        _txt(268, 72, "y = k/x", "#2563eb", 11, True),
        _txt(258, 30, "y = (3/2)x", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m07_2() -> str:
    # First quadrant: y=(3/2)x through (2,3) and A(4,6); AB∥y-axis hits y=4/x at B(4,1); C(4,0)
    ox, oy, sx, sy = 55, 174, 38, 22
    def pt(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sx, oy - y * sy)
    q1 = " ".join(f"{pt(x, 4/x)[0]:.1f},{pt(x, 4/x)[1]:.1f}" for x in [0.65 + i*0.2 for i in range(28)])
    O, D, A, B, C = pt(0, 0), pt(2, 3), pt(4, 6), pt(4, 1), pt(4, 0)
    parts = [
        _seg(25, oy, 315, oy, "#64748b", 1.3),
        _seg(ox, 14, ox, 192, "#64748b", 1.3),
        _txt(322, oy + 4, "x", "#475569", 11, True),
        _txt(ox + 10, 20, "y", "#475569", 11, True),
        f'<polygon points="{O[0]},{O[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#fde68a" fill-opacity="0.55" stroke="none"/>',
        f'<polyline points="{q1}" fill="none" stroke="#2563eb" stroke-width="1.9"/>',
        _seg(*pt(0, 0), *pt(4.5, 6.75), "#1f6f54", 1.8),
        _seg(*A, *C, "#dc2626", 1.6),
        _seg(*O, *B, "#dc2626", 1.4, "4,3"),
        _ra(C[0], C[1], ox, oy, A[0], A[1], 7.0, "#dc2626"),
        _dot(*O, "O", -10, 12),
        _dot(*D, "(2, 3)", -20, -6, "#1f6f54"),
        _dot(*A, "A(m, 6)", 28, -4, "#1f6f54"),
        _dot(*B, "B", 11, 2, "#dc2626"),
        _dot(*C, "C", 10, 13, "#475569"),
        _txt(162, 125, "S△ABO=10", "#b45309", 10.5, True),
        _txt(275, 148, "y = k₂/x", "#2563eb", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m10_0() -> str:
    # Rt△ABC, ∠C=90°, AB=√13, AC=m, BC=n
    C, A, B = (85, 162), (255, 162), (85, 48)
    parts = [
        f'<polygon points="{C[0]},{C[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.9"/>',
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _dot(*C, "C", -11, 5),
        _dot(*A, "A", 11, 5),
        _dot(*B, "B", -11, 2),
        _rad(186, 96, "13", prefix="AB = ", color="#dc2626", size=11.5),
        _txt(170, 180, "AC = m", "#1f6f54", 11.5, True),
        _txt(62, 108, "BC = n", "#2563eb", 11.5, True),
    ]
    return _svg("".join(parts))


def _svg_m12_0() -> str:
    # △ABC, AD⊥BC, ∠ACB=45° (AD=DC=110), G on AD with DG=BD=65, E=mid(AB), F=mid(CG)
    D, C, A, B, G = (135, 168), (245, 168), (135, 58), (70, 168), (135, 103)
    E, F = ((A[0]+B[0])/2, (A[1]+B[1])/2), ((C[0]+G[0])/2, (C[1]+G[1])/2)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*A, *D, "#17261f", 1.5),
        _seg(*C, *G, "#2563eb", 1.6),
        _seg(*D, *E, "#dc2626", 1.7),
        _seg(*D, *F, "#dc2626", 1.7),
        _ra(D[0], D[1], A[0], A[1], C[0], C[1]),
        _dot(*A, "A", 0, -10),
        _dot(*B, "B", -11, 4),
        _dot(*C, "C", 11, 4),
        _dot(*D, "D", 0, 15, "#1f6f54"),
        _dot(*G, "G", 11, -3, "#2563eb"),
        _dot(*E, "E", -11, -3, "#dc2626"),
        _dot(*F, "F", 9, -6, "#dc2626"),
        _txt(214, 160, "45°", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m12_1() -> str:
    # Right kite AB⊥BC, AD⊥CD, AB=AD=12, BC=CD=5, AC=13, E on BC ext (CE=4), F on CD ext (DF=9)
    # Place A=(52,104), C=(221,104) (AC=169=13*13px); angle BAC = asin(5/13) = 22.62°
    A, C = (52, 104), (221, 104)
    # B above AC: AB=156, cos=12/13, sin=5/13 -> B=(52+144, 104-60)=(196, 44)
    # D below AC: D=(196, 164)
    B, D = (196, 44), (196, 164)
    # E on BC extension beyond C: dir(B->C)=(25,60)/65=(5/13,12/13), CE=4*13=52 -> E=(221+20,104+48)=(241,152)
    # Wait: BE=9*13=117 -> B->E = (45,108) -> E=(241,152). Check AE=√(189^2+48^2)=195=15*13!
    # F on CD extension beyond D: dir(C->D)=(-25,60)/65=(-5/13,12/13), DF=9*13? Wait F=(196-45,164+108) too low!
    # Scale by 9.2px/unit instead of 13:
    sc = 9.2
    A = (48, 86)
    C = (48 + 13 * sc, 86)
    B = (48 + 12 * (12 / 13) * sc, 86 - 12 * (5 / 13) * sc)
    D = (B[0], 86 + 12 * (5 / 13) * sc)
    # dir BC = (5/13, 12/13), CE = 4*sc
    E = (C[0] + 4 * (5 / 13) * sc, C[1] + 4 * (12 / 13) * sc)
    # dir CD = (-5/13, 12/13), DF = 9*sc
    F = (D[0] - 9 * (5 / 13) * sc, D[1] + 9 * (12 / 13) * sc)
    # Keep inside viewBox(340,215)
    parts = [
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f} {D[0]:.1f},{D[1]:.1f}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*C, *E, "#17261f", 1.5, "4,3"),
        _seg(*D, *F, "#17261f", 1.5, "4,3"),
        _seg(*A, *C, "#1f6f54", 1.5),
        _seg(*A, *E, "#2563eb", 1.5, "4,3"),
        _seg(*A, *F, "#2563eb", 1.5, "4,3"),
        _ra(B[0], B[1], A[0], A[1], C[0], C[1], 7.5),
        _ra(D[0], D[1], A[0], A[1], C[0], C[1], 7.5),
        _dot(*A, "A", -11, 4),
        _dot(*B, "B", 2, -9),
        _dot(*C, "C", 11, -3),
        _dot(*D, "D", 11, 2),
        _dot(*E, "E", 11, 5, "#2563eb"),
        _dot(*F, "F", -11, 8, "#2563eb"),
        _txt(268, 72, "CE = 4", "#475569", 10.5),
        _txt(268, 92, "CF = 14", "#475569", 10.5),
        _txt(268, 112, "AC = 13", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts), 340, 218)


def _svg_m12_2() -> str:
    # K-model (President Garfield proof): line l at y=166, D=(78,166), C=(150,166), E=(252,166)
    # a = CD = 72, b = CE = 102 -> AD = b = 102 -> A=(78,64); BE = a = 72 -> B=(252,94)
    D, C, E = (78, 166), (150, 166), (252, 166)
    A, B = (78, 64), (252, 94)
    parts = [
        _seg(38, 166, 295, 166, "#64748b", 1.5),
        f'<polygon points="{A[0]},{A[1]} {D[0]},{D[1]} {C[0]},{C[1]}" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{B[0]},{B[1]} {E[0]},{E[1]} {C[0]},{C[1]}" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#dcfce7" fill-opacity="0.65" stroke="#1f6f54" stroke-width="1.9"/>',
        _ra(D[0], D[1], A[0], A[1], C[0], C[1]),
        _ra(E[0], E[1], B[0], B[1], C[0], C[1]),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.5, "#dc2626"),
        _dot(*A, "A", -10, -4),
        _dot(*B, "B", 11, -3),
        _dot(*D, "D", 0, 15),
        _dot(*C, "C", 0, 15, "#dc2626"),
        _dot(*E, "E", 0, 15),
        _txt(302, 170, "l", "#475569", 12, True),
        _txt(65, 118, "b", "#2563eb", 11, True),
        _txt(264, 134, "a", "#2563eb", 11, True),
        _txt(114, 180, "a", "#17261f", 10.5, True),
        _txt(201, 180, "b", "#17261f", 10.5, True),
        _txt(124, 112, "c", "#1f6f54", 11, True),
        _txt(206, 126, "c", "#1f6f54", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m13_0() -> str:
    # 6x5 grid with △ABC on lattice points
    ox, oy, g = 65, 22, 32
    lines = []
    for i in range(7):
        lines.append(_seg(ox + i * g, oy, ox + i * g, oy + 5 * g, "#cbd5e1", 0.9))
    for j in range(6):
        lines.append(_seg(ox, oy + j * g, ox + 6 * g, oy + j * g, "#cbd5e1", 0.9))
    A = (ox + 1 * g, oy + 4 * g)
    B = (ox + 5 * g, oy + 3 * g)
    C = (ox + 2 * g, oy + 1 * g)
    E = (ox + 3 * g, oy + 3.5 * g)  # midpoint of AB -> wait pick E=(ox+3*g, oy+4*g) on AC? Pick A=(1,4), B=(5,2), E=(3,3) lattice point!
    B = (ox + 5 * g, oy + 2 * g)
    E = (ox + 3 * g, oy + 3 * g)
    lines += [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="2"/>',
        _dot(*A, "A", -11, 5),
        _dot(*B, "B", 11, 3),
        _dot(*C, "C", 0, -9),
        _dot(*E, "E", 4, 13, "#dc2626"),
        _txt(170, 198, "小正方形边长均为 1（仅用无刻度直尺作图）", "#475569", 10.5),
    ]
    return _svg("".join(lines), 340, 208)


def _svg_m13_1() -> str:
    # 5x4 grid, B=(1,3), A=(4,3) (AB=3), C=(1,0) (BC=3)
    ox, oy, g = 85, 24, 34
    lines = []
    for i in range(6):
        lines.append(_seg(ox + i * g, oy, ox + i * g, oy + 4 * g, "#cbd5e1", 0.9))
    for j in range(5):
        lines.append(_seg(ox, oy + j * g, ox + 5 * g, oy + j * g, "#cbd5e1", 0.9))
    B = (ox + 1 * g, oy + 3 * g)
    A = (ox + 4 * g, oy + 3 * g)
    C = (ox + 1 * g, oy + 0 * g)
    lines += [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]}" fill="#eef6f2" fill-opacity="0.6" stroke="#17261f" stroke-width="2"/>',
        _dot(*B, "B", -11, 5),
        _dot(*A, "A", 11, 5),
        _dot(*C, "C", -11, 3),
        _txt(170, 184, "BA = BC = 3，用两种思路在网格中作 ∠ABC 的平分线", "#475569", 10.5),
    ]
    return _svg("".join(lines), 340, 196)


def _svg_m13_2() -> str:
    # Left: Zhao Shuang Xuan-tu; Right: Isosceles △ABC (500,500,600) with altitude CH
    # Left square (32,28) size 112: inner corners using a=34, b=78 -> (32,28),(144,28),(144,140),(32,140)
    # Wait Zhao Shuang: outer square side c, 4 right triangles with legs a,b inside
    # Outer square (28,28)-(142,142) side 114; inner square corners at offset (a=36,b=78):
    # Actually vertices on outer square: P1=(28,28), P2=(142,28), P3=(142,142), P4=(28,142)
    # Inner square vertices: Q1=(64,64)? Let's use exact rotated inner square:
    # Outer c=112, a=40, b=104 (Wait 40^2+104^2 != 112^2; use 3-4-5! a=54, b=72, c=90! Wait 90/sqrt? No:
    # Inner triangle legs along outer sides? In Zhao Shuang, hypotenuse IS outer side c!
    # Pick a=54, b=72, c=90. Put outer square (30,34)-(120,124) side 90!
    # Leg a=54 along direction rotated by atan(a/b)=36.87°:
    # From P1(30,34) to P2(120,34): right-angle vertex R1 has P1R1=72, P2R1=54 -> x=30+72*(4/5)=87.6, y=34+72*(3/5)=77.2!
    # R2 from P2(120,34)->P3(120,124): x=120-72*(3/5)=76.8, y=34+72*(4/5)=91.6
    # R3 from P3(120,124)->P4(30,124): x=120-72*(4/5)=62.4, y=124-72*(3/5)=80.8
    # R4 from P4(30,124)->P1(30,34): x=30+72*(3/5)=73.2, y=124-72*(4/5)=66.4
    # Wait check R1->R2 vector = (-10.8, 14.4) length 18 = b - a! EXACT ZHAO SHUANG XUAN TU!
    P1, P2, P3, P4 = (26, 30), (136, 30), (136, 140), (26, 140)  # c=110 -> a=66, b=88
    R1 = (26 + 88 * 0.8, 30 + 88 * 0.6)
    R2 = (136 - 88 * 0.6, 30 + 88 * 0.8)
    R3 = (136 - 88 * 0.8, 140 - 88 * 0.6)
    R4 = (26 + 88 * 0.6, 140 - 88 * 0.8)
    # Right: isosceles △ABC, BC=600 -> 132px, AB=AC=500 -> 110px, height AD=400 -> 88px
    B, C, A = (192, 142), (324, 142), (258, 54)
    # Foot H of C on AB: AB=(66,-88), unit=(0.6,-0.8), BC=(132,0), proj of BC onto BA=(-0.6,0.8) = 79.2 ->
    # AH = 500 - 360? Wait BH = BC * cosB = 600 * (3/5) = 360 -> 79.2px along BA from B -> H=(192+79.2*0.6, 142-79.2*0.8)=(239.5, 78.6)
    H = (239.5, 78.6)
    parts = [
        f'<rect x="26" y="30" width="110" height="110" fill="#dbeafe" fill-opacity="0.45" stroke="#17261f" stroke-width="1.8"/>',
        f'<polygon points="{R1[0]:.1f},{R1[1]:.1f} {R2[0]:.1f},{R2[1]:.1f} {R3[0]:.1f},{R3[1]:.1f} {R4[0]:.1f},{R4[1]:.1f}" fill="#fef3c7" stroke="#d97706" stroke-width="1.4"/>',
        _seg(*P1, *R1, "#17261f", 1.4), _seg(*P2, *R2, "#17261f", 1.4),
        _seg(*P3, *R3, "#17261f", 1.4), _seg(*P4, *R4, "#17261f", 1.4),
        _txt(81, 22, "c", "#17261f", 11, True),
        _txt(55, 62, "b", "#2563eb", 10.5, True),
        _txt(116, 62, "a", "#dc2626", 10.5, True),
        _txt(81, 162, "图 1 · 赵爽弦图", "#475569", 10.5),
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*C, *H, "#dc2626", 1.8),
        _ra(H[0], H[1], B[0], B[1], C[0], C[1], 7.5, "#dc2626"),
        _dot(*A, "A", 0, -9), _dot(*B, "B", -10, 4), _dot(*C, "C", 10, 4), _dot(*H, "H", -10, -2, "#dc2626"),
        _txt(214, 114, "500", "#17261f", 10),
        _txt(302, 94, "500", "#17261f", 10),
        _txt(258, 156, "600", "#17261f", 10),
        _txt(258, 174, "图 2 · 绿地最短路 CH", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 188)


def _svg_m14_1() -> str:
    # Rect OABC: O(0,0), A(8,0), C(0,6), B(8,6); E(2,6), F(8,1.5) on y=12/x; P(5,0)
    ox, oy, sx, sy = 50, 172, 28, 22
    def pt(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sx, oy - y * sy)
    O, A, B, C = pt(0, 0), pt(8, 0), pt(8, 6), pt(0, 6)
    E, F, P = pt(2, 6), pt(8, 1.5), pt(5, 0)
    curve = " ".join(f"{pt(x, 12/x)[0]:.1f},{pt(x, 12/x)[1]:.1f}" for x in [1.75 + i*0.25 for i in range(30)])
    parts = [
        _seg(24, oy, 316, oy, "#64748b", 1.3),
        _seg(ox, 16, ox, 192, "#64748b", 1.3),
        f'<rect x="{C[0]}" y="{C[1]}" width="{A[0]-O[0]}" height="{O[1]-C[1]}" fill="#f8fafc" stroke="#17261f" stroke-width="1.6"/>',
        f'<polygon points="{O[0]},{O[1]} {E[0]},{E[1]} {F[0]},{F[1]}" fill="#dcfce7" fill-opacity="0.65" stroke="#1f6f54" stroke-width="1.6"/>',
        f'<polyline points="{curve}" fill="none" stroke="#2563eb" stroke-width="2"/>',
        _seg(*E, *P, "#dc2626", 1.3, "4,3"),
        _seg(*F, *P, "#dc2626", 1.3, "4,3"),
        _dot(*O, "O", -10, 12), _dot(*A, "A(8,0)", 18, 13), _dot(*B, "B(8,6)", 22, -4), _dot(*C, "C(0,6)", -22, 4),
        _dot(*E, "E", 0, -9, "#1f6f54"), _dot(*F, "F", 10, 3, "#1f6f54"), _dot(*P, "P", 0, 14, "#dc2626"),
        _txt(296, 124, "y=k/x", "#2563eb", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m14_2() -> str:
    # Rt△ABC, ∠C=90°, AC=6, BC=3, CD bisects ∠C hitting AB at D(2,2), P on AC
    C, A, B = (72, 162), (264, 162), (72, 66)  # 32px/unit: AC=192, BC=96
    D, P = (72 + 64, 162 - 64), (72 + 64, 162)
    parts = [
        f'<polygon points="{C[0]},{C[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#1f6f54", 1.7),
        _seg(*D, *P, "#dc2626", 1.6, "4,3"),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _dot(*C, "C", -11, 5), _dot(*A, "A", 11, 5), _dot(*B, "B", -11, 2),
        _dot(*D, "D", 9, -6, "#1f6f54"), _dot(*P, "P(动点)", 4, 15, "#dc2626"),
        _txt(50, 118, "BC=3", "#17261f", 11, True),
        _txt(196, 178, "AC = 6", "#17261f", 11, True),
    ]
    return _svg("".join(parts))


def _svg_m11_0() -> str:
    # Quad ABCD: ∠BAD=90°, AB=160, AD=120 -> BD=200; BC=100, CD=100√3 -> ∠BCD=90°; M=mid(BD)
    # Scale 0.85px/m -> BD=170: B=(80,104), D=(250,104), M=(165,104), R=85
    # A above: x = 80 + 136*(160/200)=188.8, y = 104 - 136*(120/200)=22.4
    # C below: BC=85, ∠CBD=60° -> x = 80 + 85*0.5=122.5, y = 104 + 85*√3/2=177.6
    B, D, M = (80, 104), (250, 104), (165, 104)
    A, C = (188.8, 22.4), (122.5, 177.6)
    parts = [
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]},{B[1]} {C[0]:.1f},{C[1]:.1f} {D[0]},{D[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*B, *D, "#1f6f54", 1.6, "4,3"),
        _seg(*M, *A, "#dc2626", 1.3, "3,3"),
        _seg(*M, *C, "#dc2626", 1.3, "3,3"),
        _ra(A[0], A[1], B[0], B[1], D[0], D[1], 8.0),
        _dot(*A, "A", 4, -8), _dot(*B, "B", -12, 4), _dot(*C, "C", -4, 15), _dot(*D, "D", 12, 4),
        _dot(*M, "M", 12, 13, "#dc2626"),
        _txt(122, 54, "160", "#17261f", 10.5, True),
        _txt(232, 58, "120", "#17261f", 10.5, True),
        _txt(86, 152, "100", "#2563eb", 10.5, True),
        _rad(212, 154, "3", prefix="100", color="#2563eb", size=10.5),
    ]
    return _svg("".join(parts))


def _svg_m11_1() -> str:
    # Rt△ABC, ∠ACB=90°, CD median, CE altitude, AE:ED=1:2 -> AB=6: A=(50,158), B=(290,158), D=(170,158), E=(90,158)
    # CE = √(AE*EB) = √(40*200) = 89.4 -> C=(90, 68.6)
    A, B, D, E, C = (50, 158), (290, 158), (170, 158), (90, 158), (90, 68.6)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]:.1f}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#1f6f54", 1.8),
        _seg(*C, *E, "#dc2626", 1.6),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0),
        _ra(E[0], E[1], C[0], C[1], B[0], B[1], 7.5, "#dc2626"),
        _dot(*A, "A", -10, 5), _dot(*B, "B", 10, 5), _dot(*C, "C", 0, -10),
        _dot(*E, "E", 0, 15, "#dc2626"), _dot(*D, "D", 0, 15, "#1f6f54"),
        _txt(170, 192, "CD 为斜边中线，CE ⊥ AB，S△ACE : S△ECD = 1 : 2", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m11_2() -> str:
    # Rt△ABC, ∠C=90°, CD⊥AB, ∠BCD=25° (so ∠B=65°, ∠A=25°), E=mid(AC)
    # Hypotenuse AB horizontal: A=(48,158), B=(288,158), R=120, center=(168,158)
    # ∠A=25° => ∠COB=50° => C=(168+120*cos50°, 158-120*sin50°)=(245.1, 66.1)
    A, B = (48, 158), (288, 158)
    C = (245.1, 66.1)
    D = (C[0], 158)
    E = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]:.1f},{C[1]:.1f}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#2563eb", 1.6),
        _seg(*D, *E, "#dc2626", 1.7),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0),
        _ra(D[0], D[1], C[0], C[1], A[0], A[1], 7.5, "#2563eb"),
        _dot(*A, "A", -10, 5), _dot(*B, "B", 10, 5), _dot(*C, "C", 4, -9),
        _dot(*D, "D", 0, 15, "#2563eb"), _dot(*E, "E", -8, -8, "#dc2626"),
        _txt(259, 108, "25°", "#2563eb", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m06_2() -> str:
    # Rt△ABC, ∠C=90°, AB=10, BC=6, AC=8, P moves A→C→B→A
    C, A, B = (82, 162), (242, 162), (82, 42)
    P = (178, 162)
    parts = [
        f'<polygon points="{C[0]},{C[1]} {A[0]},{A[1]} {B[0]},{B[1]}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _ra(C[0], C[1], A[0], A[1], B[0], B[1]),
        _dot(*C, "C", -11, 5), _dot(*A, "A", 11, 5), _dot(*B, "B", -11, 2),
        _dot(*P, "P", 0, -10, "#dc2626", 3.6),
        _txt(62, 104, "BC=6", "#1f6f54", 11, True),
        _txt(178, 92, "AB = 10", "#2563eb", 11, True),
        _txt(162, 184, "动点 P 从 A 出发沿 A → C → B → A（速度 1/秒）", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m16_0() -> str:
    # Two side-by-side squares ABCD (a=105) and DEFG (b=65) on line AE
    A, D, E = (65, 164), (170, 164), (235, 164)
    B, C = (65, 59), (170, 59)
    F, G = (235, 99), (170, 99)
    P = (65 + 65, 164)  # AP = b = 65 -> exact!
    parts = [
        f'<rect x="65" y="59" width="105" height="105" fill="#eef6f2" stroke="#17261f" stroke-width="1.8"/>',
        f'<rect x="170" y="99" width="65" height="65" fill="#dbeafe" fill-opacity="0.55" stroke="#17261f" stroke-width="1.8"/>',
        _seg(*B, *P, "#dc2626", 1.7, "4,3"),
        _seg(*F, *P, "#dc2626", 1.7, "4,3"),
        _ra(P[0], P[1], B[0], B[1], F[0], F[1], 8.0, "#dc2626"),
        _dot(*A, "A", -8, 14), _dot(*D, "D", 0, 15), _dot(*E, "E", 8, 14),
        _dot(*B, "B", -10, -4), _dot(*C, "C", 4, -8), _dot(*F, "F", 10, -4), _dot(*G, "G", -9, -4),
        _dot(*P, "P", 0, 15, "#dc2626"),
        _txt(52, 115, "a", "#1f6f54", 11.5, True),
        _txt(247, 134, "b", "#2563eb", 11.5, True),
    ]
    return _svg("".join(parts))


def _svg_m16_1() -> str:
    # △ABC with ∠B=30°, BC=4 (190px), M=mid(BC), perpendicular bisector hits AB at P
    B, C = (60, 162), (250, 162)
    M = (155, 162)
    # Ray BA at 30°: P = (155, 162 - 95/√3) = (155, 107.2); A further along ray at x=215: y = 162 - 155/√3 = 72.5
    P = (155, 107.2)
    A = (218, 70.8)
    parts = [
        f'<polygon points="{B[0]},{B[1]} {C[0]},{C[1]} {A[0]},{A[1]:.1f}" fill="#eef6f2" fill-opacity="0.5" stroke="#17261f" stroke-width="1.9"/>',
        _seg(M[0], 45, M[0], 176, "#2563eb", 1.4, "4,3"),
        _seg(*P, *C, "#dc2626", 1.6),
        _ra(M[0], M[1], P[0], P[1], C[0], C[1], 7.5, "#2563eb"),
        _dot(*B, "B", -11, 5), _dot(*C, "C", 11, 5), _dot(*A, "A", 4, -9),
        _dot(*M, "M", -10, 14, "#2563eb"), _dot(*P, "P", -10, -6, "#dc2626"),
        _txt(96, 154, "30°", "#1f6f54", 11, True),
        _txt(155, 186, "BC = 4，PB = PC", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m16_2() -> str:
    # Trajectory of centers P of circles of radius 6 passing through fixed O
    O = (170, 102)
    R = 46
    P1 = (170 + R, 102)
    P2 = (170 - R * 0.7, 102 - R * 0.714)
    parts = [
        f'<circle cx="{P1[0]:.1f}" cy="{P1[1]:.1f}" r="{R}" fill="none" stroke="#93c5fd" stroke-width="1.4"/>',
        f'<circle cx="{P2[0]:.1f}" cy="{P2[1]:.1f}" r="{R}" fill="none" stroke="#93c5fd" stroke-width="1.4"/>',
        f'<circle cx="{O[0]}" cy="{O[1]}" r="{R}" fill="none" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5,4"/>',
        _seg(*O, *P1, "#1f6f54", 1.5),
        _dot(*O, "O", -10, 13, "#17261f"),
        _dot(*P1, "P₁", 12, 4, "#dc2626"),
        _dot(*P2, "P₂", -10, -8, "#dc2626"),
        _txt(193, 95, "r=6", "#1f6f54", 10.5, True),
        _txt(170, 192, "所有过定点 O 且半径为 6 的圆，其圆心 P 满足 PO = 6", "#475569", 10.5),
    ]
    return _svg("".join(parts))


def _svg_m17_0() -> str:
    # Angle bisector + opposite supplementary angles: C on bisector of ∠MAN
    A = (46, 104)
    th = math.radians(27)
    c, s = math.cos(th), math.sin(th)
    M_end = (A[0] + 245 * c, A[1] - 245 * s)
    N_end = (A[0] + 245 * c, A[1] + 245 * s)
    AE = 152.0
    E = (A[0] + AE * c, A[1] - AE * s)
    F = (A[0] + AE * c, A[1] + AE * s)
    C = (A[0] + AE / c, A[1])
    # B beyond E (Case 1: E on AB), D before F so BE=DF=38 -> BC=DC!
    B = (A[0] + (AE + 38) * c, A[1] - (AE + 38) * s)
    D = (A[0] + (AE - 38) * c, A[1] + (AE - 38) * s)
    parts = [
        _seg(*A, *M_end, "#17261f", 1.6),
        _seg(*A, *N_end, "#17261f", 1.6),
        _seg(*A, *C, "#1f6f54", 1.5, "4,3"),
        _seg(*B, *C, "#2563eb", 1.8),
        _seg(*D, *C, "#2563eb", 1.8),
        _seg(*C, *E, "#dc2626", 1.4, "3,3"),
        _seg(*C, *F, "#dc2626", 1.4, "3,3"),
        _ra(E[0], E[1], A[0], A[1], C[0], C[1], 7.0, "#dc2626"),
        _ra(F[0], F[1], A[0], A[1], C[0], C[1], 7.0, "#dc2626"),
        _dot(*A, "A", -11, 4),
        _dot(*B, "B", -4, -9),
        _dot(*D, "D", -8, 14),
        _dot(*C, "C", 11, 4, "#1f6f54"),
        _dot(*E, "E", -6, -9, "#dc2626"),
        _dot(*F, "F", 5, 14, "#dc2626"),
        _txt(M_end[0] + 6, M_end[1] + 2, "M", "#475569", 11, True),
        _txt(N_end[0] + 6, N_end[1] + 4, "N", "#475569", 11, True),
        _txt(262, 186, "∠ABC + ∠ADC = 180°", "#2563eb", 10.5, True),
    ]
    return _svg("".join(parts))


def _svg_m18_0() -> str:
    # Nested squares S1, S2, S3 showing side increment √b
    parts = [
        '<rect x="70" y="22" width="150" height="150" fill="#dbeafe" fill-opacity="0.45" stroke="#2563eb" stroke-width="1.6"/>',
        '<rect x="70" y="54" width="118" height="118" fill="#dcfce7" fill-opacity="0.55" stroke="#1f6f54" stroke-width="1.6"/>',
        '<rect x="70" y="86" width="86" height="86" fill="#fef3c7" fill-opacity="0.7" stroke="#d97706" stroke-width="1.7"/>',
        _txt(113, 134, "S₁", "#b45309", 12, True),
        _txt(171, 74, "S₂", "#1f6f54", 12, True),
        _txt(203, 42, "S₃", "#2563eb", 12, True),
        _txt(113, 186, "a", "#b45309", 11, True),
        _rad(171, 186, "b", prefix="+", color="#1f6f54", size=10.5),
        _rad(205, 186, "b", prefix="+", color="#2563eb", size=10.5),
        _rad(298, 96, "b", prefix="Sₙ=[a+(n−1)", suffix="]²", color="#475569", size=10.0),
    ]
    return _svg("".join(parts), 348, 198)


def _svg_m18_1() -> str:
    # Dual diagram: Fig 1 (B,D opposite sides of AC) + Fig 2 (B,D same side of AC)
    # Fig 1: center M1=(88,96), R=62: A1=(26,96), C1=(150,96)
    # ∠BAC=45° => ∠BM1A=90° => B1=(88, 34); ∠DAC=28° => ∠DM1A=124° => D1=(88+62*cos56°, 96+62*sin56°)=(122.7, 147.4)
    A1, C1, M1 = (26, 96), (150, 96), (88, 96)
    B1, D1 = (88, 34), (122.7, 147.4)
    N1 = ((B1[0]+D1[0])/2, (B1[1]+D1[1])/2)
    # Fig 2: center M2=(256,124), R=62: A2=(194,124), C2=(318,124)
    # B2 at α=22° => central angle from C is 44° => angle from +x is 44°? Wait ∠B2A2C2 = α => ∠B2M2C2 = 2α!
    # So B2=(256+62*cos44°, 124-62*sin44°)=(300.6, 80.9); D2 at β=55° => 2β=110° => D2=(256+62*cos110°, 124-62*sin110°)=(234.8, 65.7)
    A2, C2, M2 = (194, 124), (318, 124), (256, 124)
    B2, D2 = (300.6, 80.9), (234.8, 65.7)
    N2 = ((B2[0]+D2[0])/2, (B2[1]+D2[1])/2)
    parts = [
        f'<polygon points="{A1[0]},{A1[1]} {B1[0]},{B1[1]} {C1[0]},{C1[1]} {D1[0]:.1f},{D1[1]:.1f}" fill="#eef6f2" fill-opacity="0.45" stroke="#17261f" stroke-width="1.6"/>',
        _seg(*A1, *C1, "#17261f", 1.4), _seg(*B1, *D1, "#2563eb", 1.5),
        _seg(*M1, *B1, "#1f6f54", 1.2, "3,3"), _seg(*M1, *D1, "#1f6f54", 1.2, "3,3"),
        _seg(*M1, *N1, "#dc2626", 1.6),
        _dot(*A1, "A", -9, 4), _dot(*C1, "C", 9, 4), _dot(*B1, "B", 0, -8), _dot(*D1, "D", 4, 13),
        _dot(*M1, "M", -9, 12, "#1f6f54"), _dot(*N1, "N", 10, -2, "#dc2626"),
        _txt(88, 178, "图 1（B、D 在 AC 两侧）", "#475569", 10.5),
        _seg(*A2, *C2, "#17261f", 1.5),
        _seg(*A2, *B2, "#17261f", 1.5), _seg(*C2, *B2, "#17261f", 1.5),
        _seg(*A2, *D2, "#17261f", 1.5), _seg(*C2, *D2, "#17261f", 1.5),
        _seg(*B2, *D2, "#2563eb", 1.5),
        _seg(*M2, *B2, "#1f6f54", 1.2, "3,3"), _seg(*M2, *D2, "#1f6f54", 1.2, "3,3"),
        _seg(*M2, *N2, "#dc2626", 1.6),
        _dot(*A2, "A", -9, 4), _dot(*C2, "C", 9, 4), _dot(*B2, "B", 9, -4), _dot(*D2, "D", -5, -8),
        _dot(*M2, "M", 0, 14, "#1f6f54"), _dot(*N2, "N", 0, -9, "#dc2626"),
        _txt(256, 178, "图 2（B、D 在 AC 同侧）", "#475569", 10.5),
    ]
    return _svg("".join(parts), 348, 192)


def _svg_m18_2() -> str:
    # Rt△ABC, ∠ACB=90°, CD⊥AB, ∠B=2∠BCD
    A, B = (46, 158), (286, 158)
    C = (226, 54.1)  # exact 30-60-90
    D = (226, 158)
    parts = [
        f'<polygon points="{A[0]},{A[1]} {B[0]},{B[1]} {C[0]},{C[1]:.1f}" fill="#eef6f2" fill-opacity="0.55" stroke="#17261f" stroke-width="1.9"/>',
        _seg(*C, *D, "#2563eb", 1.7),
        _ra(C[0], C[1], A[0], A[1], B[0], B[1], 8.0),
        _ra(D[0], D[1], C[0], C[1], A[0], A[1], 7.5, "#2563eb"),
        _dot(*A, "A", -11, 5), _dot(*B, "B", 11, 5), _dot(*C, "C", 0, -10), _dot(*D, "D", 0, 15, "#2563eb"),
        _txt(262, 150, "∠B = 2∠BCD", "#1f6f54", 10.5, True),
    ]
    return _svg("".join(parts))


# ==============================================================================
# 17 模型 × 3 题 = 51 道题干与配图总表
# 顺序严格对应：[0]=精讲例题(solutions.demo), [1]=跟练1(solutions.prac[0]), [2]=跟练2(solutions.prac[1])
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
        },
    ],
    "M09": [
        {
            "stem": (
                "如图，在四边形 ABCD 中，[c1:∠ABC = ∠ADC = 90°]，[c2:点 M 是对角线 AC 的中点]，"
                "AC 与 BD 相交于点 O，[c3:过点 M 作 MN ⊥ BD 于点 N]。\n"
                "(1) 求证：点 N 是 BD 的中点；\n"
                "(2) 若 AC = 4 cm，∠ACB = 15°，且 OB = OM，求 BD 的长。"
            ),
            "svg": _svg_m09_0(),
        },
        {
            "stem": (
                "如图，在四边形 ABCD 中，[c1:∠ADC = 90°，AC = 26]，[c2:AB = 24，BC = 10，BD = 24]，"
                "[c3:点 E 是 AC 的中点，点 F 是 BD 的中点]，求线段 EF 的长。"
            ),
            "svg": _svg_m09_1(),
        },
        {
            "stem": (
                "我们把有一个内角为 30° 的直角三角形称为“30°型直角三角形”。如图，在 △ABC 中，[c1:AC = a，AB = √3a，BC = 2a]。\n"
                "(1) 判断 △ABC 是否为“30°型直角三角形”，并说明理由；\n"
                "(2) 请在图中画两条分割线，将 △ABC 分割成三个互不全等的“30°型直角三角形”，并写出这三个三角形的名称。"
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
    "M07": [
        {
            "stem": (
                "如图，在平面直角坐标系中，[c1:正比例函数 y = −2x 与反比例函数 y = k/x 的图像相交于第四象限内的点 P]，"
                "过点 P 作 [c2:PQ ⊥ x 轴于点 Q(2, 0)]。\n"
                "(1) 求反比例函数的解析式；\n"
                "(2) 若点 M 是反比例函数图像上一点，且 [c3:△MPQ 的面积为 6]，求点 M 的坐标。"
            ),
            "svg": _svg_m07_0(),
        },
        {
            "stem": (
                "如图，在平面直角坐标系中，[c1:正比例函数 y = (3/2)x 的图像与反比例函数 y = k/x 的图像在第一象限相交于点 A(a, 3)]。\n"
                "(1) 求点 A 的坐标及反比例函数的解析式；\n"
                "(2) 若点 P(m, n) 在该反比例函数的图像上，且 [c2:点 P 到 y 轴的距离小于 3]，求 n 的取值范围。"
            ),
            "svg": _svg_m07_1(),
        },
        {
            "stem": (
                "如图，在平面直角坐标系中，[c1:正比例函数 y = kx 的图像经过点 (2, 3) 和第一象限内的点 A(m, 6)]；"
                "过点 A 作 [c2:AB ∥ y 轴]，交反比例函数 y = k₂/x（x > 0）的图像于点 A 下方的点 B，且 [c3:△ABO 的面积为 10]。\n"
                "(1) 求正比例函数的解析式及 m 的值；\n"
                "(2) 求反比例函数的解析式。"
            ),
            "svg": _svg_m07_2(),
        },
    ],
    "M10": [
        {
            "stem": (
                "定义：如果一个一元二次方程的两个实数根之差的绝对值等于 1（即 |x₁ − x₂| = 1），那么称这个方程为“差根方程”。\n"
                "(1) 下列方程中，是“差根方程”的是 ______（填序号）：① x² − x = 0；② x² − 1 = 0；\n"
                "(2) 若关于 x 的一元二次方程 [c1:x² + 2ax = 0 是“差根方程”]，求实数 a 的值；\n"
                "(3) 如图，在 Rt△ABC 中，[c2:∠C = 90°，斜边 AB = √13]，若两直角边 AC、BC 的长恰好是某个二次项系数为 1 的一元二次“差根方程”的两个根，求这个一元二次方程。"
            ),
            "svg": _svg_m10_0(),
        },
        {
            "stem": (
                "已知正数 a、b、c（c > b）。\n"
                "(1) 若 [c1:a² + b² = c²]，求证：(b + c)/a = a/(c − b)；\n"
                "(2) 已知关于 x 的一元二次方程 [c2:ax² + bx + c = 0] 的两根之和为 (p − 1/p)/2、两根之积为 (p + 1/p)/2（其中 p ≠ 0，a、|b|、c 为正整数），求证：a、|b|、c 是一组勾股数。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "已知关于 x 的一元二次方程 [c1:(m − 1)x² − 2mx + 4 = 0（m ≠ 1）]。\n"
                "(1) 用含 m 的代数式表示该方程的两个实数根；\n"
                "(2) 若该方程有[c2:两个不相等的正整数根]，求整数 m 的值；\n"
                "(3) 在 (2) 的条件下，若 △ABC 的两边长 a、b 是方程 [c3:t² − (m + 1)t + (m − 1) = 0] 的两个实数根，第三边 c = 2√3，求 △ABC 的面积。"
            ),
            "svg": "",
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
                "如图，在等腰 Rt△ABC 中，[c1:∠ACB = 90°，AC = BC = c]，过直角顶点 C 作一条不穿过三角形内部的直线 l，"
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
                "定义：若一个一元二次方程有两个正实数根，且较大根是较小根的 n 倍（n 为正整数），则称该方程为“n 倍梅石花方程”。\n"
                "(1) 方程 [c1:2x² − 5x + 2 = 0] 是 ______ 倍“梅石花方程”；\n"
                "(2) 若关于 x 的方程 [c2:x² − bx + c = 0（b > 0，c > 0）] 是“n 倍梅石花方程”，求代数式 b²/(4c) 的最小值；\n"
                "(3) 若关于 y 的方程 [c3:−y² + 3y − 2 = m（m ≠ 0）] 有两个实数根 y₁、y₂，求证：(y₁ − 1)²/m = (y₂ − 2)/(y₁ − 2)。"
            ),
            "svg": "",
        },
        {
            "stem": (
                "如图，在平面直角坐标系中，[c1:矩形 OABC 的顶点 A(8, 0)、C(0, 6)、B(8, 6)]，点 E 在边 BC 上且 [c2:CE : BE = 1 : 3]。"
                "反比例函数 y = k/x（x > 0）的图像经过点 E，并与边 AB 交于点 F。\n"
                "(1) 求该反比例函数的解析式；\n"
                "(2) 连接 OE、OF、EF，求 △OEF 的面积；\n"
                "(3) 在 x 轴上是否存在点 P，使得 [c3:∠EPF = 90°]？若存在，求出点 P 的坐标；若不存在，请说明理由。"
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
                "如图，在 Rt△ABC 中，[c1:∠C = 90°，AB = 10，BC = 6]。"
                "动点 P 从点 A 出发，沿 A → C → B → A 的路径[c2:以每秒 1 个单位长度的速度]运动，设运动时间为 t 秒。\n"
                "(1) 当点 P 在直角边 AC 上运动，且 [c3:PA = PB] 时，求 t 的值；\n"
                "(2) 当点 P 运动到 ∠BAC 的平分线与边 BC 的交点 D 处时，求 t 的值。"
            ),
            "svg": _svg_m06_2(),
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
                "如图，在 △ABC 中，[c1:∠B = 30°，BC = 4]，若在边 AB 上找一点 P，使得 [c2:PB = PC]，求线段 PB 的长。"
            ),
            "svg": _svg_m16_1(),
        },
        {
            "stem": (
                "在平面内，[c1:经过定点 O 且半径为 6] 的所有圆的圆心 P 所组成的轨迹是 ______。"
            ),
            "svg": _svg_m16_2(),
        },
    ],
    "M17": [
        {
            "stem": (
                "探究“角平分线 + 对角互补”模型：已知 [c1:点 C 在 ∠MAN 的平分线上]，点 B 在射线 AM 上，点 D 在射线 AN 上，"
                "且 [c2:∠ABC + ∠ADC = 180°]，过点 C 作 CE ⊥ AM 于点 E。\n"
                "(1) 当点 E 在线段 AB 上时，求证：BC = DC；\n"
                "(2) 当点 E 在 AB 的延长线上时，求证：AD − AB = 2BE；\n"
                "(3) 拓展应用：在 △ABD 中，[c3:∠BAD = 60°]，∠A、∠B、∠D 的平分线交于点 O，延长 BO 交 AD 于点 F，延长 DO 交 AB 于点 E，若 FD = 2，BE = 1，求 DB 的长。"
            ),
            "svg": _svg_m17_0(),
        },
        {
            "stem": (
                "观察按一定规律排列的一列实数：[c1:1 − √2，√3 − √2，√3 − 2，√5 − 2，…]，则第 n 个数 a_n 为（  ）。\n"
                "A. (−1)^(n+1)(√(n+1) − √n)　　　　B. (−1)^n(√(n+1) − √n)\n"
                "C. √(n+1) − √n　　　　　　　　　　D. (−1)^n(√n − √(n−1))"
            ),
            "svg": "",
        },
        {
            "stem": (
                "判断下列关于幂与展开式的四个说法，其中正确的个数是（  ）。\n"
                "① (a + b)^n 展开式的各项系数之和为 2^(n+1)；\n"
                "② 99³ + 3×99² + 3×99 + 1 = 10⁶；\n"
                "③ 若 (a + 2)⁴ = 1，则 a 只能等于 −1；\n"
                "④ 若今天是星期一，则再过 6^2025 天是星期二。\n"
                "A. 1 个　　　　B. 2 个　　　　C. 3 个　　　　D. 4 个"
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
