# -*- coding: utf-8 -*-
"""学径 LearnBox · 上海八上数学参数化出题引擎 + 精确坐标 SVG 几何绘图器。

特点：
1. 代数类核心考点（20.7 二次根式 / 21.5 根的判别式 / 21.6 韦达定理 / 21.2 一元二次方程应用）
   全部采用「逆向构造法」：先锁定干净有理根/整数参数/完全平方判别式，再反推题目系数，
   100% 保证算得通、解干净、零 API 费用无限加练、零超纲！
2. 几何类配图器基于精确笛卡尔坐标（math 坐标 -> SVG 坐标），自动标注顶点、直角符号、
   边长与辅助虚线，100% 比例精准不失真。
"""
from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

SUPPORTED_ALGEBRA_KPS: Dict[str, str] = {
    "20.7": "二次根式混合运算与化简求值",
    "21.2": "解一元二次方程与实际应用",
    "21.5": "根的判别式（含参双陷阱）",
    "21.6": "根与系数关系·韦达定理",
}


def _fmt_signed_term(coef: int, var: str, first: bool = False) -> str:
    if coef == 0:
        return ""
    sign = "" if first else (" + " if coef > 0 else " - ")
    if first and coef < 0:
        sign = "-"
    ab = abs(coef)
    if var:
        num = "" if ab == 1 else str(ab)
        return f"{sign}{num}{var}"
    return f"{sign}{ab}"


def _fmt_frac(val: Fraction) -> str:
    if val.denominator == 1:
        return str(val.numerator)
    return f"{val.numerator}/{val.denominator}"


# ==================== 1. 代数参数化无限出题引擎 ====================

