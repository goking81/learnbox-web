# -*- coding: utf-8 -*-
"""补全数学 10 道几何/数轴/尺规母题 + 化学 C11 万能瓶例题的精确解析几何 SVG 配图。

统一采用上海八上期末印刷真卷风格（微暖融纸底色、精确几何坐标、规范直角符号与 Georgia 衬线字母）。
"""
from __future__ import annotations

import math
from typing import Dict, Tuple

SVG_HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 240" class="w-full max-w-[380px] h-auto block mx-auto" role="img">'
SVG_BG = '<rect width="380" height="240" rx="12" fill="#fbfdfb" stroke="#e4ece7"/>'


def _pt(x: float, y: float, label: str, dx: float = 0, dy: float = -10, color: str = "#17261f") -> str:
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.0" fill="{color}"/>'
        f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" font-size="13" font-weight="700" '
        f'fill="{color}" text-anchor="middle" font-family="Georgia, serif">{label}</text>'
    )


def _right_angle(px: float, py: float, u: Tuple[float, float], v: Tuple[float, float], sz: float = 10.0, color: str = "#1f6f54") -> str:
    """在顶点 (px, py) 处沿两个方向向量 u, v 绘制标准直角方框。"""
    def _norm(vec):
        d = math.hypot(vec[0], vec[1]) or 1.0
        return vec[0] / d * sz, vec[1] / d * sz

    ux, uy = _norm(u)
    vx, vy = _norm(v)
    p1 = (px + ux, py + uy)
    p2 = (px + ux + vx, py + uy + vy)
    p3 = (px + vx, py + vy)
    return f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}" fill="none" stroke="{color}" stroke-width="1.4"/>'


def _foot(p: Tuple[float, float], a: Tuple[float, float], b: Tuple[float, float]) -> Tuple[float, float]:
    """求点 p 到直线 ab 的精确垂足。"""
    abx, aby = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * abx + (p[1] - a[1]) * aby) / (abx * abx + aby * aby)
    return (a[0] + t * abx, a[1] + t * aby)


