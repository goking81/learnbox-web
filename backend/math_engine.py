# -*- coding: utf-8 -*-
"""学径 LearnBox · 上海八上数学参数化出题引擎（五步剥洋葱版）+ 精确坐标 SVG 几何绘图器。

规范：
1. 全部数学公式统一使用 \\frac{分子}{分母} 与 \\sqrt{被开方数}，绝不使用斜杠分数或残缺根号。
2. 每道生成题均自带完整「五步剥洋葱思维流」：
   - stem_tagged + conditions（找条件①②③）
   - deductions（条件生条件多级推演链 + 每步关联知识点）
   - kps_used（关联知识点列表，支持一键直达学习）
   - key_point & pitfalls（破题关键点 & 高频易错点）
   - scholar_tips（学霸同桌口语化思路）
"""
from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

SUPPORTED_ALGEBRA_KPS: Dict[str, str] = {
    "20.7": "二次根式混合运算与化简求值",
    "21.2": "解一元二次方程与实际应用",
    "21.5": "根的判别式",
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


def _fmt_frac_tex(val: Fraction) -> str:
    if val.denominator == 1:
        return str(val.numerator)
    if val.numerator < 0:
        return f"-\\frac{{{-val.numerator}}}{{{val.denominator}}}"
    return f"\\frac{{{val.numerator}}}{{{val.denominator}}}"


def _build_plain_analysis(deds: List[Dict[str, Any]], key_point: str, pitfalls: str, tips: str) -> str:
    lines = [f"【{d['stage']}】{d['action']} ⇒ {d['yields']}" for d in deds]
    lines.append(f"【破题关键】{key_point}")
    lines.append(f"【易错提醒】{pitfalls}")
    lines.append(f"【学霸 Tips】{tips}")
    return "\n".join(lines)


# ==================== 1. 代数参数化无限出题引擎（五步剥洋葱版） ====================

def gen_20_7_radical_eval(seed: Optional[int] = None) -> Dict[str, Any]:
    """20.7 二次根式：共轭分母有理化 + 移项平方整体降次（逆向构造保证整数解）。"""
    rng = random.Random(seed)
    pairs = [
        (3, 2, "\\sqrt{3}", "\\sqrt{2}"),
        (5, 4, "\\sqrt{5}", "2"),
        (6, 5, "\\sqrt{6}", "\\sqrt{5}"),
        (7, 6, "\\sqrt{7}", "\\sqrt{6}"),
        (10, 9, "\\sqrt{10}", "3"),
        (11, 10, "\\sqrt{11}", "\\sqrt{10}"),
    ]
    p, q, sp_t, sq_t = rng.choice(pairs)
    variant = rng.choice(["sum_sq", "minus_ab", "shift_sq"])

    if variant == "sum_sq":
        k = rng.choice([1, 2, 3])
        ans = 4 * p - (2 + k)
        expr_str = "a^2 - ab + b^2" if k == 1 else f"a^2 - {k}ab + b^2"
        stem_tagged = (
            f"已知 [c1:a = \\frac{{1}}{{{sp_t} - {sq_t}}}]，[c2:b = \\frac{{1}}{{{sp_t} + {sq_t}}}]，"
            f"先分母有理化，再求代数式 [c3:{expr_str}] 的值。"
        )
        conditions = [
            {"id": 1, "text": f"a = \\frac{{1}}{{{sp_t} - {sq_t}}}（分母含根号差）"},
            {"id": 2, "text": f"b = \\frac{{1}}{{{sp_t} + {sq_t}}}（与条件1分母互为共轭根式）"},
            {"id": 3, "text": f"目标所求为对称二次式 {expr_str}"},
        ]
        deductions = [
            {
                "stage": "第 1 层 · 单条件翻译（分母有理化）",
                "from_tags": ["条件1", "条件2"],
                "action": f"分子分母同乘共轭因式，利用平方差 ({sp_t} - {sq_t})({sp_t} + {sq_t}) = {p} - {q} = 1",
                "yields": f"推出新条件 A：a = {sp_t} + {sq_t}，b = {sp_t} - {sq_t}",
                "kp": "20.5",
                "kp_name": "分母有理化",
            },
            {
                "stage": "第 2 层 · 推出条件再合体（算对称积木）",
                "from_tags": ["新条件A"],
                "action": "把 a、b 相加消去尾项，相乘用平方差公式",
                "yields": f"推出新条件 B：a + b = 2{sp_t}，ab = {p} - {q} = 1",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
            {
                "stage": "第 3 层 · 配方整体代入收尾",
                "from_tags": ["新条件B", "条件3"],
                "action": f"把目标式配成完全平方：{expr_str} = (a + b)^2 - {2 + k}ab",
                "yields": f"代入得 (2{sp_t})^2 - {2 + k}×1 = {4 * p} - {2 + k} = {ans}",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
        ]
        key_point = "看到互为共轭的两个根式，先有理化求出 a + b 和 ab 这两块“万能积木”，绝不单独硬算 a^2 和 b^2。"
        pitfall = "配方变形时系数容易算错：a^2 + b^2 = (a + b)^2 - 2ab，后面再减 ab 就是减 3ab，别少减一个！"
        tips = (
            f"听我一句劝：这题千万别傻傻把 a 和 b 分别平方再相减，算得又慢又容易丢负号！"
            f"看到分母长成「根号减根号」和「根号加根号」成对出现，闭着眼先秒算 a+b=2{sp_t}、ab=1，"
            f"再把要求的东西往 (a+b)^2 和 ab 身上套，三步稳拿满分。"
        )
        meta = {"type": "20.7_sum_sq", "p": p, "q": q, "k": k, "ans": ans}
    elif variant == "minus_ab":
        c = rng.choice([1, 2, 3])
        ans = 4 * p - 2 + c
        expr_str = "x^2 + xy + y^2" if c == 1 else f"x^2 + {c}xy + y^2"
        stem_tagged = (
            f"已知 [c1:x = \\frac{{1}}{{{sp_t} - {sq_t}}}]，[c2:y = \\frac{{1}}{{{sp_t} + {sq_t}}}]，"
            f"求代数式 [c3:{expr_str}] 的值。"
        )
        conditions = [
            {"id": 1, "text": f"x = \\frac{{1}}{{{sp_t} - {sq_t}}}"},
            {"id": 2, "text": f"y = \\frac{{1}}{{{sp_t} + {sq_t}}}"},
            {"id": 3, "text": f"目标对称式 {expr_str}"},
        ]
        adj_txt = f"(x + y)^2 - {2 - c}xy" if c < 2 else f"(x + y)^2 + {c - 2}xy"
        deductions = [
            {
                "stage": "第 1 层 · 分母有理化",
                "from_tags": ["条件1", "条件2"],
                "action": f"利用平方差 ({sp_t})^2 - ({sq_t})^2 = {p} - {q} = 1",
                "yields": f"推出新条件 A：x = {sp_t} + {sq_t}，y = {sp_t} - {sq_t}",
                "kp": "20.5",
                "kp_name": "分母有理化",
            },
            {
                "stage": "第 2 层 · 推出条件拼基本对称量",
                "from_tags": ["新条件A"],
                "action": "求两根式之和与积",
                "yields": f"推出新条件 B：x + y = 2{sp_t}，xy = 1",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
            {
                "stage": "第 3 层 · 整体代入求解",
                "from_tags": ["新条件B", "条件3"],
                "action": f"目标式恒等变形为 {adj_txt}",
                "yields": f"代入得 (2{sp_t})^2 {'-' if c < 2 else '+'} {abs(c - 2)}×1 = {ans}",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
        ]
        key_point = "共轭分母有理化后，和与积极其干净，用完全平方公式整体代换一步出结果。"
        pitfall = "把 x^2 + xy + y^2 错配成 (x + y)^2 + xy（忘了展开多了 2xy，应该是减 xy！）。"
        tips = "老套路：成对共轭先算和与积，记住 x^2+y^2 本身就要扣掉 2xy，再加上原来的 xy，最后留个减 xy 就齐活！"
        meta = {"type": "20.7_plus_ab", "p": p, "q": q, "c": c, "ans": ans}
    else:
        int_pairs = [(5, 2, "\\sqrt{5}"), (7, 2, "\\sqrt{7}"), (10, 3, "\\sqrt{10}"), (11, 3, "\\sqrt{11}"), (13, 3, "\\sqrt{13}"), (17, 4, "\\sqrt{17}")]
        p2, r, sp2 = rng.choice(int_pairs)
        d = rng.randint(2, 9)
        ans = p2 - r * r + d
        stem_tagged = f"已知 [c1:x = {sp2} + {r}]，请用“移项平方法”求代数式 [c2:x^2 - {2 * r}x + {d}] 的值。"
        conditions = [
            {"id": 1, "text": f"x = {sp2} + {r}（一个无理根号 + 一个整数 {r}）"},
            {"id": 2, "text": f"待求二次式 x^2 - {2 * r}x + {d}，一次项系数正好是 -{2 * r}（整数部分 {r} 的 2 倍！）"},
        ]
        deductions = [
            {
                "stage": "第 1 层 · 移项孤立根号",
                "from_tags": ["条件1"],
                "action": f"把整数 {r} 移到等号左边，让根号单独呆在右边",
                "yields": f"推出新条件 A：x - {r} = {sp2}",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
            {
                "stage": "第 2 层 · 推出条件两边平方去根号",
                "from_tags": ["新条件A"],
                "action": f"两边同时平方：(x - {r})^2 = ({sp2})^2 = {p2}，展开并把常数移到右边",
                "yields": f"推出新条件 B：x^2 - {2 * r}x = {p2} - {r * r} = {p2 - r * r}",
                "kp": "20.2",
                "kp_name": "二次根式性质（(\\sqrt{a})^2=a）",
            },
            {
                "stage": "第 3 层 · 整体打包代入目标式",
                "from_tags": ["新条件B", "条件2"],
                "action": f"把 x^2 - {2 * r}x 当成一个整体直接替换",
                "yields": f"原式 = (x^2 - {2 * r}x) + {d} = {p2 - r * r} + {d} = {ans}",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
        ]
        key_point = f"把有理数 {r} 移走后再平方，右边根号瞬间消失，左边正好自动长出题目要的 x^2 - {2 * r}x！"
        pitfall = "如果不移项直接把 x = 根号 + 整数 代进去硬展开，会出现一堆带根号的中间项，极易算丢符号。"
        tips = (
            f"这招叫「孤立根号再平方」，超好用！你看题目要你算 x^2 - {2 * r}x，刚好是 (x - {r})^2 展开的前两项，"
            f"出题老师就是故意这么配的！把 {r} 挪过去一平方，根号没了，整块直接塞进式子里，5 秒出答案。"
        )
        meta = {"type": "20.7_shift_sq", "p": p2, "r": r, "d": d, "ans": ans}

    return {
        "kp": "20.7",
        "kp_name": SUPPORTED_ALGEBRA_KPS["20.7"],
        "section": "解答题",
        "pos": "中档",
        "stem_txt": stem_tagged,
        "stem_tagged": stem_tagged,
        "conditions": conditions,
        "deductions": deductions,
        "key_point": key_point,
        "pitfalls": pitfall,
        "scholar_tips": tips,
        "answer_txt": str(ans),
        "analysis_txt": _build_plain_analysis(deductions, key_point, pitfall, tips),
        "svg_code": "",
        "meta": meta,
    }


def gen_21_5_discriminant(seed: Optional[int] = None) -> Dict[str, Any]:
    """21.5 根的判别式：逆向构造「二次项系数 ≠ 0 + Δ > 0 / ≥ 0」双陷阱含参方程。"""
    rng = random.Random(seed)
    configs = [
        (1, 2, 1),
        (2, 2, 1),
        (1, 3, 1),
        (2, 3, 3),
        (-1, 2, 1),
        (-2, 4, 2),
        (3, 4, 2),
    ]
    a, b, c = rng.choice(configs)
    strict = rng.choice([True, False])
    m_bound = a + (b * b) // c
    assert a < m_bound

    coef_txt = f"(m - {a})" if a > 0 else f"(m + {-a})"
    inner_coef = coef_txt[1:-1]
    cond_txt = "有两个不相等的实数根" if strict else "有两个实数根"
    ineq_sym = "<" if strict else "≤"
    delta_sym = ">" if strict else "≥"
    max_int = m_bound - 1 if strict else m_bound

    stem_tagged = (
        f"已知关于 x 的 [c1:一元二次方程] [c2:{coef_txt}x^2 - {2 * b}x + {c} = 0] [c3:{cond_txt}]。\n"
        f"（1）求实数 m 的取值范围；\n"
        f"（2）写出满足条件的最大整数 m 的值。"
    )
    conditions = [
        {"id": 1, "text": "题干明确限定为「一元二次方程」（最高次项系数绝对不能为 0！）"},
        {"id": 2, "text": f"方程系数：二次项系数为 {inner_coef}，一次项系数为 -{2 * b}，常数项为 {c}"},
        {"id": 3, "text": f"方程「{cond_txt}」（决定判别式 Δ {delta_sym} 0）"},
    ]
    deductions = [
        {
            "stage": "第 1 层 · 先拆隐藏文字陷阱",
            "from_tags": ["条件1", "条件2"],
            "action": "“一元二次方程”意味着二次项系数必须非零",
            "yields": f"推出新条件 A：{inner_coef} ≠ 0 ⇒ m ≠ {a}",
            "kp": "21.1",
            "kp_name": "一元二次方程定义与一般形式",
        },
        {
            "stage": "第 2 层 · 判别式列不等式",
            "from_tags": ["条件2", "条件3"],
            "action": f"由方程{cond_txt}，得 Δ = (-{2 * b})^2 - 4·{coef_txt}·{c} {delta_sym} 0",
            "yields": f"推出新条件 B：{4 * b * b} - {4 * c}{coef_txt} {delta_sym} 0 ⇒ m {ineq_sym} {m_bound}",
            "kp": "21.5",
            "kp_name": "根的判别式",
        },
        {
            "stage": "第 3 层 · 合并双约束确定最终范围与最大整数",
            "from_tags": ["新条件A", "新条件B"],
            "action": f"把 m ≠ {a} 挖去后与 m {ineq_sym} {m_bound} 取公共解集，再找最右端整数",
            "yields": f"（1）m {ineq_sym} {m_bound} 且 m ≠ {a}；（2）最大整数 m = {max_int}",
            "kp": "21.5",
            "kp_name": "根的判别式",
        },
    ]
    key_point = f"双保险同时生效：先写二次项系数 {inner_coef} ≠ 0，再写 Δ {delta_sym} 0，最后看禁用点 m = {a} 是否落在不等式解集内。"
    pitfall = f"全上海期末卷丢分率最高的坑：只顾着算 Δ {delta_sym} 0，忘了挖掉使二次项变成 0 的 m = {a}，或者把「有两个实数根（≥0）」错写成「>0」！ "
    tips = (
        f"以后只要看到题目里出现「一元二次方程」而且 x^2 前面带字母 m，别废话，草稿纸第一行先大字写下「{inner_coef} ≠ 0」！"
        f"然后再慢慢算 Δ。另外分清：说“不相等”才是 >0，没说“不相等”允许两根一样，一定要带等号 ≥0！"
    )
    return {
        "kp": "21.5",
        "kp_name": SUPPORTED_ALGEBRA_KPS["21.5"],
        "section": "解答题",
        "pos": "高频",
        "stem_txt": stem_tagged,
        "stem_tagged": stem_tagged,
        "conditions": conditions,
        "deductions": deductions,
        "key_point": key_point,
        "pitfalls": pitfall.strip(),
        "scholar_tips": tips,
        "answer_txt": f"(1) m {ineq_sym} {m_bound} 且 m ≠ {a}；(2) {max_int}",
        "analysis_txt": _build_plain_analysis(deductions, key_point, pitfall.strip(), tips),
        "svg_code": "",
        "meta": {"type": "21.5_param_delta", "a": a, "b": b, "c": c, "strict": strict, "m_bound": m_bound, "max_int": max_int},
    }


def gen_21_6_vieta(seed: Optional[int] = None) -> Dict[str, Any]:
    """21.6 韦达定理：Δ > 0 且非完全平方（逼迫必须用韦达/降次），输出五步剥洋葱思维流。"""
    rng = random.Random(seed)
    non_sq_eqs = [
        (-4, -1),
        (-6, 2),
        (-5, 2),
        (4, -2),
        (-3, -2),
        (-6, 4),
        (5, 1),
    ]
    b, c = rng.choice(non_sq_eqs)
    delta = b * b - 4 * c
    assert delta > 0
    s = -b
    p = c
    eq_str = "x^2" + _fmt_signed_term(b, "x") + _fmt_signed_term(c, "") + " = 0"
    mode = rng.choice(["sym_two", "reduce_deg"])

    if mode == "sym_two":
        v1 = s * s - 2 * p
        v2 = Fraction(s, p)
        v2_tex = _fmt_frac_tex(v2)
        stem_tagged = (
            f"已知 [c1:x_1、x_2 是方程 {eq_str} 的两个实数根]，不解方程，求：\n"
            f"（1）[c2:x_1^2 + x_2^2] 的值；\n"
            f"（2）[c3:\\frac{{1}}{{x_1}} + \\frac{{1}}{{x_2}}] 的值。"
        )
        conditions = [
            {"id": 1, "text": f"x_1、x_2 是一元二次方程 {eq_str} 的两个实数根（a = 1，b = {b}，c = {c}）"},
            {"id": 2, "text": "第（1）问所求为两根平方和 x_1^2 + x_2^2（轮换对称式）"},
            {"id": 3, "text": "第（2）问所求为两根倒数和 \\frac{1}{x_1} + \\frac{1}{x_2}（轮换对称式）"},
        ]
        deductions = [
            {
                "stage": "第 1 层 · 先验判别式 + 写韦达积木",
                "from_tags": ["条件1"],
                "action": f"先验 Δ = ({b})^2 - 4×1×({c}) = {delta} > 0，再用韦达定理 x_1 + x_2 = -\\frac{{b}}{{a}}，x_1 x_2 = \\frac{{c}}{{a}}",
                "yields": f"推出新条件 A：x_1 + x_2 = {s}，x_1 x_2 = {p}",
                "kp": "21.6",
                "kp_name": "根与系数关系·韦达定理",
            },
            {
                "stage": "第 2 层 · 推出条件代入（1）完全平方变形",
                "from_tags": ["新条件A", "条件2"],
                "action": "把 x_1^2 + x_2^2 恒等拆成 (x_1 + x_2)^2 - 2x_1 x_2",
                "yields": f"得 ({s})^2 - 2×({p}) = {s * s} - ({2 * p}) = {v1}",
                "kp": "21.6",
                "kp_name": "根与系数关系·韦达定理",
            },
            {
                "stage": "第 3 层 · 推出条件代入（2）通分转化",
                "from_tags": ["新条件A", "条件3"],
                "action": "对两分式通分：\\frac{1}{x_1} + \\frac{1}{x_2} = \\frac{x_1 + x_2}{x_1 x_2}",
                "yields": f"代入得 \\frac{{{s}}}{{{p}}} = {v2_tex}",
                "kp": "21.6",
                "kp_name": "根与系数关系·韦达定理",
            },
        ]
        key_point = "题目写明「不解方程」，就是让你把任何对称式全部改写成「x_1 + x_2」和「x_1 x_2」的组合。"
        pitfall = "最容易在 x_1 + x_2 = -\\frac{b}{a} 处忘记前面的负号，直接抄了 b 的符号导致全盘皆错！"
        tips = (
            f"遇到求 x_1^2+x_2^2 或者倒数和，根本不用求根公式去硬掰根号！"
            f"记住口诀「和要变号、积不变号」：直接读出两根和 = {s}、两根积 = {p}，平方和就背 (和)^2 - 2×积，倒数和就是 \\frac{{和}}{{积}}，十秒搞定。"
        )
        ans = f"(1) {v1}；(2) {v2_tex}"
        meta = {"type": "21.6_sym", "b": b, "c": c, "v1": v1, "v2": str(v2)}
    else:
        k = rng.choice([1, 2, 3])
        if b + k == 0:
            k += 1
        ans_val = k * s - c
        expr = "x_1^2" + _fmt_signed_term(b + k, "x_1") + _fmt_signed_term(k, "x_2")
        stem_tagged = (
            f"已知 [c1:x_1、x_2 是方程 {eq_str} 的两个实数根]，"
            f"利用“根的定义降次 + 韦达定理”，求 [c2:{expr}] 的值。"
        )
        conditions = [
            {"id": 1, "text": f"x_1、x_2 均满足方程 {eq_str}，即既可用根代入，又可用韦达定理"},
            {"id": 2, "text": f"目标式 {expr} 只含 x_1^2 不含 x_2^2，是一个「不对称式」"},
        ]
        deductions = [
            {
                "stage": "第 1 层 · 用根的定义把二次降成一次",
                "from_tags": ["条件1"],
                "action": f"因为 x_1 是方程的根，代回原方程得 x_1^2 {_fmt_signed_term(b, 'x_1')} {_fmt_signed_term(c, '')} = 0",
                "yields": f"推出新条件 A（降次公式）：x_1^2 {_fmt_signed_term(b, 'x_1')} = {-c}",
                "kp": "21.1",
                "kp_name": "一元二次方程根的定义",
            },
            {
                "stage": "第 2 层 · 韦达定理备好两根之和",
                "from_tags": ["条件1"],
                "action": f"先验 Δ = {delta} > 0，再用韦达定理求两根之和",
                "yields": f"推出新条件 B：x_1 + x_2 = {s}",
                "kp": "21.6",
                "kp_name": "根与系数关系·韦达定理",
            },
            {
                "stage": "第 3 层 · 拆项汇合双条件秒杀",
                "from_tags": ["新条件A", "新条件B", "条件2"],
                "action": f"把目标式拆出和原方程一样的前两项：(x_1^2 {_fmt_signed_term(b, 'x_1')}) + {k}(x_1 + x_2)",
                "yields": f"代入得 ({-c}) + {k}×({s}) = {ans_val}",
                "kp": "21.6",
                "kp_name": "根与系数关系·韦达定理",
            },
        ]
        key_point = "看到只出现一个根的平方（非对称式），立刻用“方程本身”把 x_1^2 打包降成常数，剩下的自动凑出 x_1 + x_2！"
        pitfall = "很多同学死脑筋想硬配 (x_1+x_2)^2，结果越拆越乱；记住：见到单边平方，第一反应永远是「代回原方程降次」！ "
        tips = (
            f"这题是上海期末最爱考的“降次 + 韦达”组合拳！诀窍就一句话：谁带平方就把它代回原方程换掉，"
            f"你看把 x_1^2 {_fmt_signed_term(b, 'x_1')} 整坨换成 {-c} 之后，剩下的正好是 {k}(x_1+x_2)，韦达一塞秒出 {ans_val}！"
        )
        ans = str(ans_val)
        meta = {"type": "21.6_reduce", "b": b, "c": c, "k": k, "ans": ans_val}

    return {
        "kp": "21.6",
        "kp_name": SUPPORTED_ALGEBRA_KPS["21.6"],
        "section": "解答题",
        "pos": "中档",
        "stem_txt": stem_tagged,
        "stem_tagged": stem_tagged,
        "conditions": conditions,
        "deductions": deductions,
        "key_point": key_point,
        "pitfalls": pitfall.strip(),
        "scholar_tips": tips,
        "answer_txt": ans,
        "analysis_txt": _build_plain_analysis(deductions, key_point, pitfall.strip(), tips),
        "svg_code": "",
        "meta": meta,
    }


def gen_21_2_quadratic_solve(seed: Optional[int] = None) -> Dict[str, Any]:
    """21.2 一元二次方程解法与矩形步道平移应用（五步剥洋葱版）。"""
    rng = random.Random(seed)
    L = rng.choice([24, 28, 30, 32, 36])
    W = rng.choice([16, 18, 20, 22])
    x_ans = rng.choice([2, 3, 4])
    S = (L - x_ans) * (W - x_ans)
    other_root = L + W - x_ans
    assert other_root > W

    stem_tagged = (
        f"某社区有一块 [c1:长 {L} m、宽 {W} m 的矩形草坪]，计划在内部修筑 [c2:一横一纵两条宽均为 x m 的垂直步道]，"
        f"使 [c3:剩余草坪的面积恰好为 {S} m^2]，求步道的宽度 x。"
    )
    conditions = [
        {"id": 1, "text": f"原矩形长 {L} m、宽 {W} m（因此步道宽 x 必须满足 0 < x < {W}）"},
        {"id": 2, "text": "内部修一横一纵两条等宽 x m 的交叉步道（交叉处若分开减容易多减一次 x^2）"},
        {"id": 3, "text": f"剩余草坪总面积 = {S} m^2"},
    ]
    deductions = [
        {
            "stage": "第 1 层 · 几何平移巧拼整块矩形",
            "from_tags": ["条件1", "条件2"],
            "action": "把横步道平移到最下边、竖步道平移到最右边，剩余 4 块草坪无缝拼成一个完整新矩形",
            "yields": f"推出新条件 A：剩余草坪新长 = ({L} - x) m，新宽 = ({W} - x) m",
            "kp": "21.8",
            "kp_name": "一元二次方程实际应用",
        },
        {
            "stage": "第 2 层 · 面积相等列方程并因式分解",
            "from_tags": ["新条件A", "条件3"],
            "action": f"列方程 ({L} - x)({W} - x) = {S} ⇒ 整理为 x^2 - {L + W}x + {L * W - S} = 0",
            "yields": f"推出新条件 B：十字相乘 (x - {x_ans})(x - {other_root}) = 0 ⇒ x_1 = {x_ans}，x_2 = {other_root}",
            "kp": "21.2",
            "kp_name": "解一元二次方程（因式分解法）",
        },
        {
            "stage": "第 3 层 · 结合现实边界舍去不合题意之根",
            "from_tags": ["条件1", "新条件B"],
            "action": f"检验步道宽必须小于草坪原宽 {W} m，比较两根大小",
            "yields": f"x_2 = {other_root} > {W}（超出草坪宽度，舍去），唯一正解 x = {x_ans} m",
            "kp": "21.8",
            "kp_name": "一元二次方程实际应用",
        },
    ]
    key_point = "「把路挤到边上去」——平移后彻底绕开十字路口重叠面积 x^2 的重复扣除，一步写出 ({L}-x)({W}-x) = S！"
    pitfall = "两大扣分重灾区：① 用总面积减去横路和竖路时忘了加回重叠的 x^2；② 算出两个正根后忘了写「检验并舍去大于宽的根」！ "
    tips = (
        f"修路题记住四个字「路挤到边」！想象把横竖两条路推到草坪最边角，剩下的草坪就是一整块长 {L}-x、宽 {W}-x 的大矩形，"
        f"方程一行写完。解完两个正数别高兴太早，看一眼宽才 {W} 米，{other_root} 米的路比草坪还宽，划掉它就拿满分！"
    )
    return {
        "kp": "21.2",
        "kp_name": SUPPORTED_ALGEBRA_KPS["21.2"],
        "section": "解答题",
        "pos": "高频",
        "stem_txt": stem_tagged,
        "stem_tagged": stem_tagged,
        "conditions": conditions,
        "deductions": deductions,
        "key_point": key_point,
        "pitfalls": pitfall.strip(),
        "scholar_tips": tips,
        "answer_txt": f"{x_ans} m",
        "analysis_txt": _build_plain_analysis(deductions, key_point, pitfall.strip(), tips),
        "svg_code": "",
        "meta": {"type": "21.2_rect_road", "L": L, "W": W, "x": x_ans, "S": S, "other_root": other_root},
    }


def generate_practice_question(kp: str, seed: Optional[int] = None) -> Dict[str, Any]:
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