def gen_20_7_radical_eval(seed: Optional[int] = None) -> Dict[str, Any]:
    """20.7 二次根式：共轭分母有理化 + 配平整体代入（保证 a - b = 1 或整除，答案必为整数）。"""
    rng = random.Random(seed)
    # 选取 (p, q) 使 p - q = 1（如 (3,2), (5,4)->√5±2, (6,5), (7,6), (10,9)->√10±3, (11,10)）
    pairs = [
        (3, 2, "√3", "√2"),
        (5, 4, "√5", "2"),
        (6, 5, "√6", "√5"),
        (7, 6, "√7", "√6"),
        (10, 9, "√10", "3"),
        (11, 10, "√11", "√10"),
    ]
    p, q, sp_txt, sq_txt = rng.choice(pairs)
    variant = rng.choice(["sum_sq", "minus_ab", "shift_sq"])

    if variant == "sum_sq":
        # a = 1/(√p - √q) = √p + √q, b = 1/(√p + √q) = √p - √q
        # a + b = 2√p, ab = p - q = 1 => a² + b² = 4p - 2
        k = rng.choice([1, 2, 3])
        ans = 4 * p - (2 + k)  # a² - k·ab + b² = (a+b)² - (2+k)ab
        expr_str = "a² - ab + b²" if k == 1 else f"a² - {k}ab + b²"
        stem = (
            f"已知 a = 1 / ({sp_txt} - {sq_txt})，b = 1 / ({sp_txt} + {sq_txt})，"
            f"先分母有理化，再求代数式 {expr_str} 的值。"
        )
        steps = [
            f"① 分母有理化：利用平方差 ({sp_txt} - {sq_txt})({sp_txt} + {sq_txt}) = {p} - {q} = 1，得 a = {sp_txt} + {sq_txt}，b = {sp_txt} - {sq_txt}；",
            f"② 先求对称基本量：a + b = 2{sp_txt}，ab = {p} - {q} = 1；",
            f"③ 配方整体代入：{expr_str} = (a + b)² - {2 + k}ab = (2{sp_txt})² - {2 + k}×1 = {4 * p} - {2 + k} = {ans}。",
        ]
        pitfall = "切忌直接把 a、b 分别平方再硬算，先化简 a+b 与 ab 再用完全平方变形又快又不易算错符号。"
        meta = {"type": "20.7_sum_sq", "p": p, "q": q, "k": k, "ans": ans}
    elif variant == "minus_ab":
        # 求 a² + ab + b² = (a+b)² - ab = 4p - 1
        c = rng.choice([1, 2, 3])
        ans = 4 * p - 2 + c
        expr_str = "a² + ab + b²" if c == 1 else f"a² + {c}ab + b²"
        stem = (
            f"已知 x = 1 / ({sp_txt} - {sq_txt})，y = 1 / ({sp_txt} + {sq_txt})，"
            f"求 {expr_str} 的值。"
        )
        steps = [
            f"① 分母有理化：x = {sp_txt} + {sq_txt}，y = {sp_txt} - {sq_txt}；",
            f"② 计算整体量：x + y = 2{sp_txt}，xy = {p} - {q} = 1；",
            f"③ 整体变形：{expr_str} = (x + y)² - {2 - c}xy = {4 * p} - {2 - c} = {ans}。" if c < 2
            else f"③ 整体变形：{expr_str} = (x + y)² + {c - 2}xy = {4 * p} + {c - 2} = {ans}。",
        ]
        pitfall = "分母有理化乘共轭因式时，注意分子分母同乘，且确认平方差结果为正。"
        meta = {"type": "20.7_plus_ab", "p": p, "q": q, "c": c, "ans": ans}
    else:
        # 整体降次：已知 x = √p + √q，且 √q 为整数 r（如 √5+2, √10+3），求 x² - 2rx + d
        int_pairs = [(5, 2, "√5"), (7, 2, "√7"), (10, 3, "√10"), (11, 3, "√11"), (13, 3, "√13"), (17, 4, "√17")]
        p2, r, sp2 = rng.choice(int_pairs)
        d = rng.randint(2, 9)
        # (x - r)² = p2 => x² - 2rx + r² = p2 => x² - 2rx + d = p2 - r² + d
        ans = p2 - r * r + d
        stem = f"已知 x = {sp2} + {r}，请用“移项平方法”求代数式 x² - {2 * r}x + {d} 的值。"
        steps = [
            f"① 移项孤立根号：由 x = {sp2} + {r} 得 x - {r} = {sp2}；",
            f"② 两边平方消去根号：(x - {r})² = {p2}，展开得 x² - {2 * r}x + {r * r} = {p2}，即 x² - {2 * r}x = {p2 - r * r}；",
            f"③ 整体代入：原式 = (x² - {2 * r}x) + {d} = {p2 - r * r} + {d} = {ans}。",
        ]
        pitfall = "把有理数项移到左边再平方，可以把一次项和二次项一口气打包成整数，避免带根号硬展开算错。"
        meta = {"type": "20.7_shift_sq", "p": p2, "r": r, "d": d, "ans": ans}

    return {
        "kp": "20.7",
        "kp_name": SUPPORTED_ALGEBRA_KPS["20.7"],
        "section": "解答题",
        "pos": "中档",
        "stem_txt": stem,
        "answer_txt": str(ans),
        "steps": steps,
        "analysis_txt": "\n".join(steps) + f"\n【易错提醒】{pitfall}",
        "pitfalls": pitfall,
        "svg_code": "",
        "meta": meta,
    }