def _intersect(a: Tuple[float, float], b: Tuple[float, float], c: Tuple[float, float], d: Tuple[float, float]) -> Tuple[float, float]:
    """求直线 ab 与 cd 的精确交点。"""
    x1, y1 = a
    x2, y2 = b
    x3, y3 = c
    x4, y4 = d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def _svg_193_04() -> str:
    """Q_REC_193_04: 数轴上点 A(1)，AB⊥数轴且 AB=2，以 O 为圆心 OB 为半径画弧交正半轴于 C。"""
    y0 = 182.0
    u = 66.0
    ox = 92.0
    ax, ay = ox + u, y0
    bx, by = ax, y0 - 2 * u  # 182 - 132 = 50
    r = math.hypot(u, 2 * u)  # 66*sqrt(5) ≈ 147.58
    cx = ox + r  # ≈ 239.58 (介于 2 和 3 之间)
    ticks = []
    for k, lbl in [(-1, "-1"), (0, "0"), (1, "1"), (2, "2"), (3, "3")]:
        tx = ox + k * u
        ticks.append(f'<line x1="{tx:.1f}" y1="{y0-5:.1f}" x2="{tx:.1f}" y2="{y0+5:.1f}" stroke="#17261f" stroke-width="1.5"/>')
        ticks.append(f'<text x="{tx:.1f}" y="{y0+22:.1f}" font-size="12" fill="#475569" text-anchor="middle" font-family="system-ui, sans-serif">{lbl}</text>')
    parts = [
        SVG_HEAD, SVG_BG,
        # 数轴主线与右箭头
        f'<line x1="20" y1="{y0:.1f}" x2="352" y2="{y0:.1f}" stroke="#17261f" stroke-width="1.8"/>',
        f'<polygon points="356,{y0:.1f} 346,{y0-4.5:.1f} 346,{y0+4.5:.1f}" fill="#17261f"/>',
        "".join(ticks),
        # Rt△OAB 浅色填充与边
        f'<polygon points="{ox:.1f},{y0:.1f} {ax:.1f},{y0:.1f} {bx:.1f},{by:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="1.8" stroke-linejoin="round"/>',
        _right_angle(ax, ay, (-1, 0), (0, -1), 10.0, "#1f6f54"),
        # 以 O 为圆心、OB 为半径顺时针画弧交数轴于 C
        f'<path d="M {bx:.1f},{by:.1f} A {r:.2f},{r:.2f} 0 0 1 {cx:.1f},{y0:.1f}" fill="none" stroke="#2563eb" stroke-width="1.8" stroke-dasharray="5,3"/>',
        f'<text x="{ax+14:.1f}" y="{(ay+by)/2+4:.1f}" font-size="12" font-weight="700" fill="#1f6f54" text-anchor="start" font-family="system-ui, sans-serif">2</text>',
        _pt(ox, y0, "O", -9, -9),
        _pt(ax, ay, "A", 11, -8),
        _pt(bx, by, "B", 2, -10),
        _pt(cx, y0, "C", 11, -10, "#2563eb"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_221_04() -> str:
    """Q_REC_221_04: △ABC 中 BD⊥AC 于 D，CE⊥AB 于 E，M 是 BC 中点，N 是 DE 中点，求证 MN⊥DE。"""
    A = (165.0, 32.0)
    B = (54.0, 204.0)
    C = (326.0, 204.0)
    D = _foot(B, A, C)
    E = _foot(C, A, B)
    M = ((B[0] + C[0]) / 2, (B[1] + C[1]) / 2)
    N = ((D[0] + E[0]) / 2, (D[1] + E[1]) / 2)
    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="2.0" stroke-linejoin="round"/>',
        # 高 BD、CE 与线段 DE
        f'<line x1="{B[0]:.1f}" y1="{B[1]:.1f}" x2="{D[0]:.1f}" y2="{D[1]:.1f}" stroke="#17261f" stroke-width="1.5"/>',
        f'<line x1="{C[0]:.1f}" y1="{C[1]:.1f}" x2="{E[0]:.1f}" y2="{E[1]:.1f}" stroke="#17261f" stroke-width="1.5"/>',
        f'<line x1="{D[0]:.1f}" y1="{D[1]:.1f}" x2="{E[0]:.1f}" y2="{E[1]:.1f}" stroke="#1f6f54" stroke-width="1.8"/>',
        # 中点连线 MN
        f'<line x1="{M[0]:.1f}" y1="{M[1]:.1f}" x2="{N[0]:.1f}" y2="{N[1]:.1f}" stroke="#2563eb" stroke-width="1.8" stroke-dasharray="5,3"/>',
        _right_angle(D[0], D[1], (B[0] - D[0], B[1] - D[1]), (C[0] - D[0], C[1] - D[1]), 9.5, "#1f6f54"),
        _right_angle(E[0], E[1], (C[0] - E[0], C[1] - E[1]), (B[0] - E[0], B[1] - E[1]), 9.5, "#1f6f54"),
        _pt(A[0], A[1], "A", 0, -9),
        _pt(B[0], B[1], "B", -12, 14),
        _pt(C[0], C[1], "C", 12, 14),
        _pt(D[0], D[1], "D", 13, -3),
        _pt(E[0], E[1], "E", -13, -3),
        _pt(M[0], M[1], "M", 0, 17, "#2563eb"),
        _pt(N[0], N[1], "N", 0, -9, "#2563eb"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_225_03() -> str:
    """Q_REC_225_03: 三条公路两两相交围成一个三角形区域，内部建快递驿站到三条公路距离相等。"""
    A = (182.0, 56.0)
    B = (92.0, 188.0)
    C = (298.0, 180.0)

    def _ext_line(p1, p2, ext=38.0):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        d = math.hypot(dx, dy)
        ux, uy = dx / d * ext, dy / d * ext
        return (p1[0] - ux, p1[1] - uy, p2[0] + ux, p2[1] + uy)

    # 内心坐标
    la = math.hypot(B[0] - C[0], B[1] - C[1])
    lb = math.hypot(A[0] - C[0], A[1] - C[1])
    lc = math.hypot(A[0] - B[0], A[1] - B[1])
    ix = (la * A[0] + lb * B[0] + lc * C[0]) / (la + lb + lc)
    iy = (la * A[1] + lb * B[1] + lc * C[1]) / (la + lb + lc)
    I = (ix, iy)
    f1 = _foot(I, B, C)
    f2 = _foot(I, A, C)
    f3 = _foot(I, A, B)

    roads = []
    for p1, p2 in [(A, B), (B, C), (C, A)]:
        x1, y1, x2, y2 = _ext_line(p1, p2, 36.0)
        roads.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#cbd5e1" stroke-width="7" stroke-linecap="round"/>')
        roads.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#334155" stroke-width="1.8" stroke-linecap="round"/>')

    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f}" fill="#edf7f2" stroke="none"/>',
        "".join(roads),
        # 到三条公路的等距虚线示意
        f'<line x1="{ix:.1f}" y1="{iy:.1f}" x2="{f1[0]:.1f}" y2="{f1[1]:.1f}" stroke="#1f6f54" stroke-width="1.3" stroke-dasharray="4,3"/>',
        f'<line x1="{ix:.1f}" y1="{iy:.1f}" x2="{f2[0]:.1f}" y2="{f2[1]:.1f}" stroke="#1f6f54" stroke-width="1.3" stroke-dasharray="4,3"/>',
        f'<line x1="{ix:.1f}" y1="{iy:.1f}" x2="{f3[0]:.1f}" y2="{f3[1]:.1f}" stroke="#1f6f54" stroke-width="1.3" stroke-dasharray="4,3"/>',
        _right_angle(f1[0], f1[1], (ix - f1[0], iy - f1[1]), (C[0] - f1[0], C[1] - f1[1]), 7.5, "#1f6f54"),
        _right_angle(f2[0], f2[1], (ix - f2[0], iy - f2[1]), (A[0] - f2[0], A[1] - f2[1]), 7.5, "#1f6f54"),
        _right_angle(f3[0], f3[1], (ix - f3[0], iy - f3[1]), (B[0] - f3[0], B[1] - f3[1]), 7.5, "#1f6f54"),
        f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="4.5" fill="#dc2626"/>',
        f'<text x="{ix+28:.1f}" y="{iy+4:.1f}" font-size="11" font-weight="700" fill="#b91c1c" text-anchor="middle" font-family="system-ui, sans-serif">驿站 P</text>',
        f'<text x="108" y="92" font-size="11" fill="#475569" text-anchor="middle" font-family="system-ui, sans-serif">公路 l₁</text>',
        f'<text x="275" y="95" font-size="11" fill="#475569" text-anchor="middle" font-family="system-ui, sans-serif">公路 l₂</text>',
        f'<text x="200" y="212" font-size="11" fill="#475569" text-anchor="middle" font-family="system-ui, sans-serif">公路 l₃</text>',
        "</svg>",
    ]
    return "".join(parts)


def _svg_225_04() -> str:
    """Q_REC_225_04: △ABC 三条内角平分线交于点 I，I 到边 AB 距离为 3，周长 20。"""
    A = (58.0, 198.0)
    B = (324.0, 198.0)
    C = (162.0, 38.0)
    la = math.hypot(B[0] - C[0], B[1] - C[1])
    lb = math.hypot(A[0] - C[0], A[1] - C[1])
    lc = math.hypot(A[0] - B[0], A[1] - B[1])
    I = ((la * A[0] + lb * B[0] + lc * C[0]) / (la + lb + lc), (la * A[1] + lb * B[1] + lc * C[1]) / (la + lb + lc))
    D = (I[0], 198.0)
    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="2.0" stroke-linejoin="round"/>',
        f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{I[0]:.1f}" y2="{I[1]:.1f}" stroke="#1f6f54" stroke-width="1.5"/>',
        f'<line x1="{B[0]:.1f}" y1="{B[1]:.1f}" x2="{I[0]:.1f}" y2="{I[1]:.1f}" stroke="#1f6f54" stroke-width="1.5"/>',
        f'<line x1="{C[0]:.1f}" y1="{C[1]:.1f}" x2="{I[0]:.1f}" y2="{I[1]:.1f}" stroke="#1f6f54" stroke-width="1.5"/>',
        # I 到 AB 垂线段（标 3）
        f'<line x1="{I[0]:.1f}" y1="{I[1]:.1f}" x2="{D[0]:.1f}" y2="{D[1]:.1f}" stroke="#2563eb" stroke-width="1.8" stroke-dasharray="5,3"/>',
        _right_angle(D[0], D[1], (0, -1), (1, 0), 9.5, "#2563eb"),
        f'<text x="{I[0]+14:.1f}" y="{(I[1]+D[1])/2+4:.1f}" font-size="12" font-weight="700" fill="#2563eb" text-anchor="start" font-family="system-ui, sans-serif">3</text>',
        _pt(A[0], A[1], "A", -12, 14),
        _pt(B[0], B[1], "B", 12, 14),
        _pt(C[0], C[1], "C", 0, -10),
        _pt(I[0], I[1], "I", 12, -8, "#1f6f54"),
        _pt(D[0], D[1], "D", 0, 17, "#2563eb"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_225_06() -> str:
    """Q_REC_225_06: △ABC 中 ∠B = 2∠C，AD 平分 ∠BAC 交 BC 于点 D。"""
    # 精确满足 ∠C = 32°, ∠B = 64°, ∠A = 84°
    B = (62.0, 198.0)
    C = (328.0, 198.0)
    ang_b = math.radians(64.0)
    ang_c = math.radians(32.0)
    bc = C[0] - B[0]
    ab = bc * math.sin(ang_c) / math.sin(ang_b + ang_c)
    A = (B[0] + ab * math.cos(ang_b), B[1] - ab * math.sin(ang_b))
    ac = math.hypot(A[0] - C[0], A[1] - C[1])
    # 角平分线定理 BD / DC = AB / AC
    t = ab / (ab + ac)
    D = (B[0] + t * (C[0] - B[0]), B[1])
    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="2.0" stroke-linejoin="round"/>',
        f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{D[0]:.1f}" y2="{D[1]:.1f}" stroke="#1f6f54" stroke-width="1.8"/>',
        # 角平分线等角小弧标注（1 与 2）
        f'<text x="{A[0]-10:.1f}" y="{A[1]+34:.1f}" font-size="11" font-weight="700" fill="#1f6f54" text-anchor="middle" font-family="system-ui, sans-serif">1</text>',
        f'<text x="{A[0]+14:.1f}" y="{A[1]+34:.1f}" font-size="11" font-weight="700" fill="#1f6f54" text-anchor="middle" font-family="system-ui, sans-serif">2</text>',
        f'<text x="{B[0]+34:.1f}" y="{B[1]-12:.1f}" font-size="11" fill="#b91c1c" text-anchor="middle" font-family="system-ui, sans-serif">2∠C</text>',
        _pt(A[0], A[1], "A", 0, -10),
        _pt(B[0], B[1], "B", -12, 14),
        _pt(C[0], C[1], "C", 12, 14),
        _pt(D[0], D[1], "D", 0, 18, "#1f6f54"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_226_04() -> str:
    """Q_REC_226_04: A, E, F, C 共线，AE = CF，DE ⊥ AC，BF ⊥ AC，AB = CD，连 BE、DF、BD。"""
    y = 120.0
    A = (40.0, y)
    E = (116.0, y)
    F = (264.0, y)
    C = (340.0, y)
    D = (116.0, 34.0)
    B = (264.0, 206.0)
    parts = [
        SVG_HEAD, SVG_BG,
        # 中心主线 AC
        f'<line x1="{A[0]:.1f}" y1="{y:.1f}" x2="{C[0]:.1f}" y2="{y:.1f}" stroke="#17261f" stroke-width="2.0"/>',
        # 外框全等直角三角形 △AFB 与 △CED
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {F[0]:.1f},{F[1]:.1f} {B[0]:.1f},{B[1]:.1f}" fill="#f0f7f4" fill-opacity="0.7" stroke="#17261f" stroke-width="1.8" stroke-linejoin="round"/>',
        f'<polygon points="{C[0]:.1f},{C[1]:.1f} {E[0]:.1f},{E[1]:.1f} {D[0]:.1f},{D[1]:.1f}" fill="#f0f7f4" fill-opacity="0.7" stroke="#17261f" stroke-width="1.8" stroke-linejoin="round"/>',
        # 连线 BE、DF、BD
        f'<line x1="{B[0]:.1f}" y1="{B[1]:.1f}" x2="{E[0]:.1f}" y2="{E[1]:.1f}" stroke="#1f6f54" stroke-width="1.6"/>',
        f'<line x1="{D[0]:.1f}" y1="{D[1]:.1f}" x2="{F[0]:.1f}" y2="{F[1]:.1f}" stroke="#1f6f54" stroke-width="1.6"/>',
        f'<line x1="{B[0]:.1f}" y1="{B[1]:.1f}" x2="{D[0]:.1f}" y2="{D[1]:.1f}" stroke="#2563eb" stroke-width="1.6" stroke-dasharray="5,3"/>',
        _right_angle(E[0], E[1], (1, 0), (0, -1), 9.5, "#1f6f54"),
        _right_angle(F[0], F[1], (-1, 0), (0, 1), 9.5, "#1f6f54"),
        _pt(A[0], A[1], "A", -12, 4),
        _pt(C[0], C[1], "C", 13, 4),
        _pt(E[0], E[1], "E", -11, 16),
        _pt(F[0], F[1], "F", 11, -9),
        _pt(D[0], D[1], "D", 0, -10),
        _pt(B[0], B[1], "B", 0, 18),
        "</svg>",
    ]
    return "".join(parts)


def _svg_226_05() -> str:
    """Q_REC_226_05: ∠C=90°, AC=6, BC=8, AB=10, 射线 AX⊥AC, P 在 AC 上, Q 在 AX 上运动。"""
    # 比例 1 单位 = 19px
    A = (118.0, 202.0)
    C = (232.0, 202.0)  # AC = 114 (6)
    B = (232.0, 50.0)   # BC = 152 (8)
    P = (196.0, 202.0)
    Q = (118.0, 92.0)
    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {C[0]:.1f},{C[1]:.1f} {B[0]:.1f},{B[1]:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="2.0" stroke-linejoin="round"/>',
        # 过点 A 垂直于 AC 的射线 AX
        f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{A[0]:.1f}" y2="24" stroke="#17261f" stroke-width="1.8"/>',
        f'<polygon points="{A[0]:.1f},19 {A[0]-4.2:.1f},29 {A[0]+4.2:.1f},29" fill="#17261f"/>',
        # 动线段 PQ
        f'<line x1="{P[0]:.1f}" y1="{P[1]:.1f}" x2="{Q[0]:.1f}" y2="{Q[1]:.1f}" stroke="#2563eb" stroke-width="1.9" stroke-dasharray="5,3"/>',
        _right_angle(C[0], C[1], (-1, 0), (0, -1), 10.0, "#1f6f54"),
        _right_angle(A[0], A[1], (1, 0), (0, -1), 10.0, "#1f6f54"),
        f'<text x="{(A[0]+C[0])/2:.1f}" y="232" font-size="11.5" font-weight="700" fill="#1f6f54" text-anchor="middle" font-family="system-ui, sans-serif">AC = 6</text>',
        f'<text x="{C[0]+14:.1f}" y="{(C[1]+B[1])/2+4:.1f}" font-size="11.5" font-weight="700" fill="#1f6f54" text-anchor="start" font-family="system-ui, sans-serif">8</text>',
        f'<text x="{(A[0]+B[0])/2+14:.1f}" y="{(A[1]+B[1])/2+4:.1f}" font-size="11.5" font-weight="700" fill="#475569" text-anchor="start" font-family="system-ui, sans-serif">10</text>',
        f'<text x="{A[0]-14:.1f}" y="30" font-size="13" font-weight="700" fill="#17261f" text-anchor="middle" font-family="Georgia, serif">X</text>',
        _pt(A[0], A[1], "A", -12, 14),
        _pt(C[0], C[1], "C", 12, 14),
        _pt(B[0], B[1], "B", 12, -4),
        _pt(P[0], P[1], "P", 0, -9, "#2563eb"),
        _pt(Q[0], Q[1], "Q", -13, 4, "#2563eb"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_228_05() -> str:
    """Q_REC_228_05: 点 C 在线段 AB 上，同侧作等边 △ACD 和等边 △BCE，连 AE、BD 交于点 P。"""
    y0 = 204.0
    A = (48.0, y0)
    C = (206.0, y0)
    B = (330.0, y0)
    ac = C[0] - A[0]
    bc = B[0] - C[0]
    D = (A[0] + ac / 2.0, y0 - ac * math.sqrt(3) / 2.0)
    E = (C[0] + bc / 2.0, y0 - bc * math.sqrt(3) / 2.0)
    P = _intersect(A, E, B, D)
    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {C[0]:.1f},{C[1]:.1f} {D[0]:.1f},{D[1]:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="1.9" stroke-linejoin="round"/>',
        f'<polygon points="{C[0]:.1f},{C[1]:.1f} {B[0]:.1f},{B[1]:.1f} {E[0]:.1f},{E[1]:.1f}" fill="#eef5ff" stroke="#17261f" stroke-width="1.9" stroke-linejoin="round"/>',
        f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{E[0]:.1f}" y2="{E[1]:.1f}" stroke="#1f6f54" stroke-width="1.8"/>',
        f'<line x1="{B[0]:.1f}" y1="{B[1]:.1f}" x2="{D[0]:.1f}" y2="{D[1]:.1f}" stroke="#2563eb" stroke-width="1.8"/>',
        _pt(A[0], A[1], "A", -11, 14),
        _pt(C[0], C[1], "C", 0, 17),
        _pt(B[0], B[1], "B", 11, 14),
        _pt(D[0], D[1], "D", 0, -10),
        _pt(E[0], E[1], "E", 10, -8),
        _pt(P[0], P[1], "P", 2, -11, "#b91c1c"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_229_04() -> str:
    """Q_REC_229_04: 尺规作 BC 垂直平分线 MN 交 AB 于点 D，连结 CD。"""
    B = (62.0, 176.0)
    C = (312.0, 176.0)
    A = (138.0, 34.0)
    mx = (B[0] + C[0]) / 2.0  # 187.0
    # 弧交点 M(187, 176 - dy), N(187, 176 + dy)
    dy = 52.0
    M = (mx, B[1] - dy)
    N = (mx, B[1] + dy)
    # 直线 x = mx 与 AB 的交点 D（在 A 与 B 之间？检查 A=(138,34), B=(62,176) x 都在 mx 左边，故让 A 在右侧 (242, 34) 使直线 x=187 交 AB 于 D！）
    A = (242.0, 34.0)
    t = (mx - B[0]) / (A[0] - B[0])
    D = (mx, B[1] + t * (A[1] - B[1]))
    R = math.hypot(mx - B[0], dy)  # ≈ 135.4

    # 画两条相交的小圆弧段（围绕 M 与 N）
    def _arc_around(cx, cy, r, ang_center_deg, span_deg=18.0):
        a1 = math.radians(ang_center_deg - span_deg)
        a2 = math.radians(ang_center_deg + span_deg)
        p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        p2 = (cx + r * math.cos(a2), cy + r * math.sin(a2))
        return f'<path d="M {p1[0]:.1f},{p1[1]:.1f} A {r:.1f},{r:.1f} 0 0 1 {p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke="#64748b" stroke-width="1.2" stroke-dasharray="3,2"/>'

    ang_bm = math.degrees(math.atan2(M[1] - B[1], M[0] - B[0]))
    ang_bn = math.degrees(math.atan2(N[1] - B[1], N[0] - B[0]))
    ang_cm = math.degrees(math.atan2(M[1] - C[1], M[0] - C[0]))
    ang_cn = math.degrees(math.atan2(N[1] - C[1], N[0] - C[0]))

    parts = [
        SVG_HEAD, SVG_BG,
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {C[0]:.1f},{C[1]:.1f}" fill="#f0f7f4" stroke="#17261f" stroke-width="2.0" stroke-linejoin="round"/>',
        _arc_around(B[0], B[1], R, ang_bm),
        _arc_around(B[0], B[1], R, ang_bn),
        _arc_around(C[0], C[1], R, ang_cm),
        _arc_around(C[0], C[1], R, ang_cn),
        # 直线 MN
        f'<line x1="{mx:.1f}" y1="22" x2="{mx:.1f}" y2="234" stroke="#2563eb" stroke-width="1.6" stroke-dasharray="6,3"/>',
        # 连结 CD
        f'<line x1="{C[0]:.1f}" y1="{C[1]:.1f}" x2="{D[0]:.1f}" y2="{D[1]:.1f}" stroke="#1f6f54" stroke-width="1.8"/>',
        _right_angle(mx, B[1], (1, 0), (0, -1), 8.5, "#2563eb"),
        _pt(A[0], A[1], "A", 4, -9),
        _pt(B[0], B[1], "B", -12, 14),
        _pt(C[0], C[1], "C", 12, 14),
        _pt(D[0], D[1], "D", -12, -6, "#1f6f54"),
        _pt(M[0], M[1], "M", 12, 4, "#2563eb"),
        _pt(N[0], N[1], "N", 12, 4, "#2563eb"),
        "</svg>",
    ]
    return "".join(parts)


def _svg_229_05() -> str:
    """Q_REC_229_05: 长方形 ABCD (AB=6, BC=8) 沿折痕 EF 折叠使 C 与 A 重合。"""
    # 比例 1 单位 = 22px -> BC=176, AB=132，给顶部折后点 D' 留足安全边距
    u = 22.0
    A = (98.0, 68.0)
    B = (98.0, 68.0 + 6 * u)   # (98, 200)
    C = (98.0 + 8 * u, 200.0)  # (274, 200)
    D = (274.0, 68.0)
    # 解析精确解：FC = 6.25 -> BF = 1.75
    F = (B[0] + 1.75 * u, B[1])  # (131.75, 196)
    E = (D[0] - 1.75 * u, D[1])  # (244.25, 46)
    # 求 D 关于直线 EF 的对称点 D'（折后位置）
    efx, efy = F[0] - E[0], F[1] - E[1]
    t = ((D[0] - E[0]) * efx + (D[1] - E[1]) * efy) / (efx * efx + efy * efy)
    proj = (E[0] + t * efx, E[1] + t * efy)
    Dp = (2 * proj[0] - D[0], 2 * proj[1] - D[1])
    parts = [
        SVG_HEAD, SVG_BG,
        # 保留部分 ABFE 浅绿底
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {F[0]:.1f},{F[1]:.1f} {E[0]:.1f},{E[1]:.1f}" fill="#f0f7f4" stroke="none"/>',
        # 折后重叠部分 AFE D' 极浅蓝
        f'<polygon points="{A[0]:.1f},{A[1]:.1f} {F[0]:.1f},{F[1]:.1f} {E[0]:.1f},{E[1]:.1f} {Dp[0]:.1f},{Dp[1]:.1f}" fill="#eef5ff" fill-opacity="0.55" stroke="none"/>',
        # 原长方形未折边（实线）
        f'<polyline points="{E[0]:.1f},{E[1]:.1f} {A[0]:.1f},{A[1]:.1f} {B[0]:.1f},{B[1]:.1f} {F[0]:.1f},{F[1]:.1f}" fill="none" stroke="#17261f" stroke-width="2.0" stroke-linejoin="round"/>',
        # 被折走的原边 FC, CD, DE（虚线）
        f'<polyline points="{F[0]:.1f},{F[1]:.1f} {C[0]:.1f},{C[1]:.1f} {D[0]:.1f},{D[1]:.1f} {E[0]:.1f},{E[1]:.1f}" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5,4"/>',
        # 折后实线 AF, AD', D'E
        f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{F[0]:.1f}" y2="{F[1]:.1f}" stroke="#1f6f54" stroke-width="1.8"/>',
        f'<polyline points="{A[0]:.1f},{A[1]:.1f} {Dp[0]:.1f},{Dp[1]:.1f} {E[0]:.1f},{E[1]:.1f}" fill="none" stroke="#17261f" stroke-width="1.6"/>',
        # 折痕 EF
        f'<line x1="{E[0]:.1f}" y1="{E[1]:.1f}" x2="{F[0]:.1f}" y2="{F[1]:.1f}" stroke="#2563eb" stroke-width="2.0"/>',
        _right_angle(B[0], B[1], (1, 0), (0, -1), 9.5, "#1f6f54"),
        f'<text x="{A[0]-16:.1f}" y="{(A[1]+B[1])/2+4:.1f}" font-size="12" font-weight="700" fill="#1f6f54" text-anchor="middle" font-family="system-ui, sans-serif">6</text>',
        f'<text x="{(B[0]+C[0])/2+22:.1f}" y="220" font-size="12" font-weight="700" fill="#64748b" text-anchor="middle" font-family="system-ui, sans-serif">BC = 8</text>',
        _pt(A[0], A[1], "A(C')", -16, -6),
        _pt(B[0], B[1], "B", -12, 14),
        _pt(C[0], C[1], "C", 12, 14, "#64748b"),
        _pt(D[0], D[1], "D", 12, -6, "#64748b"),
        _pt(E[0], E[1], "E", 9, -8, "#2563eb"),
        _pt(F[0], F[1], "F", 0, 18, "#2563eb"),
        _pt(Dp[0], Dp[1], "D'", 6, -10, "#475569"),
        "</svg>",
    ]
    return "".join(parts)


MATH_MISSING_SVGS: Dict[str, str] = {
    "Q_REC_193_04": _svg_193_04(),
    "Q_REC_221_04": _svg_221_04(),
    "Q_REC_225_03": _svg_225_03(),
    "Q_REC_225_04": _svg_225_04(),
    "Q_REC_225_06": _svg_225_06(),
    "Q_REC_226_04": _svg_226_04(),
    "Q_REC_226_05": _svg_226_05(),
    "Q_REC_228_05": _svg_228_05(),
    "Q_REC_229_04": _svg_229_04(),
    "Q_REC_229_05": _svg_229_05(),
}


# 化学 C11 典例 1：万能多功能集气瓶（长管 a 伸近瓶底，短管 b 刚过瓶塞）
CHEM_C11_BOTTLE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 225" class="w-full max-w-[300px] h-auto block mx-auto" role="img">'
    '<rect width="320" height="225" rx="12" fill="#fcf9fb" stroke="#ebd7e2"/>'
    # 瓶身与瓶颈
    '<path d="M 122,74 L 122,94 Q 94,102 94,124 L 94,192 Q 94,206 110,206 L 210,206 Q 226,206 226,192 L 226,124 Q 226,102 198,94 L 198,74 Z" fill="#ffffff" stroke="#1e293b" stroke-width="2.0" stroke-linejoin="round"/>'
    # 瓶口加厚边
    '<rect x="116" y="69" width="88" height="7" rx="3" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>'
    # 双孔橡皮塞
    '<polygon points="124,52 196,52 191,78 129,78" fill="#cbd5e1" stroke="#334155" stroke-width="1.6"/>'
    # 长管 a（从左侧进入、垂直穿过塞子直伸近瓶底）
    '<polyline points="62,28 144,28 144,192" fill="none" stroke="#883662" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<polyline points="62,28 144,28 144,192" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    # 短管 b（从右侧进入、刚过橡皮塞下方即止）
    '<polyline points="258,28 176,28 176,92" fill="none" stroke="#1e5b88" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<polyline points="258,28 176,28 176,92" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    # 标注
    '<text x="50" y="33" font-size="14" font-weight="700" fill="#883662" text-anchor="middle" font-family="Georgia, serif">a</text>'
    '<text x="270" y="33" font-size="14" font-weight="700" fill="#1e5b88" text-anchor="middle" font-family="Georgia, serif">b</text>'
    '<text x="64" y="152" font-size="11" fill="#883662" text-anchor="middle" font-family="system-ui, sans-serif">长管 a</text>'
    '<text x="64" y="166" font-size="10" fill="#64748b" text-anchor="middle" font-family="system-ui, sans-serif">(伸近瓶底)</text>'
    '<text x="262" y="96" font-size="11" fill="#1e5b88" text-anchor="middle" font-family="system-ui, sans-serif">短管 b</text>'
    '<text x="262" y="110" font-size="10" fill="#64748b" text-anchor="middle" font-family="system-ui, sans-serif">(刚过瓶塞)</text>'
    '<text x="160" y="220" font-size="10.5" fill="#64748b" text-anchor="middle" font-family="system-ui, sans-serif">多功能集气瓶（万能瓶）</text>'
    '</svg>'
)