def gen_21_5_discriminant(seed: Optional[int] = None) -> Dict[str, Any]:
    """21.5 根的判别式：逆向构造「二次项系数 ≠ 0 + Δ > 0 / ≥ 0」双陷阱含参方程，边界恒为整数！"""
    rng = random.Random(seed)
    # 构造 (m - a)x² - 2bx + c = 0，使 Δ = 4b² - 4c(m - a) >= 0 (c > 0)
    # 令 b² 能被 c 整除，保证 m_max = a + b²/c 必为干净整数！
    configs = [
        (1, 2, 1),  # (m-1)x² - 4x + 1 = 0 => Δ = 16 - 4(m-1) = 20 - 4m => m <= 5 且 m != 1
        (2, 2, 1),  # (m-2)x² - 4x + 1 = 0 => m <= 6 且 m != 2
        (1, 3, 1),  # (m-1)x² - 6x + 1 = 0 => m <= 10 且 m != 1
        (2, 3, 3),  # (m-2)x² - 6x + 3 = 0 => m <= 5 且 m != 2
        (-1, 2, 1), # (m+1)x² - 4x + 1 = 0 => m <= 3 且 m != -1
        (-2, 4, 2), # (m+2)x² - 8x + 2 = 0 => m <= 6 且 m != -2
        (3, 4, 2),  # (m-3)x² - 8x + 2 = 0 => m <= 11 且 m != 3
    ]
    a, b, c = rng.choice(configs)
    strict = rng.choice([True, False])
    m_bound = a + (b * b) // c
    # 确保禁用值 a 落在解集 m < m_bound 或 m <= m_bound 内，真陷阱！
    assert a < m_bound

    coef_txt = f"(m - {a})" if a > 0 else f"(m + {-a})"
    cond_txt = "有两个不相等的实数根" if strict else "有两个实数根"
    ineq_sym = "<" if strict else "≤"
    delta_sym = ">" if strict else "≥"
    max_int = m_bound - 1 if strict else m_bound

    stem = (
        f"已知关于 x 的一元二次方程 {coef_txt}x² - {2 * b}x + {c} = 0 {cond_txt}。\n"
        f"（1）求实数 m 的取值范围；\n"
        f"（2）写出满足条件的最大整数 m 的值。"
    )
    steps = [
        f"① 锁定首要隐藏陷阱：题目明确说是“一元二次方程”，因此二次项系数必须非零，即 {coef_txt[1:-1]} ≠ 0，得 m ≠ {a}；",
        f"② 列判别式条件：由方程{cond_txt}，得 Δ = (-{2 * b})² - 4·{coef_txt}·{c} = {4 * b * b} - {4 * c}{coef_txt} {delta_sym} 0；",
        f"③ 解不等式：{4 * c}{coef_txt} {'<' if strict else '≤'} {4 * b * b} ⇒ {coef_txt[1:-1]} {ineq_sym} {(b * b) // c} ⇒ m {ineq_sym} {m_bound}；",
        f"④ 合并结论：（1）m {ineq_sym} {m_bound} 且 m ≠ {a}；（2）满足条件的最大整数 m = {max_int}。",
    ]
    pitfall = f"90% 丢分点在于只写了 Δ {delta_sym} 0 而漏写「一元二次方程二次项系数 ≠ 0（m ≠ {a}）」！"
    return {
        "kp": "21.5",
        "kp_name": SUPPORTED_ALGEBRA_KPS["21.5"],
        "section": "解答题",
        "pos": "高频",
        "stem_txt": stem,
        "answer_txt": f"(1) m {ineq_sym} {m_bound} 且 m ≠ {a}；(2) {max_int}",
        "steps": steps,
        "analysis_txt": "\n".join(steps) + f"\n【易错提醒】{pitfall}",
        "pitfalls": pitfall,
        "svg_code": "",
        "meta": {"type": "21.5_param_delta", "a": a, "b": b, "c": c, "strict": strict, "m_bound": m_bound, "max_int": max_int},
    }


def gen_21_6_vieta(seed: Optional[int] = None) -> Dict[str, Any]:
    """21.6 韦达定理：先给定 Δ > 0 的干净两根方程（保证有两不同实根），再求对称代数式或降次求值。"""
    rng = random.Random(seed)
    # 选取系数 b, c 使 Δ = b² - 4c > 0 且不是完全平方数（逼孩子必须用韦达定理，不能硬解出整数根偷懒！）
    non_sq_eqs = [
        (-4, -1),  # x² - 4x - 1 = 0, Δ = 20 > 0, s=4, p=-1
        (-6, 2),   # x² - 6x + 2 = 0, Δ = 28 > 0, s=6, p=2
        (-5, 2),   # x² - 5x + 2 = 0, Δ = 17 > 0, s=5, p=2
        (4, -2),   # x² + 4x - 2 = 0, Δ = 24 > 0, s=-4, p=-2
        (-3, -2),  # x² - 3x - 2 = 0, Δ = 17 > 0, s=3, p=-2
        (-6, 4),   # x² - 6x + 4 = 0, Δ = 20 > 0, s=6, p=4
        (5, 1),    # x² + 5x + 1 = 0, Δ = 21 > 0, s=-5, p=1
    ]
    b, c = rng.choice(non_sq_eqs)
    delta = b * b - 4 * c
    assert delta > 0
    s = -b  # x1 + x2
    p = c   # x1 * x2

    eq_str = "x²" + _fmt_signed_term(b, "x") + _fmt_signed_term(c, "") + " = 0"
    mode = rng.choice(["sym_two", "reduce_deg"])

    if mode == "sym_two":
        # (1) x1² + x2² = s² - 2p; (2) 1/x1 + 1/x2 = s/p
        v1 = s * s - 2 * p
        v2 = Fraction(s, p)
        v2_str = _fmt_frac(v2)
        stem = (
            f"已知 x₁、x₂ 是一元二次方程 {eq_str} 的两个实数根，不解方程，求：\n"
            f"（1）x₁² + x₂² 的值；\n"
            f"（2）1/x₁ + 1/x₂ 的值。"
        )
        steps = [
            f"① 先检验判别式：Δ = ({b})² - 4×1×({c}) = {delta} > 0，确认方程有两个不相等的实数根；",
            f"② 写韦达定理（注意符号！）：x₁ + x₂ = -({b}) = {s}，x₁·x₂ = {p}；",
            f"③ 第（1）问配完全平方：x₁² + x₂² = (x₁ + x₂)² - 2x₁x₂ = ({s})² - 2×({p}) = {s * s} - ({2 * p}) = {v1}；",
            f"④ 第（2）问通分转化：1/x₁ + 1/x₂ = (x₁ + x₂) / (x₁x₂) = {s} / ({p}) = {v2_str}。",
        ]
        ans = f"(1) {v1}；(2) {v2_str}"
        pitfall = "使用韦达定理前先验 Δ ≥ 0；最常错的是 x₁ + x₂ = -b/a 丢掉前面的负号！"
        meta = {"type": "21.6_sym", "b": b, "c": c, "v1": v1, "v2": v2_str}
    else:
        # 先降次再韦达：x1² + (b + k)x1 + k·x2 = (-c) + k(x1 + x2) = k·s - c
        k = rng.choice([1, 2, 3])
        # 若 b + k == 0 换个 k
        if b + k == 0:
            k += 1
        ans_val = k * s - c
        expr = "x₁²" + _fmt_signed_term(b + k, "x₁") + _fmt_signed_term(k, "x₂")
        stem = (
            f"已知 x₁、x₂ 是一元二次方程 {eq_str} 的两个实数根，"
            f"利用“根的定义降次 + 韦达定理”，求 {expr} 的值。"
        )
        steps = [
            f"① 检验判别式：Δ = ({b})² - 4×1×({c}) = {delta} > 0，两根存在，且 x₁ + x₂ = {s}；",
            f"② 用根的定义给二次项降次：因为 x₁ 是方程的根，所以 x₁² {_fmt_signed_term(b, 'x₁')} {_fmt_signed_term(c, '')} = 0，即 x₁² {_fmt_signed_term(b, 'x₁')} = {-c}；",
            f"③ 拆项组合：原式 = (x₁² {_fmt_signed_term(b, 'x₁')}) + {k}(x₁ + x₂) = {-c} + {k}×({s}) = {ans_val}。",
        ]
        ans = str(ans_val)
        pitfall = "遇到只含一个根平方（非对称式）时，不要硬凑 x₁²+x₂²，先用方程本身把 x₁² 降成一次，立刻能拼出 x₁ + x₂！"
        meta = {"type": "21.6_reduce", "b": b, "c": c, "k": k, "ans": ans_val}

    return {
        "kp": "21.6",
        "kp_name": SUPPORTED_ALGEBRA_KPS["21.6"],
        "section": "解答题",
        "pos": "中档",
        "stem_txt": stem,
        "answer_txt": ans,
        "steps": steps,
        "analysis_txt": "\n".join(steps) + f"\n【易错提醒】{pitfall}",
        "pitfalls": pitfall,
        "svg_code": "",
        "meta": meta,
    }


def gen_21_2_quadratic_solve(seed: Optional[int] = None) -> Dict[str, Any]:
    """21.2 一元二次方程解法与矩形修路应用（逆向选定整数路宽 x，保证舍去增根逻辑清晰）。"""
    rng = random.Random(seed)
    # 矩形长 L、宽 W，修一横一纵两条等宽 x 的小路，剩余绿地面积 S = (L - x)(W - x)
    # 另一根为 L + W - x > W，必大于矩形宽度需舍去！
    L = rng.choice([24, 28, 30, 32, 36])
    W = rng.choice([16, 18, 20, 22])
    x_ans = rng.choice([2, 3, 4])
    S = (L - x_ans) * (W - x_ans)
    other_root = L + W - x_ans
    assert other_root > W

    stem = (
        f"某社区有一块长 {L} m、宽 {W} m 的矩形草坪，计划在草坪内部修筑两条互相垂直、宽度均为 x m 的人行步道"
        f"（一条平行于长，一条平行于宽），使剩余草坪的面积恰好为 {S} m²，求步道的宽度 x。"
    )
    steps = [
        f"① 平移拼图化整为零：把两条交叉步道分别平移到矩形的边缘，剩余草坪正好拼成一个长 ({L} - x) m、宽 ({W} - x) m 的新矩形；",
        f"② 列一元二次方程：({L} - x)({W} - x) = {S}；",
        f"③ 整理为一般形式：x² - {L + W}x + {L * W - S} = 0；",
        f"④ 因式分解求解：(x - {x_ans})(x - {other_root}) = 0，解得 x₁ = {x_ans}，x₂ = {other_root}；",
        f"⑤ 结合实际意义检验：步道宽度须满足 0 < x < {W}，故 x₂ = {other_root} 不合题意舍去，步道宽为 {x_ans} m。",
    ]
    pitfall = "应用题解出两个正根后，必须写「检验并舍去超出宽度的根」，否则解答题扣步骤分！"
    return {
        "kp": "21.2",
        "kp_name": SUPPORTED_ALGEBRA_KPS["21.2"],
        "section": "解答题",
        "pos": "高频",
        "stem_txt": stem,
        "answer_txt": f"{x_ans} m",
        "steps": steps,
        "analysis_txt": "\n".join(steps) + f"\n【易错提醒】{pitfall}",
        "pitfalls": pitfall,
        "svg_code": "",
        "meta": {"type": "21.2_rect_road", "L": L, "W": W, "x": x_ans, "S": S, "other_root": other_root},
    }


def generate_practice_question(kp: str, seed: Optional[int] = None) -> Dict[str, Any]:
    """按考点调用参数化引擎生成一道带完整八上零超纲步骤的加练题。"""
    dispatch = {
        "20.7": gen_20_7_radical_eval,
        "21.2": gen_21_2_quadratic_solve,
        "21.5": gen_21_5_discriminant,
        "21.6": gen_21_6_vieta,
    }
    fn = dispatch.get(kp)
    if not fn:
        raise ValueError(f"考点 {kp} 暂不支持参数化出题，支持列表：{list(dispatch.keys())}")
    return fn(seed=seed)


# ==================== 2. 精确坐标 SVG 几何构图器 ====================

class GeoSvgBuilder:
    """将标准数学笛卡尔坐标（y 轴向上）精确映射为矢量 SVG，自动防裁切、支持直角标与虚线辅助线。"""

    def __init__(self, pts: Dict[str, Tuple[float, float]], width: int = 380, height: int = 240, pad: int = 34):
        self.pts = pts
        self.width = width
        self.height = height
        self.pad = pad
        xs = [p[0] for p in pts.values()]
        ys = [p[1] for p in pts.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(max_x - min_x, 1e-6)
        span_y = max(max_y - min_y, 1e-6)
        usable_w = width - 2 * pad
        usable_h = height - 2 * pad
        self.scale = min(usable_w / span_x, usable_h / span_y)
        cx_m = (min_x + max_x) / 2
        cy_m = (min_y + max_y) / 2
        self.ox = width / 2 - cx_m * self.scale
        self.oy = height / 2 + cy_m * self.scale
        self.elems: List[str] = []

    def xy(self, p: Tuple[float, float] | str) -> Tuple[float, float]:
        if isinstance(p, str):
            p = self.pts[p]
        return (round(self.ox + p[0] * self.scale, 1), round(self.oy - p[1] * self.scale, 1))

    def polygon(self, names: Sequence[str], fill: str = "#f0f7f4", stroke: str = "#17261f", sw: float = 2.0, dashed: bool = False):
        coords = " ".join(f"{self.xy(n)[0]},{self.xy(n)[1]}" for n in names)
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        self.elems.append(f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dash}/>')

    def segment(self, a: str, b: str, stroke: str = "#17261f", sw: float = 2.0, dashed: bool = False):
        x1, y1 = self.xy(a)
        x2, y2 = self.xy(b)
        dash = ' stroke-dasharray="6,4"' if dashed else ""
        self.elems.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{dash}/>')

    def right_angle(self, vertex: str, p1: str, p2: str, size_px: float = 11.0, stroke: str = "#1f6f54"):
        vx, vy = self.xy(vertex)
        ax, ay = self.xy(p1)
        bx, by = self.xy(p2)
        d1 = math.hypot(ax - vx, ay - vy) or 1.0
        d2 = math.hypot(bx - vx, by - vy) or 1.0
        u1x, u1y = (ax - vx) / d1 * size_px, (ay - vy) / d1 * size_px
        u2x, u2y = (bx - vx) / d2 * size_px, (by - vy) / d2 * size_px
        q1 = (round(vx + u1x, 1), round(vy + u1y, 1))
        q2 = (round(vx + u1x + u2x, 1), round(vy + u1y + u2y, 1))
        q3 = (round(vx + u2x, 1), round(vy + u2y, 1))
        self.elems.append(
            f'<polyline points="{q1[0]},{q1[1]} {q2[0]},{q2[1]} {q3[0]},{q3[1]}" fill="none" stroke="{stroke}" stroke-width="1.5"/>'
        )

    def dot(self, name: str, label: Optional[str] = None, dx: float = 0, dy: float = -10, color: str = "#17261f", r: float = 3.2):
        x, y = self.xy(name)
        self.elems.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
        txt = name if label is None else label
        if txt:
            self.elems.append(
                f'<text x="{round(x + dx, 1)}" y="{round(y + dy, 1)}" font-size="13" font-weight="700" fill="{color}" text-anchor="middle" font-family="Georgia, serif">{txt}</text>'
            )

    def edge_label(self, a: str, b: str, text: str, dx: float = 0, dy: float = -6, color: str = "#1f6f54"):
        x1, y1 = self.xy(a)
        x2, y2 = self.xy(b)
        mx, my = round((x1 + x2) / 2 + dx, 1), round((y1 + y2) / 2 + dy, 1)
        self.elems.append(
            f'<text x="{mx}" y="{my}" font-size="12" font-weight="700" fill="{color}" text-anchor="middle" font-family="system-ui, sans-serif">{text}</text>'
        )

    def note(self, x: float, y: float, text: str, color: str = "#607268"):
        self.elems.append(
            f'<text x="{x}" y="{y}" font-size="11" fill="{color}" font-family="system-ui, sans-serif">{text}</text>'
        )

    def render(self) -> str:
        inner = "".join(self.elems)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'class="w-full max-w-[380px] h-auto block mx-auto" role="img">'
            f'<rect width="{self.width}" height="{self.height}" rx="12" fill="#fbfdfb" stroke="#e4ece7"/>'
            f'{inner}</svg>'
        )
