# -*- coding: utf-8 -*-
"""基于本机 1,325 道上海新八上历年真题考频聚类提炼的 31 道高频细分子考法母题（纯原创重构、无版权风险、100% 沪教新八上 0 超纲）。

目标：让全库从 105 题扩充至 136 题，其中最高频且最易失分的 13 个核心考点
（19.3 / 20.4 / 20.7 / 21.5 / 21.6 / 21.8 / 21.11 / 22.1 / 22.3 / 22.5 / 22.6 / 22.8 / 22.9）
均达到 5~6 道不同细分考法与题型（选择/填空/解答），大幅提升错题同考法匹配精度。
"""
from typing import Dict, List

from kp_bank_105 import _mk

_KP_META = {
    "19.3": ("无理数与实数分类", "第19章 实数"),
    "20.4": ("分母有理化·有理化因式", "第20章 二次根式"),
    "20.7": ("二次根式混合运算与化简求值", "第20章 二次根式"),
    "21.5": ("根的判别式", "第21章 一元二次方程"),
    "21.6": ("根与系数关系·韦达定理", "第21章 一元二次方程"),
    "21.8": ("一元二次方程实际应用", "第21章 一元二次方程"),
    "21.11": ("解一元二次方程（通用/综合）", "第21章 一元二次方程"),
    "22.1": ("直角三角形性质（锐角互余·斜边中线）", "第22章 直角三角形"),
    "22.3": ("勾股定理", "第22章 直角三角形"),
    "22.5": ("角平分线性质与判定·内心", "第22章 直角三角形"),
    "22.6": ("全等三角形·HL", "第22章 直角三角形"),
    "22.8": ("等腰·等边三角形", "第22章 直角三角形"),
    "22.9": ("轨迹·尺规作图·折叠", "第22章 直角三角形"),
}

_KP_SHORT = {
    "19.3": "无理数与实数分类", "20.3": "同类二次根式加减", "20.4": "分母有理化",
    "20.7": "二次根式混合运算", "21.1": "一元二次方程概念", "21.2": "因式分解法解方程",
    "21.5": "根的判别式", "21.6": "韦达定理", "21.8": "一元二次方程应用",
    "21.11": "解一元二次方程综合", "22.1": "直角三角形性质", "22.3": "勾股定理",
    "22.4": "垂直平分线", "22.5": "角平分线与内心", "22.6": "全等三角形·HL",
    "22.8": "等腰·等边三角形", "22.9": "轨迹·尺规作图·折叠",
}


def _mk_q(
    qid: str,
    kp: str,
    section: str,
    num: int,
    exam: str,
    stem: str,
    stem_tagged: str,
    answer: str,
    key_point: str,
    conditions: List[Dict],
    deductions: List[Dict],
    pitfalls: str,
    scholar_tips: str,
) -> Dict:
    kp_name, chapter = _KP_META[kp]
    conds = [c["text"] for c in conditions]
    steps = []
    for d in deductions:
        uses = [int(u[1:]) for u in (d.get("uses") or []) if u.startswith("c") and u[1:].isdigit()]
        ref_kp = (d.get("kp_refs") or [kp])[0]
        steps.append((
            d["stage"],
            uses,
            d["action"],
            d["yields"],
            ref_kp,
            _KP_SHORT.get(ref_kp, kp_name),
        ))
    # 还原 r"...\n..." 里的换行符，同时确保 stem_txt 与 rich.stem_tagged 严格使用真实完整题干（绝不混入解题提示！）
    clean_stem = stem.replace("\\n", "\n")
    # 仅当条件原文在真实题干中精确出现时才自动加荧光笔 [c1:] 标签，避免破坏原题干
    safe_tagged = clean_stem
    for idx, cond_txt in enumerate(conds[:3], start=1):
        # 提取简短数学或中文短语（不含括号注释/推导箭头）
        cand = cond_txt.split("（")[0].split("⇒")[0].strip()
        if 3 <= len(cand) <= 28 and cand in safe_tagged and f"[c" not in cand:
            safe_tagged = safe_tagged.replace(cand, f"[c{idx}:{cand}]", 1)
    item = _mk(
        qid=qid,
        kp=kp,
        kp_name=kp_name,
        chapter=chapter,
        section=section,
        num=num,
        source_tag=exam,
        stem_tagged=safe_tagged,
        answer_txt=answer,
        conds=conds,
        steps=steps,
        key_point=key_point,
        pitfalls=pitfalls,
        scholar_tips=scholar_tips,
    )
    item["stem_txt"] = clean_stem
    return item


EXTRA_HIGHFREQ_31: List[Dict] = [
    # ==================== 19.3 无理数与实数分类 (+2 -> 5题) ====================
    _mk_q(
        qid="Q_REC_193_04",
        kp="19.3",
        section="填空题",
        num=11,
        exam="上海八上期末高频填空 · 数轴上画弧定位无理数点（实数与数轴一一对应）",
        stem="如图，在数轴上点 A 表示 1，过点 A 作数轴的垂线 AB，使 AB = 2，以原点 O 为圆心、OB 长为半径画弧，交数轴正半轴于点 C，则点 C 表示的实数是 ______。",
        stem_tagged="在数轴上 [c1:点 A 表示 1]，[c2:AB ⊥ 数轴且 AB = 2]，[c3:以 O 为圆心、OB 为半径画弧交正半轴于 C]，则点 C 表示的实数是 ______。",
        answer=r"\sqrt{5}",
        key_point="实数与数轴上的点一一对应，利用直角三角形勾股定理在数轴上作出无理数点。",
        conditions=[
            {"id": "c1", "text": "OA = 1"},
            {"id": "c2", "text": "AB ⊥ OA 且 AB = 2"},
            {"id": "c3", "text": "OC = OB 且 C 在正半轴"},
        ],
        deductions=[
            {"stage": "算半径", "uses": ["c1", "c2"], "action": "在 Rt△OAB 中用勾股定理求斜边 OB", "yields": r"OB = \sqrt{1² + 2²} = \sqrt{5}", "kp_refs": ["22.3"]},
            {"stage": "定坐标", "uses": ["c3"], "action": "同圆半径相等且点 C 在正半轴", "yields": r"OC = \sqrt{5}，点 C 表示 \sqrt{5}", "kp_refs": ["19.3"]},
        ],
        pitfalls=r"若题目问“交数轴负半轴于点 D”，结果必须带负号 -\sqrt{5}；若圆心不是原点（如以表示 1 的点为圆心），要写 1 ± \sqrt{5}！",
        scholar_tips="见到“以某点为圆心画弧交数轴”，立刻记公式：目标点坐标 = 圆心坐标 ± 半径（向右加、向左减）。",
    ),
    _mk_q(
        qid="Q_REC_193_05",
        kp="19.3",
        section="选择题",
        num=2,
        exam="上海八上期末概念辨析 · 有理数与无理数的运算性质判断",
        stem="下列关于有理数与无理数运算的说法中，一定正确的是（  ）\n(A) 两个无理数的和一定是无理数　　(B) 两个无理数的积一定是无理数\n(C) 有理数与无理数的积一定是无理数　　(D) 非零有理数与无理数的积一定是无理数",
        stem_tagged="判断下列运算说法 [c1:一定正确] 的是：(A) 两无理数之和；(B) 两无理数之积；(C) [c2:有理数（可能为 0！）× 无理数]；(D) [c3:非零有理数 × 无理数]。",
        answer="D",
        key_point="举反例排错法验证实数运算封闭性，严防有理数取 0 的特殊反例。",
        conditions=[
            {"id": "c1", "text": "要求“一定正确”，有一个反例即错"},
            {"id": "c2", "text": "0 是有理数"},
            {"id": "c3", "text": "非零有理数 × 无理数"},
        ],
        deductions=[
            {"stage": "举反例排 A/B", "uses": ["c1"], "action": r"取 \sqrt{2} 与 -\sqrt{2}", "yields": r"和为 0、积为 -2 均为有理数，故 A、B 错", "kp_refs": ["19.3"]},
            {"stage": "0 陷阱排 C", "uses": ["c2"], "action": r"取有理数 0 与无理数 \sqrt{2}", "yields": r"0 × \sqrt{2} = 0 是有理数，故 C 错", "kp_refs": ["19.3"]},
            {"stage": "定 D", "uses": ["c3"], "action": "非零有理数乘无理数（反证法：若积为有理数则商也为有理数矛盾）", "yields": "一定为无理数，选 D", "kp_refs": ["19.3"]},
        ],
        pitfalls="最容易误选 C，忘记 0 也是有理数！",
        scholar_tips=r"实数概念判断题百试百灵的 3 个反例王牌：0、一对相反无理数（\sqrt{2} 与 -\sqrt{2}）、\sqrt{2} × \sqrt{2} = 2。",
    ),

    # ==================== 20.4 分母有理化·有理化因式 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_204_04",
        kp="20.4",
        section="填空题",
        num=12,
        exam="上海八上期末必考填空 · 倒数有理化法比较双根式大小",
        stem=r"比较大小：\sqrt{7} - \sqrt{6} ______ \sqrt{6} - \sqrt{5}（填“>”“<”或“=”）。",
        stem_tagged=r"比较 [c1:\sqrt{7} - \sqrt{6}] 与 [c2:\sqrt{6} - \sqrt{5}] 的大小。",
        answer="<",
        key_point="分子有理化（倒数法）：将差型根式化为分子为 1 的分式再比较分母大小。",
        conditions=[
            {"id": "c1", "text": r"左式 \sqrt{7} - \sqrt{6}（两被开方数差为 1）"},
            {"id": "c2", "text": r"右式 \sqrt{6} - \sqrt{5}（两被开方数差为 1）"},
        ],
        deductions=[
            {"stage": "分子有理化", "uses": ["c1", "c2"], "action": "分子分母同乘各自共轭因式", "yields": r"\sqrt{7} - \sqrt{6} = \frac{1}{\sqrt{7} + \sqrt{6}}，\sqrt{6} - \sqrt{5} = \frac{1}{\sqrt{6} + \sqrt{5}}", "kp_refs": ["20.4"]},
            {"stage": "比分母定大小", "uses": ["c1", "c2"], "action": r"正数分母越大分数值越小", "yields": r"\sqrt{7} + \sqrt{6} > \sqrt{6} + \sqrt{5} > 0 ⇒ \sqrt{7} - \sqrt{6} < \sqrt{6} - \sqrt{5}", "kp_refs": ["20.4"]},
        ],
        pitfalls="切忌凭感觉以为“数字越大差越大”，平方根增长越来越慢，所以反而更小！",
        scholar_tips=r"遇到 \sqrt{n+1} - \sqrt{n} 比大小，立刻改写成 \frac{1}{\sqrt{n+1} + \sqrt{n}}，n 越大值越小！",
    ),
    _mk_q(
        qid="Q_REC_204_05",
        kp="20.4",
        section="解答题",
        num=20,
        exam="上海八上期末高频解答 · 先分母有理化再代入求代数式的值",
        stem=r"已知 a = \frac{1}{2 - \sqrt{3}}，求代数式 a² - 4a + 5 的值。",
        stem_tagged=r"已知 [c1:a = \frac{1}{2 - \sqrt{3}}]，求 [c2:a² - 4a + 5] 的值。",
        answer="4",
        key_point=r"先分母有理化得 a = 2 + \sqrt{3}，再移项平方降次或配成 (a - 2)² + 1 秒算。",
        conditions=[
            {"id": "c1", "text": r"a = \frac{1}{2 - \sqrt{3}}"},
            {"id": "c2", "text": "目标代数式 a² - 4a + 5"},
        ],
        deductions=[
            {"stage": "分母有理化", "uses": ["c1"], "action": r"分子分母同乘 2 + \sqrt{3}", "yields": r"a = \frac{2 + \sqrt{3}}{4 - 3} = 2 + \sqrt{3}", "kp_refs": ["20.4"]},
            {"stage": "配方整体代入", "uses": ["c1", "c2"], "action": r"由 a - 2 = \sqrt{3}，将目标式配方为 (a - 2)² + 1", "yields": r"(\sqrt{3})² + 1 = 3 + 1 = 4", "kp_refs": ["20.7"]},
        ],
        pitfalls=r"千万别直接把 \frac{1}{2-\sqrt{3}} 硬代进平方，极易算错；化简后再配方三秒出答案。",
        scholar_tips=r"有理化得 a = m ± \sqrt{n} 后，看到二次多项式立刻往 (a - m)² = n 上靠！",
    ),
    _mk_q(
        qid="Q_REC_204_06",
        kp="20.4",
        section="选择题",
        num=3,
        exam="上海八上期末常考选择 · 判断单项/多项根式最简有理化因式",
        stem=r"下列各组二次根式中，互为有理化因式的一组是（  ）\n(A) \sqrt{a} + \sqrt{b} 与 \sqrt{a} + \sqrt{b}　　(B) 2\sqrt{3} - 3\sqrt{2} 与 2\sqrt{3} + 3\sqrt{2}\n(C) \sqrt{x - 1} 与 \sqrt{x + 1}　　(D) \sqrt{2} + 1 与 \sqrt{2} + 2",
        stem_tagged=r"判断 [c1:乘积不含根号（互为有理化因式）] 的一组：(A) 同号相加；(B) [c2:(2\sqrt{3} - 3\sqrt{2})(2\sqrt{3} + 3\sqrt{2})]；(C) 根号内异号；(D) 常数不同。",
        answer="B",
        key_point=r"两个含二次根式的代数式相乘，积不含二次根式，则互为有理化因式（a\sqrt{x}+b\sqrt{y} 与 a\sqrt{x}-b\sqrt{y}）。",
        conditions=[
            {"id": "c1", "text": "互为有理化因式 ⇔ 乘积不含根号"},
            {"id": "c2", "text": r"(2\sqrt{3} - 3\sqrt{2})(2\sqrt{3} + 3\sqrt{2})"},
        ],
        deductions=[
            {"stage": "平方差检验", "uses": ["c1", "c2"], "action": "逐项计算乘积", "yields": r"B 项乘积 = (2\sqrt{3})² - (3\sqrt{2})² = 12 - 18 = -6（不含根号），A/C/D 乘积仍含根号，选 B", "kp_refs": ["20.4"]},
        ],
        pitfalls=r"不要把 (C) \sqrt{x-1} 与 \sqrt{x+1} 误认成共轭因式，它们乘积是 \sqrt{x²-1}，仍然带根号！",
        scholar_tips="口诀：根号外一加一减用平方差，根号里一加一减不行！",
    ),

    # ==================== 20.7 二次根式混合运算与化简求值 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_207_04",
        kp="20.7",
        section="填空题",
        num=18,
        exam="上海八上期末#18高频失分位 · 含负根号系数的一元一次不等式变号",
        stem=r"不等式 (\sqrt{3} - 2)x < 1 的解集是 ______。",
        stem_tagged=r"解不等式 [c1:(\sqrt{3} - 2)x < 1]，先判断系数 [c2:\sqrt{3} - 2] 的正负性。",
        answer=r"x > -2 - \sqrt{3}",
        key_point="除以含根号的负数系数时，不等号方向必须翻转，再对右侧分母有理化。",
        conditions=[
            {"id": "c1", "text": r"不等式 (\sqrt{3} - 2)x < 1"},
            {"id": "c2", "text": r"系数 \sqrt{3} - 2 < 0（因为 \sqrt{3} < \sqrt{4} = 2）"},
        ],
        deductions=[
            {"stage": "判号变向", "uses": ["c1", "c2"], "action": r"因为 \sqrt{3} - 2 < 0，两边同除负数必须翻转不等号", "yields": r"x > \frac{1}{\sqrt{3} - 2}", "kp_refs": ["20.7"]},
            {"stage": "分母有理化", "uses": ["c2"], "action": r"分子分母同乘 (\sqrt{3} + 2)", "yields": r"x > \frac{\sqrt{3} + 2}{3 - 4} = -2 - \sqrt{3}", "kp_refs": ["20.4"]},
        ],
        pitfalls=r"两大连环扣分坑：① 没看出 \sqrt{3} - 2 是负数导致忘记变号；② 没分母有理化或漏乘负号。",
        scholar_tips="见到 (a - b)x < c 含根号不等式，第一步永远先比大小标“正/负”，是负就立刻圈出不等号翻面！",
    ),
    _mk_q(
        qid="Q_REC_207_05",
        kp="20.7",
        section="解答题",
        num=19,
        exam="上海八上期末#19计算固定位 · 根式乘除、零次幂与绝对值混合运算",
        stem=r"计算：\sqrt{24} ÷ \sqrt{3} - |\sqrt{2} - 2| + (\sqrt{5} - 1)^0 - \sqrt{\frac{1}{2}} × 4。",
        stem_tagged=r"计算 [c1:\sqrt{24} ÷ \sqrt{3}] - [c2:|\sqrt{2} - 2|] + [c3:(\sqrt{5} - 1)^0] - [c4:\sqrt{\frac{1}{2}} × 4]。",
        answer=r"\sqrt{2} - 1",
        key_point="分块化简：根式除法先合并被开方数、去绝对值先判正负、非零数零次幂为 1、分母有理化。",
        conditions=[
            {"id": "c1", "text": r"\sqrt{24} ÷ \sqrt{3} = \sqrt{8} = 2\sqrt{2}"},
            {"id": "c2", "text": r"|\sqrt{2} - 2| = 2 - \sqrt{2}（因 \sqrt{2} < 2）"},
            {"id": "c3", "text": r"(\sqrt{5} - 1)^0 = 1"},
            {"id": "c4", "text": r"\sqrt{\frac{1}{2}} × 4 = 2\sqrt{2}"},
        ],
        deductions=[
            {"stage": "逐项化简", "uses": ["c1", "c2", "c3", "c4"], "action": "四块分别化为最简形式并注意减号括号", "yields": r"2\sqrt{2} - (2 - \sqrt{2}) + 1 - 2\sqrt{2}", "kp_refs": ["20.7"]},
            {"stage": "去括号合并", "uses": ["c1", "c2", "c3", "c4"], "action": r"展开 - (2 - \sqrt{2}) = -2 + \sqrt{2} 再合并同类根式", "yields": r"(2 + 1 - 2)\sqrt{2} + (-2 + 1) = \sqrt{2} - 1", "kp_refs": ["20.3"]},
        ],
        pitfalls=r"减号后面的绝对值 -(2 - \sqrt{2}) 极易漏写括号算成 -2 - \sqrt{2}！",
        scholar_tips="混合计算题一步不跳：去绝对值先套括号，最后一步再统一去括号合并！",
    ),
    _mk_q(
        qid="Q_REC_207_06",
        kp="20.7",
        section="解答题",
        num=20,
        exam="上海八上期末高频化简求值 · 共轭双根式与对称代数式",
        stem=r"已知 x = \sqrt{3} + 1，y = \sqrt{3} - 1，求下列代数式的值：\n(1) x² - y²；\n(2) x² - xy + y²。",
        stem_tagged=r"已知共轭根式 [c1:x = \sqrt{3} + 1，y = \sqrt{3} - 1]，求 [c2:(1) x² - y²] 与 [c3:(2) x² - xy + y²]。",
        answer=r"(1) 4\sqrt{3}；(2) 6",
        key_point="见到共轭根式先算 x + y、x - y、xy 三个基础积和，再把代数式因式分解或配方转化。",
        conditions=[
            {"id": "c1", "text": r"x = \sqrt{3} + 1，y = \sqrt{3} - 1"},
            {"id": "c2", "text": "x² - y² = (x + y)(x - y)"},
            {"id": "c3", "text": "x² - xy + y² = (x + y)² - 3xy"},
        ],
        deductions=[
            {"stage": "先算和差积", "uses": ["c1"], "action": "算出 x + y、x - y 与 xy", "yields": r"x + y = 2\sqrt{3}，x - y = 2，xy = 3 - 1 = 2", "kp_refs": ["20.7"]},
            {"stage": "整体代入", "uses": ["c2", "c3"], "action": "用平方差与完全平方变形代入", "yields": r"(1) 2\sqrt{3} × 2 = 4\sqrt{3}；(2) (2\sqrt{3})² - 3 × 2 = 12 - 6 = 6", "kp_refs": ["20.7"]},
        ],
        pitfalls="第 (2) 问把 (x+y)² 展开时注意中间是 +2xy，要变成 -xy 必须减 3xy 而不是减 xy！",
        scholar_tips="看见 x、y 一加一减共轭根式，不要直接平方，永远先写三件套：x+y、x-y、xy！",
    ),

    # ==================== 21.5 根的判别式 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_215_04",
        kp="21.5",
        section="解答题",
        num=21,
        exam="上海八上期末必考证明 · 判别式配方证明方程恒有两不等实根",
        stem="已知关于 x 的方程 x² - (m + 2)x + m = 0。\n(1) 求证：无论 m 取何实数，该方程总有两个不相等的实数根；\n(2) 若该方程的一个根为 2，求 m 的值及另一个根。",
        stem_tagged="关于 x 的方程 [c1:x² - (m + 2)x + m = 0]，(1) 证明 [c2:无论 m 取何值总有两个不相等实根]；(2) 若 [c3:一个根为 2]，求 m 与另一根。",
        answer="(1) 见证明（Δ = m² + 4 > 0）；(2) m = 0，另一根为 0",
        key_point="将 Δ 化简配成“完全平方式 + 正数”恒大于 0；已知一根代入求参再用韦达/因式分解求另一根。",
        conditions=[
            {"id": "c1", "text": "a = 1，b = -(m + 2)，c = m"},
            {"id": "c2", "text": "恒有两不等实根 ⇔ Δ > 0 对任意实数 m 恒成立"},
            {"id": "c3", "text": "x = 2 是方程的根"},
        ],
        deductions=[
            {"stage": "算 Δ 并配方", "uses": ["c1", "c2"], "action": "展开 Δ = b² - 4ac", "yields": "Δ = (m + 2)² - 4m = m² + 4m + 4 - 4m = m² + 4 ≥ 4 > 0，故恒有两不等实根", "kp_refs": ["21.5"]},
            {"stage": "代入求参", "uses": ["c1", "c3"], "action": "把 x = 2 代入原方程", "yields": "4 - 2(m + 2) + m = 0 ⇒ -m = 0 ⇒ m = 0；原方程化为 x² - 2x = 0，另一根为 0", "kp_refs": ["21.1"]},
        ],
        pitfalls="证明恒大于 0 时，不能只写“显然大于 0”，必须明确写出“因为 m² ≥ 0，所以 m² + 4 ≥ 4 > 0”才能拿满步骤分！",
        scholar_tips="见到“无论 m 取何值总有实根”，立刻算 Δ 并把它配成 (m + p)² + q 的形式！",
    ),
    _mk_q(
        qid="Q_REC_215_05",
        kp="21.5",
        section="选择题",
        num=5,
        exam="上海八上期末终极隐蔽坑 · “方程有实数根”（未限定一元二次！）分类讨论",
        stem="若关于 x 的方程 (a - 2)x² - 4x + 2 = 0 有实数根，则实数 a 满足的条件是（  ）\n(A) a ≤ 4　　(B) a ≤ 4 且 a ≠ 2\n(C) a < 4　　(D) a < 4 且 a ≠ 2",
        stem_tagged="若关于 x 的 [c1:方程（未写“一元二次”！）] [c2:(a - 2)x² - 4x + 2 = 0] [c3:有实数根]，求实数 a 满足的条件。",
        answer="A",
        key_point="题目只说“方程”而非“一元二次方程”时，必须分 a - 2 = 0（退化为一元一次方程）与 a - 2 ≠ 0（一元二次方程）两类讨论并求并集！",
        conditions=[
            {"id": "c1", "text": "题干写“方程”，允许二次项系数为 0"},
            {"id": "c2", "text": "二次项系数为 a - 2"},
            {"id": "c3", "text": "有实数根（包含 1 个根或 2 个根）"},
        ],
        deductions=[
            {"stage": "情况一：a = 2", "uses": ["c1", "c2"], "action": "当 a - 2 = 0 即 a = 2 时代入方程", "yields": r"方程退化为 -4x + 2 = 0，有唯一实根 x = \frac{1}{2}，符合题意！", "kp_refs": ["21.5"]},
            {"stage": "情况二：a ≠ 2", "uses": ["c2", "c3"], "action": "此时为一元二次方程，需 Δ ≥ 0", "yields": "Δ = (-4)² - 8(a - 2) = 32 - 8a ≥ 0 ⇒ a ≤ 4 且 a ≠ 2", "kp_refs": ["21.5"]},
            {"stage": "合并两类", "uses": ["c1", "c3"], "action": "把 a = 2 与 a ≤ 4 且 a ≠ 2 取并集", "yields": "最终 a ≤ 4（a = 2 恰好补上断点），选 A！", "kp_refs": ["21.5"]},
        ],
        pitfalls="90% 的学生按习惯误选 (B) a ≤ 4 且 a ≠ 2，直接掉坑！一定要看清题干有没有“一元二次”四个字！",
        scholar_tips="审题红笔圈字：看到“一元二次方程”写首项≠0；只看到“方程”必须分首项=0 和首项≠0 两类讨论！",
    ),
    _mk_q(
        qid="Q_REC_215_06",
        kp="21.5",
        section="解答题",
        num=22,
        exam="上海八上期末几何代数联考 · 判别式与等腰三角形分类讨论",
        stem="已知等腰三角形 ABC 的一边长为 4，另外两边的长恰好是关于 x 的方程 x² - 6x + m = 0 的两个实数根，求 m 的值。",
        stem_tagged="[c1:等腰 △ABC 一边长为 4]，另外两边是 [c2:x² - 6x + m = 0 的两个实根]，求 m。",
        answer="8 或 9",
        key_point="分“4 是腰（x = 4 为方程的一个根）”和“4 是底（方程有两相等实根 Δ = 0）”两类讨论，并用三角形三边关系检验！",
        conditions=[
            {"id": "c1", "text": "等腰三角形有一条边为 4"},
            {"id": "c2", "text": "另两边为方程 x² - 6x + m = 0 的两根 x₁、x₂"},
        ],
        deductions=[
            {"stage": "类 1：4 为底边", "uses": ["c1", "c2"], "action": "另两腰相等 ⇒ Δ = 0", "yields": "Δ = 36 - 4m = 0 ⇒ m = 9；此时两腰为 3、3，因 3 + 3 > 4 能构成三角形，保留！", "kp_refs": ["21.5", "22.8"]},
            {"stage": "类 2：4 为腰长", "uses": ["c1", "c2"], "action": "方程必有一根为 4，代入求 m 及另一根", "yields": "16 - 24 + m = 0 ⇒ m = 8；另一根为 6 - 4 = 2，三边 4、4、2 满足 2 + 4 > 4，保留！", "kp_refs": ["21.6", "22.8"]},
        ],
        pitfalls="算完两种情况后，必须检验三边关系（两边之和 > 第三边）！有时有一类会因不成三角形被舍去。",
        scholar_tips="“等腰三角形 + 一元二次方程两根”永远走两步：① 已知边作底 → Δ=0；② 已知边作腰 → 代入方程；最后双双验三边！",
    ),

    # ==================== 21.6 根与系数关系·韦达定理 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_216_04",
        kp="21.6",
        section="填空题",
        num=15,
        exam="上海八上期末#15高频填空 · 已知一根利用韦达定理秒求另一根与参数",
        stem="已知 x = 3 是关于 x 的一元二次方程 x² - 5x + c = 0 的一个实数根，则方程的另一个根是 ______，c = ______。",
        stem_tagged="已知 [c1:x₁ = 3] 是 [c2:x² - 5x + c = 0] 的一根，用韦达定理求另一根 x₂ 与 c。",
        answer="2；6",
        key_point="由两根之和 x₁ + x₂ = 5 直接口算另一根 x₂ = 2，再由两根之积 c = x₁x₂ = 6。",
        conditions=[
            {"id": "c1", "text": "x₁ = 3"},
            {"id": "c2", "text": "a = 1，b = -5，常数项为 c"},
        ],
        deductions=[
            {"stage": "两根和求另一根", "uses": ["c1", "c2"], "action": r"利用 x₁ + x₂ = -\frac{b}{a} = 5", "yields": "x₂ = 5 - 3 = 2", "kp_refs": ["21.6"]},
            {"stage": "两根积求 c", "uses": ["c1", "c2"], "action": r"利用 x₁x₂ = \frac{c}{a} = c", "yields": "c = 3 × 2 = 6", "kp_refs": ["21.6"]},
        ],
        pitfalls="最常见错误是忘记两根和带负号（写成 x₁ + x₂ = -5）。",
        scholar_tips="已知一根求另一根，用韦达定理比代入再重新解方程快三倍！",
    ),
    _mk_q(
        qid="Q_REC_216_05",
        kp="21.6",
        section="解答题",
        num=21,
        exam="上海八上期末第一隐形陷阱 · 韦达定理求参后必须回代 Δ ≥ 0 验根舍增",
        stem="已知关于 x 的一元二次方程 x² - 2kx + k² - k + 1 = 0 有两个实数根 x₁、x₂，若 x₁² + x₂² = 10，求实数 k 的值。",
        stem_tagged="[c1:方程 x² - 2kx + k² - k + 1 = 0 有两实根 x₁、x₂]（隐含 [c2:Δ ≥ 0]），且 [c3:x₁² + x₂² = 10]，求 k。",
        answer="2",
        key_point="利用 x₁² + x₂² = (x₁ + x₂)² - 2x₁x₂ 列出关于 k 的方程，解出 k₁ = 2、k₂ = -3 后必须用 Δ = 4k - 4 ≥ 0 舍去 k = -3！",
        conditions=[
            {"id": "c1", "text": "x₁ + x₂ = 2k，x₁x₂ = k² - k + 1"},
            {"id": "c2", "text": "两实根存在前提：Δ = (-2k)² - 4(k² - k + 1) = 4k - 4 ≥ 0 ⇒ k ≥ 1"},
            {"id": "c3", "text": "x₁² + x₂² = 10"},
        ],
        deductions=[
            {"stage": "先定 Δ 门槛", "uses": ["c2"], "action": "先算出判别式非负条件", "yields": "Δ = 4k - 4 ≥ 0 ⇒ k ≥ 1", "kp_refs": ["21.5"]},
            {"stage": "韦达列方程求解", "uses": ["c1", "c3"], "action": "代入 (x₁ + x₂)² - 2x₁x₂ = 10", "yields": "4k² - 2(k² - k + 1) = 10 ⇒ 2k² + 2k - 12 = 0 ⇒ (k + 3)(k - 2) = 0 ⇒ k₁ = 2，k₂ = -3", "kp_refs": ["21.6"]},
            {"stage": "回代 Δ 舍伪解", "uses": ["c2"], "action": "用 k ≥ 1 逐一检验两解", "yields": "k = -3 不满足 k ≥ 1（此时 Δ = -16 < 0 无实根）舍去，最终 k = 2", "kp_refs": ["21.5"]},
        ],
        pitfalls="韦达定理求参题 90% 都会藏一个让 Δ < 0 的假解，不检验 Δ ≥ 0 直接扣一半步骤分！",
        scholar_tips="见到“方程有两实根 + 韦达等式求 k”，第一行永远先写 Δ ≥ 0 框出 k 的合法区间！",
    ),
    _mk_q(
        qid="Q_REC_216_06",
        kp="21.6",
        section="填空题",
        num=15,
        exam="上海八上期末#15高频 · 韦达定理与分式通分组合求值",
        stem=r"若 x₁、x₂ 是一元二次方程 2x² - 6x - 3 = 0 的两个实数根，则 \frac{1}{x₁} + \frac{1}{x₂} = ______，\frac{x₂}{x₁} + \frac{x₁}{x₂} = ______。",
        stem_tagged=r"已知 [c1:2x² - 6x - 3 = 0] 的两根 x₁、x₂，先通分转化为 [c2:x₁ + x₂] 与 [c3:x₁x₂] 求值。",
        answer="-2；-8",
        key_point=r"分式对称式先通分：\frac{1}{x₁}+\frac{1}{x₂}=\frac{x₁+x₂}{x₁x₂}，\frac{x₂}{x₁}+\frac{x₁}{x₂}=\frac{(x₁+x₂)² - 2x₁x₂}{x₁x₂}，严防忘除首项系数 2！",
        conditions=[
            {"id": "c1", "text": "a = 2，b = -6，c = -3"},
            {"id": "c2", "text": r"x₁ + x₂ = -\frac{-6}{2} = 3"},
            {"id": "c3", "text": r"x₁x₂ = \frac{-3}{2} = -\frac{3}{2}"},
        ],
        deductions=[
            {"stage": "第一空通分", "uses": ["c2", "c3"], "action": r"\frac{1}{x₁} + \frac{1}{x₂} = \frac{x₁ + x₂}{x₁x₂}", "yields": r"\frac{3}{-\frac{3}{2}} = -2", "kp_refs": ["21.6"]},
            {"stage": "第二空通分", "uses": ["c2", "c3"], "action": r"\frac{x₁² + x₂²}{x₁x₂} = \frac{(x₁ + x₂)² - 2x₁x₂}{x₁x₂}", "yields": r"\frac{9 - 2 × (-\frac{3}{2})}{-\frac{3}{2}} = \frac{12}{-\frac{3}{2}} = -8", "kp_refs": ["21.6"]},
        ],
        pitfalls="首项系数 a = 2 极易忘除；分子分母同为负数相除或一正一负相除时注意符号！",
        scholar_tips=r"先把 2x² - 6x - 3 = 0 除以 2 写成 x² - 3x - \frac{3}{2} = 0，再读两根和与积，永不漏除 a！",
    ),

    # ==================== 21.8 一元二次方程实际应用 (+2 -> 5题) ====================
    _mk_q(
        qid="Q_REC_218_04",
        kp="21.8",
        section="填空题",
        num=14,
        exam="上海八上期末必考应用填空 · 单循环比赛 vs 互赠礼物的 1/2 辨析",
        stem="某区八年级篮球赛采用单循环赛制（每两支球队之间恰赛一场），共进行了 28 场比赛，则参加本次比赛的球队共有 ______ 支。",
        stem_tagged="[c1:单循环赛制（每两队恰赛一场）]，共赛 [c2:28 场]，求球队总数 x。",
        answer="8",
        key_point=r"单循环（握手、单循环比赛、线段条数）用 \frac{x(x-1)}{2}；双循环（互寄贺卡、主客场）用 x(x-1)。",
        conditions=[
            {"id": "c1", "text": "单循环：A 对 B 与 B 对 A 算同一场，须除以 2"},
            {"id": "c2", "text": "总场次 = 28"},
        ],
        deductions=[
            {"stage": "列方程", "uses": ["c1", "c2"], "action": "设共 x 支球队", "yields": r"\frac{x(x - 1)}{2} = 28 ⇒ x² - x - 56 = 0", "kp_refs": ["21.8"]},
            {"stage": "求解舍负", "uses": ["c2"], "action": "十字相乘 (x - 8)(x + 7) = 0", "yields": "x₁ = 8，x₂ = -7（舍去），共 8 支球队", "kp_refs": ["21.2"]},
        ],
        pitfalls="最容易把单循环错列成 x(x - 1) = 28 导致解不出整数！",
        scholar_tips="口诀：有来有回不除 2（互送贺卡/主客场），见一面算一次必须除 2（握手/单循环）。",
    ),
    _mk_q(
        qid="Q_REC_218_05",
        kp="21.8",
        section="解答题",
        num=23,
        exam="上海八上期末压轴应用题 · 降价促销利润模型与“尽快减少库存”舍根",
        stem="某书店销售一款科普绘本，进价为每本 30 元。当售价为每本 50 元时，每天可售出 40 本。经调查发现，售价每降低 1 元，每天可多售出 4 本。若书店希望每天获利 864 元，且要求尽快减少库存，每本应降价多少元？",
        stem_tagged="[c1:进价 30 元，原售价 50 元，原日销 40 本]，[c2:每降价 1 元多售 4 本]，目标 [c3:日利润 864 元] 且 [c4:尽快减少库存]。",
        answer="8 元",
        key_point="单件利润 × 销量 = 总利润，列出 (20 - x)(40 + 4x) = 864，解出 x₁ = 2、x₂ = 8 后按“尽快减少库存（降价越多卖得越快）”取 x = 8！",
        conditions=[
            {"id": "c1", "text": "原单件利润 = 50 - 30 = 20 元，原销量 40 本"},
            {"id": "c2", "text": "降价 x 元后：单件利润 = 20 - x，销量 = 40 + 4x"},
            {"id": "c3", "text": "总利润 = (20 - x)(40 + 4x) = 864"},
            {"id": "c4", "text": "尽快减少库存 ⇒ 取较大的降价额 x"},
        ],
        deductions=[
            {"stage": "列方程化简", "uses": ["c1", "c2", "c3"], "action": "提取公因式 4 两边同除 4 简化计算", "yields": "4(20 - x)(10 + x) = 864 ⇒ (20 - x)(10 + x) = 216 ⇒ x² - 10x + 16 = 0", "kp_refs": ["21.8"]},
            {"stage": "求解并按题意取舍", "uses": ["c4"], "action": "因式分解 (x - 2)(x - 8) = 0", "yields": "x₁ = 2，x₂ = 8；为尽快减少库存，应选降价更多（日销 72 本 > 48 本）的 x = 8 元", "kp_refs": ["21.2"]},
        ],
        pitfalls="解出两个正数解时，必须按题干“减少库存 / 惠及更多顾客”取降价更大的那个，不能两个都写！",
        scholar_tips="利润应用题先提公因式（如把 40 + 4x 提出 4），数字立刻小四倍，十字相乘一眼出答案！",
    ),

    # ==================== 21.11 解一元二次方程综合 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_2111_04",
        kp="21.11",
        section="解答题",
        num=19,
        exam="上海八上期末#19高频陷阱 · 移项提公因式解方程（严禁两边约去含 x 因式）",
        stem="解方程：3(x - 2)² = x(x - 2)。",
        stem_tagged="解方程 [c1:3(x - 2)² = x(x - 2)]，注意两边含公共因式 [c2:(x - 2)]，严禁直接约去！",
        answer="x₁ = 2，x₂ = 3",
        key_point="整体移项到左边提取公因式 (x - 2)，避免直接约去导致漏掉根 x = 2。",
        conditions=[
            {"id": "c1", "text": "原方程 3(x - 2)² = x(x - 2)"},
            {"id": "c2", "text": "公因式 (x - 2) 可能为 0"},
        ],
        deductions=[
            {"stage": "移项提公因式", "uses": ["c1", "c2"], "action": "全部移到左边提取 (x - 2)", "yields": "(x - 2)[3(x - 2) - x] = 0 ⇒ (x - 2)(2x - 6) = 0", "kp_refs": ["21.11"]},
            {"stage": "分项得两根", "uses": ["c1"], "action": "令两因式分别为 0", "yields": "x₁ = 2，x₂ = 3", "kp_refs": ["21.2"]},
        ],
        pitfalls="直接两边同除 (x - 2) 会丢掉 x = 2 这个根，至少扣一半分数！",
        scholar_tips="解方程铁律：未知数因式只能移项提取，绝对不能直接消掉！",
    ),
    _mk_q(
        qid="Q_REC_2111_05",
        kp="21.11",
        section="填空题",
        num=14,
        exam="上海八上期末常考变形 · 含绝对值的一元二次方程（非负换元舍负根）",
        stem="方程 x² - 3|x| - 4 = 0 的所有实数根是 ______。",
        stem_tagged="把 x² 改写为 [c1:|x|²]，令 [c2:t = |x| ≥ 0] 化为 [c3:t² - 3t - 4 = 0] 并舍去负根。",
        answer="x₁ = 4，x₂ = -4",
        key_point="利用 x² = |x|² 将原方程转化为 |x|² - 3|x| - 4 = 0，解得 |x| = 4 或 |x| = -1（舍去非负矛盾），得 x = ±4。",
        conditions=[
            {"id": "c1", "text": "x² = |x|²"},
            {"id": "c2", "text": "令 t = |x|，必满足非负条件 t ≥ 0"},
            {"id": "c3", "text": "t² - 3t - 4 = 0"},
        ],
        deductions=[
            {"stage": "非负换元求 |x|", "uses": ["c1", "c2", "c3"], "action": "因式分解 (t - 4)(t + 1) = 0", "yields": "t₁ = 4，t₂ = -1（因 |x| ≥ 0 舍去）", "kp_refs": ["21.11"]},
            {"stage": "去绝对值写双根", "uses": ["c2"], "action": "由 |x| = 4 得 x 的两解", "yields": "x₁ = 4，x₂ = -4", "kp_refs": ["21.11"]},
        ],
        pitfalls="常见两类错：① 忘了 |x| ≥ 0，把 |x| = -1 也拿去解；② 由 |x| = 4 只写 4 漏掉 -4！",
        scholar_tips="见到 x² 和 |x| 同时出现，立刻把 x² 写成 |x|²，解完绝对值先砍负根，再写 ±！",
    ),
    _mk_q(
        qid="Q_REC_2111_06",
        kp="21.11",
        section="填空题",
        num=13,
        exam="上海八上期末高频填空 · 根的定义整体降次求代数式值",
        stem="已知 m 是方程 x² - 3x - 2 = 0 的一个根，则代数式 2m² - 6m + 5 的值为 ______。",
        stem_tagged="由 [c1:m 是 x² - 3x - 2 = 0 的根] 得 [c2:m² - 3m = 2]，整体代入 [c3:2(m² - 3m) + 5]。",
        answer="9",
        key_point="不必解出无理根 m，直接由方程定义得到 m² - 3m = 2，提取公因式整体代入。",
        conditions=[
            {"id": "c1", "text": "m² - 3m - 2 = 0"},
            {"id": "c2", "text": "移项得 m² - 3m = 2"},
            {"id": "c3", "text": "目标式 2m² - 6m + 5 = 2(m² - 3m) + 5"},
        ],
        deductions=[
            {"stage": "提取倍式整体代入", "uses": ["c1", "c2", "c3"], "action": "把 2m² - 6m 写成 2(m² - 3m)", "yields": "2 × 2 + 5 = 9", "kp_refs": ["21.11"]},
        ],
        pitfalls=r"不要用求根公式算出含 \sqrt{17} 的根再硬代平方，既费时又易出错！",
        scholar_tips="看见“m 是某方程的根，求含 m² 与 m 的式子”，先看系数是不是原方程前两项的整数倍！",
    ),

    # ==================== 22.1 直角三角形性质 (+2 -> 5题) ====================
    _mk_q(
        qid="Q_REC_221_04",
        kp="22.1",
        section="解答题",
        num=22,
        exam="上海八上期末必考几何模型 · 共斜边双直角三角形 + 斜边中线构造等腰",
        stem="如图，在 △ABC 中，BD ⊥ AC 于点 D，CE ⊥ AB 于点 E，点 M 是 BC 的中点，点 N 是 DE 的中点。求证：MN ⊥ DE。",
        stem_tagged="[c1:BD ⊥ AC，CE ⊥ AB]，[c2:M 是公共斜边 BC 的中点]，[c3:N 是 DE 中点]，求证 MN ⊥ DE。",
        answer="见证明（连 MD、ME 得 MD = ME = BC/2，再用等腰三线合一）",
        key_point=r"共斜边 BC 的两个直角三角形 Rt△BDC 与 Rt△BEC，连结斜边中点 M 得 MD = ME = \frac{1}{2}BC，再由等腰三角形三线合一证 MN ⊥ DE。",
        conditions=[
            {"id": "c1", "text": "∠BDC = ∠BEC = 90°（共斜边 BC 的双直角三角形）"},
            {"id": "c2", "text": "M 为斜边 BC 中点"},
            {"id": "c3", "text": "N 为 DE 中点"},
        ],
        deductions=[
            {"stage": "连中线造等腰", "uses": ["c1", "c2"], "action": "连结 MD、ME，应用直角三角形斜边中线定理", "yields": r"MD = \frac{1}{2}BC，ME = \frac{1}{2}BC ⇒ MD = ME", "kp_refs": ["22.1"]},
            {"stage": "三线合一证垂直", "uses": ["c3"], "action": "在等腰 △MDE 中，N 是底边 DE 中点", "yields": "由三线合一得 MN ⊥ DE", "kp_refs": ["22.8"]},
        ],
        pitfalls="忘记写辅助线“连结 MD、ME”就直接说 MD = ME，会丢辅助线与定理引用分。",
        scholar_tips="看到两个直角共用一条斜边且给了斜边中点，二话不说把中点连向两个直角顶点，必出等腰三角形！",
    ),
    _mk_q(
        qid="Q_REC_221_05",
        kp="22.1",
        section="填空题",
        num=15,
        exam="上海八上期末高频填空 · 含 30° 角的直角三角形接力求线段",
        stem="在 Rt△ABC 中，∠C = 90°，∠A = 30°，CD ⊥ AB 于点 D。若 BD = 2，则 AB = ______。",
        stem_tagged="在 [c1:Rt△ABC 中 ∠C = 90°，∠A = 30°]，[c2:CD ⊥ AB]，[c3:BD = 2]，求斜边 AB。",
        answer="8",
        key_point=r"导角得 ∠BCD = ∠A = 30°，在 Rt△BCD 中 30° 所对边 BD = \frac{1}{2}BC 得 BC = 4，再在 Rt△ABC 中 AB = 2BC = 8。",
        conditions=[
            {"id": "c1", "text": "∠ACB = 90°，∠A = 30° ⇒ ∠B = 60°"},
            {"id": "c2", "text": "CD ⊥ AB ⇒ ∠BCD = 30°"},
            {"id": "c3", "text": "BD = 2"},
        ],
        deductions=[
            {"stage": "小直角三角形翻倍", "uses": ["c1", "c2", "c3"], "action": "在 Rt△BCD 中 ∠BCD = 30°", "yields": "BC = 2BD = 4", "kp_refs": ["22.1"]},
            {"stage": "大直角三角形再翻倍", "uses": ["c1"], "action": "在 Rt△ABC 中 ∠A = 30°", "yields": "AB = 2BC = 8", "kp_refs": ["22.1"]},
        ],
        pitfalls=r"误以为 BD = \frac{1}{2}AB 算出 4，其实经过两次 30° 翻倍是 4 倍关系（BD : DA = 1 : 3）！",
        scholar_tips="30° 直角三角形作斜边高，记住黄金比例：短段 BD : 斜边 AB = 1 : 4，AD = 3BD！",
    ),

    # ==================== 22.3 勾股定理 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_223_04",
        kp="22.3",
        section="填空题",
        num=14,
        exam="上海八上期末必考 · 勾股逆定理判直角 + 等面积法求斜边高",
        stem="已知 △ABC 的三边长分别为 5、12、13，则 △ABC 最长边上的高为 ______。",
        stem_tagged="已知三边 [c1:5、12、13]，先判 [c2:5² + 12² = 13² 为直角三角形]，再用 [c3:等面积法] 求斜边高。",
        answer=r"\frac{60}{13}",
        key_point="先由勾股定理逆定理判定直角三角形，再由两直角边乘积 = 斜边 × 斜边高秒算。",
        conditions=[
            {"id": "c1", "text": "三边为 5、12、13"},
            {"id": "c2", "text": "5² + 12² = 25 + 144 = 169 = 13² ⇒ 直角三角形"},
            {"id": "c3", "text": r"S = \frac{1}{2} × 5 × 12 = \frac{1}{2} × 13 × h"},
        ],
        deductions=[
            {"stage": "逆定理定直角", "uses": ["c1", "c2"], "action": "验证两短边平方和等于最长边平方", "yields": "△ABC 是以 13 为斜边的直角三角形", "kp_refs": ["22.3"]},
            {"stage": "等面积法求高", "uses": ["c3"], "action": "5 × 12 = 13h", "yields": r"h = \frac{60}{13}", "kp_refs": ["22.3"]},
        ],
        pitfalls=r"不要写成小数 4.6，上海数学填空题要求精确最简分数 \frac{60}{13}！",
        scholar_tips="牢记常见勾股数（3-4-5、5-12-13、6-8-10、7-24-25、8-15-17）+ 斜边高口诀：两直角边之积除以斜边！",
    ),
    _mk_q(
        qid="Q_REC_223_05",
        kp="22.3",
        section="解答题",
        num=21,
        exam="上海八上期末经典实际应用 · 折断竹子/水草立方程求高",
        stem="一根笔直的竹竿立在水平地面上，总高 9 米。一阵大风后竹竿在离地面某处折断，竹梢恰好落在离竹竿底部 3 米远的地面上，求竹竿折断处离地面的高度。",
        stem_tagged="竹竿 [c1:总高 9 米]，折断后 [c2:立段 x + 倒段 (9 - x)] 与 [c3:水平距离 3 米] 构成直角三角形。",
        answer="4 米",
        key_point="设折断处离地高为 x 米，则折断部分（斜边）为 (9 - x) 米，由 x² + 3² = (9 - x)² 解得 x = 4。",
        conditions=[
            {"id": "c1", "text": "直立部分 + 斜边部分 = 9"},
            {"id": "c2", "text": "设直立高为 x，则斜边为 9 - x"},
            {"id": "c3", "text": "另一直角边（水平距）= 3"},
        ],
        deductions=[
            {"stage": "设元列勾股方程", "uses": ["c1", "c2", "c3"], "action": "在直角三角形中列方程 x² + 3² = (9 - x)²", "yields": "x² + 9 = 81 - 18x + x² ⇒ 18x = 72 ⇒ x = 4", "kp_refs": ["22.3"]},
        ],
        pitfalls="二次项 x² 会正好抵消成一元一次方程；注意审清题目问的是“折断处离地高(4 米)”还是“折断倒下部分长(5 米)”！",
        scholar_tips="遇到“折竹、水池芦苇、秋千绳索”，记住核心套路：设短边为 x，斜边用总长减去 x（或加上多出的长度），列勾股方程！",
    ),
    _mk_q(
        qid="Q_REC_223_06",
        kp="22.3",
        section="填空题",
        num=16,
        exam="上海八上期末高频空间转化 · 长方体表面蚂蚁爬行最短路径",
        stem="一个长方体礼盒的长、宽、高分别为 4 cm、3 cm、2 cm，一只蚂蚁从顶点 A 沿礼盒外表面爬到相对的顶点 B，爬行的最短路程是 ______ cm。",
        stem_tagged="长方体棱长 [c1:4、3、2]，从顶点 A 沿表面爬到 [c2:体对角顶点 B]，将表面展开成平面找 [c3:三类展开最短斜边]。",
        answer=r"\sqrt{41}",
        key_point="长方体表面最短路径有 3 种展开法，直接套规律：把最小的两条棱并在一起作为一条直角边，最大棱作另一直角边时斜边最短！",
        conditions=[
            {"id": "c1", "text": "三棱长按大小排：2、3、4"},
            {"id": "c2", "text": "三种展开斜边平方：(4+3)²+2²=53、(4+2)²+3²=45、(3+2)²+4²=41"},
            {"id": "c3", "text": "最短路程为最小斜边长"},
        ],
        deductions=[
            {"stage": "比较三种展开", "uses": ["c1", "c2", "c3"], "action": "两短棱合并 (2 + 3) = 5，与最长棱 4 构成直角边", "yields": r"最短路程 = \sqrt{(2 + 3)² + 4²} = \sqrt{25 + 16} = \sqrt{41}", "kp_refs": ["22.3"]},
        ],
        pitfalls=r"很多同学只展开了一种情况算出 \sqrt{53} 就交卷，一定要把两条最短棱拼在一起才最短！",
        scholar_tips=r"长方体对角爬行最短公式秒记：\sqrt{(短 + 中)² + 长²}！",
    ),

    # ==================== 22.5 角平分线性质与判定·内心 (+3 -> 6题) ====================
    _mk_q(
        qid="Q_REC_225_04",
        kp="22.5",
        section="选择题",
        num=6,
        exam="上海八上期末#6高频选择 · 内心到三边距离相等与周长面积公式",
        stem="如图，△ABC 的三条内角平分线交于点 I，点 I 到边 AB 的距离为 3。若 △ABC 的周长为 20，则 △ABC 的面积为（  ）\n(A) 20　　(B) 30　　(C) 40　　(D) 60",
        stem_tagged="[c1:点 I 为 △ABC 内角平分线交点（内心）]，[c2:I 到 AB 距离为 3]，[c3:△ABC 周长为 20]，求面积。",
        answer="B",
        key_point=r"内心 I 到三边距离均相等（均为 r = 3），把 △ABC 拆成三个以 I 为顶点的小三角形，得 S = \frac{1}{2} × 周长 × r。",
        conditions=[
            {"id": "c1", "text": "I 是三条角平分线交点（内心）"},
            {"id": "c2", "text": "I 到 AB、BC、CA 三边距离均为 r = 3"},
            {"id": "c3", "text": "AB + BC + CA = 20"},
        ],
        deductions=[
            {"stage": "三边等距拆分面积", "uses": ["c1", "c2", "c3"], "action": "连结 IA、IB、IC 将大三角形分为三个同高小三角形", "yields": r"S = \frac{1}{2}(AB + BC + CA) × r = \frac{1}{2} × 20 × 3 = 30，选 B", "kp_refs": ["22.5"]},
        ],
        pitfalls=r"切忌漏乘三角形面积公式里的 \frac{1}{2} 而误选 60！",
        scholar_tips=r"见到“角平分线交点 + 到一边距离 + 周长/面积”，立刻掏出秒杀公式：S = \frac{1}{2} C r！",
    ),
    _mk_q(
        qid="Q_REC_225_05",
        kp="22.5",
        section="填空题",
        num=15,
        exam="上海八上期末高频导角 · 双内角平分线夹角公式（内心角度）",
        stem="在 △ABC 中，∠A = 70°，∠ABC 与 ∠ACB 的角平分线相交于点 I，则 ∠BIC = ______°。",
        stem_tagged="在 △ABC 中 [c1:∠A = 70°]，[c2:BI、CI 平分 ∠ABC 与 ∠ACB]，求 [c3:∠BIC]。",
        answer="125",
        key_point=r"利用三角形内角和推导双内角平分线夹角：∠BIC = 90° + \frac{1}{2}∠A。",
        conditions=[
            {"id": "c1", "text": "∠A = 70° ⇒ ∠ABC + ∠ACB = 110°"},
            {"id": "c2", "text": r"∠IBC + ∠ICB = \frac{1}{2}(∠ABC + ∠ACB) = 55°"},
            {"id": "c3", "text": "∠BIC = 180° - (∠IBC + ∠ICB)"},
        ],
        deductions=[
            {"stage": "整体导角", "uses": ["c1", "c2", "c3"], "action": "在 △BIC 中用 180° 减去两半角之和", "yields": "∠BIC = 180° - 55° = 125°", "kp_refs": ["22.5"]},
        ],
        pitfalls="不要妄想单独算出 ∠B 和 ∠C 各是多少，要用“整体求和”思想直接算 ∠B + ∠C！",
        scholar_tips=r"双内角平分线夹角秒记结论：∠BIC = 90° + \frac{1}{2}∠A，解答题写出完整 3 步推导，填空选择直接秒算！",
    ),
    _mk_q(
        qid="Q_REC_225_06",
        kp="22.5",
        section="解答题",
        num=23,
        exam="上海八上期末压轴经典 · 角平分线截长补短证线段和差",
        stem="如图，在 △ABC 中，∠B = 2∠C，AD 平分 ∠BAC 交 BC 于点 D。求证：AB + BD = AC。",
        stem_tagged="在 △ABC 中 [c1:∠B = 2∠C]，[c2:AD 平分 ∠BAC]，求证 [c3:AB + BD = AC]（截长法在 AC 上截 AE = AB）。",
        answer="见证明（在 AC 上截取 AE = AB，证 △ABD ≌ △AED 得 BD = DE 且 ∠AED = ∠B = 2∠C，再导角得 DE = EC）",
        key_point="见到“角平分线 + 证线段和差 a + b = c”，立刻采用截长法：在长边 AC 上截取 AE = AB，构造对称全等（SAS）。",
        conditions=[
            {"id": "c1", "text": "∠B = 2∠C"},
            {"id": "c2", "text": "AD 平分 ∠BAC（∠BAD = ∠CAD）"},
            {"id": "c3", "text": "目标：AB + BD = AC"},
        ],
        deductions=[
            {"stage": "截长造对称全等", "uses": ["c2"], "action": "在 AC 上截取 AE = AB，连结 DE", "yields": "△ABD ≌ △AED (SAS) ⇒ BD = DE，∠AED = ∠B", "kp_refs": ["22.5"]},
            {"stage": "外角导等腰", "uses": ["c1", "c3"], "action": "由外角 ∠AED = ∠C + ∠EDC 且 ∠AED = ∠B = 2∠C", "yields": "∠EDC = ∠C ⇒ DE = EC ⇒ AC = AE + EC = AB + BD", "kp_refs": ["22.8"]},
        ],
        pitfalls="忘记说明“在 AC 上截取 AE = AB”的可行性（因为 ∠B = 2∠C > ∠C，大角对大边故 AC > AB）。",
        scholar_tips="角平分线是天然对称轴！看到角平分线配 a + b = c，首选在长边上截短边，SAS 一步翻折过去！",
    ),

    # ==================== 22.6 全等三角形·HL (+2 -> 5题) ====================
    _mk_q(
        qid="Q_REC_226_04",
        kp="22.6",
        section="解答题",
        num=22,
        exam="上海八上期末必考证明 · 双直角共斜边 / 等斜边 HL 证明线段相等",
        stem="如图，点 A、E、F、C 在同一直线上，AE = CF，过点 E、F 分别作 DE ⊥ AC、BF ⊥ AC，且 AB = CD。求证：BE = DF 且 BD 平分 EF。",
        stem_tagged="[c1:DE ⊥ AC，BF ⊥ AC]，[c2:AE = CF ⇒ AF = CE]，[c3:AB = CD]，用 HL 证 Rt△ABF ≌ Rt△CDE。",
        answer="见证明（由 AE = CF 得 AF = CE，结合 AB = CD 用 HL 证 Rt△ABF ≌ Rt△CDE，得 BF = DE，再由 AAS 证平分）",
        key_point="先把等段 AE = CF 同时加上公共段 EF 转化为斜边/直角边 AF = CE，再严格按“在 Rt△…与 Rt△…中”用 HL 证全等。",
        conditions=[
            {"id": "c1", "text": "∠AFB = ∠CED = 90°"},
            {"id": "c2", "text": "AE = CF ⇒ AE + EF = CF + EF ⇒ AF = CE"},
            {"id": "c3", "text": "AB = CD（两直角三角形斜边相等）"},
        ],
        deductions=[
            {"stage": "一次 HL 全等", "uses": ["c1", "c2", "c3"], "action": "在 Rt△ABF 与 Rt△CDE 中，AB = CD，AF = CE", "yields": "Rt△ABF ≌ Rt△CDE (HL) ⇒ BF = DE，再由 Rt△BEF ≌ Rt△DFE (SAS) 得 BE = DF", "kp_refs": ["22.6"]},
            {"stage": "二次 AAS 证平分", "uses": ["c1"], "action": "设 BD 交 EF 于 G，利用对顶角与直角和 BF = DE", "yields": "△BGF ≌ △DGE (AAS) ⇒ GF = GE，即 BD 平分 EF", "kp_refs": ["22.6"]},
        ],
        pitfalls="用 HL 证全等时，书写必须带“在 Rt△ 与 Rt△ 中”，且不能把 HL 误写成 SSA！",
        scholar_tips="同一直线上出现等线段 AE = CF，第一反应就是同加或同减中间重叠段 EF！",
    ),
    _mk_q(
        qid="Q_REC_226_05",
        kp="22.6",
        section="解答题",
        num=24,
        exam="上海八上期末高频动点 · 直角三角形 HL 全等分类讨论求点位置",
        stem="如图，∠C = 90°，AC = 6，BC = 8，PQ = AB = 10，P、Q 两点分别在 AC 和过点 A 且垂直于 AC 的射线 AX 上运动。问点 P 运动到 AC 上什么位置时，△ABC 与 △QPA 全等？",
        stem_tagged="[c1:∠C = ∠QAP = 90°]，[c2:斜边 PQ = AB = 10]，[c3:直角边对应有两种可能（AP = AC 或 AP = BC）]，需检验点 P 是否落在线段 AC 上。",
        answer="AP = 6（即 P 与 C 重合，因 AP = 8 > AC = 6 若限定线段 AC 上则舍去，若在射线上则有两解）",
        key_point="HL 全等中未用“≌”符号固定对应顶点时，必须分 AP = AC 与 AP = BC 两类讨论，并严查点 P 在线段还是射线上！",
        conditions=[
            {"id": "c1", "text": "∠C = ∠QAP = 90°"},
            {"id": "c2", "text": "PQ = AB = 10（斜边相等）"},
            {"id": "c3", "text": "P 在线段 AC 上，故 0 < AP ≤ 6"},
        ],
        deductions=[
            {"stage": "情况一：AP = AC", "uses": ["c1", "c2", "c3"], "action": "当 AP = AC = 6 时（P 与 C 重合）", "yields": "Rt△ABC ≌ Rt△QPA (HL)，满足 P 在线段 AC 上", "kp_refs": ["22.6"]},
            {"stage": "情况二：AP = BC", "uses": ["c1", "c2", "c3"], "action": "当 AP = BC = 8 时", "yields": "因 8 > AC = 6，点 P 超出线段 AC 范围，故若题干为“线段 AC”则舍去；仅得 AP = 6", "kp_refs": ["22.6"]},
        ],
        pitfalls="看到全等直接写两解却没核对“点 P 必须在长 6 的线段 AC 上”，或者压根忘了分类讨论！",
        scholar_tips="动点全等题三步法：① 找定角（90°）；② 写全两种对应关系；③ 拿线段长度上限筛一遍！",
    ),

    # ==================== 22.8 等腰·等边三角形 (+2 -> 5题) ====================
    _mk_q(
        qid="Q_REC_228_04",
        kp="22.8",
        section="填空题",
        num=12,
        exam="上海八上期末必考陷阱 · 等腰三角形腰底分类讨论与三边关系舍去",
        stem="已知等腰三角形的两条边长分别为 3 cm 和 7 cm，则这个等腰三角形的周长是 ______ cm。",
        stem_tagged="[c1:等腰三角形两边为 3 和 7]，分 [c2:3 作腰] 与 [c3:7 作腰] 两类并用三边关系检验。",
        answer="17",
        key_point="分两类讨论后必须验证“两边之和大于第三边”，3、3、7 不构成三角形必须舍去！",
        conditions=[
            {"id": "c1", "text": "两边为 3 cm 与 7 cm"},
            {"id": "c2", "text": "若 3 为腰：三边 3、3、7，因 3 + 3 = 6 < 7 舍去"},
            {"id": "c3", "text": "若 7 为腰：三边 7、7、3，因 3 + 7 > 7 成立"},
        ],
        deductions=[
            {"stage": "分类验三边", "uses": ["c1", "c2", "c3"], "action": "舍去 3-3-7，保留 7-7-3", "yields": "周长 = 7 + 7 + 3 = 17 cm", "kp_refs": ["22.8"]},
        ],
        pitfalls="顺手填“13 或 17”直接 0 分！3 + 3 < 7 根本围不成三角形！",
        scholar_tips="等腰边长分类题，口算两短边之和是否大于最长边，1 秒防坑！",
    ),
    _mk_q(
        qid="Q_REC_228_05",
        kp="22.8",
        section="解答题",
        num=24,
        exam="上海八上期末压轴母模型 · 共顶点双等边三角形（手拉手全等导 60° 角）",
        stem="如图，点 C 在线段 AB 上，分别以 AC、BC 为边在 AB 同侧作等边 △ACD 和等边 △BCE，连结 AE、BD 交于点 P。\n(1) 求证：AE = BD；\n(2) 求 ∠APB 的度数。",
        stem_tagged="同侧共顶点 [c1:等边 △ACD 与等边 △BCE]，利用 [c2:∠ACE = ∠DCB = 120°] 证 [c3:△ACE ≌ △DCB (SAS)]。",
        answer="(1) 见证明；(2) 120°",
        key_point="手拉手模型核心：CA = CD，CE = CB，∠ACE = ∠DCB = 120° ⇒ △ACE ≌ △DCB (SAS)，对应线夹角等于旋转角 60°（补角 120°）。",
        conditions=[
            {"id": "c1", "text": "CA = CD，CE = CB，∠ACD = ∠BCE = 60°"},
            {"id": "c2", "text": "同加中间角 ∠DCE = 60° 得 ∠ACE = ∠DCB = 120°"},
            {"id": "c3", "text": "对应边 AE 与 BD 相交于 P"},
        ],
        deductions=[
            {"stage": "手拉手 SAS 全等", "uses": ["c1", "c2"], "action": "在 △ACE 与 △DCB 中用两边及其夹角相等", "yields": "△ACE ≌ △DCB (SAS) ⇒ AE = BD，∠CAE = ∠CDB", "kp_refs": ["22.8"]},
            {"stage": "八字形导 60°/120°", "uses": ["c3"], "action": "在 △ABP 中利用 ∠PAB + ∠PBA = ∠CDB + ∠PBA = ∠ACD = 60°", "yields": "∠APB = 180° - 60° = 120°", "kp_refs": ["22.8"]},
        ],
        pitfalls="注意题目问的是钝角 ∠APB（120°）还是锐角 ∠APD（60°），画图看清开口方向！",
        scholar_tips="看见共顶点双等边，条件反射连“左手拉左手、右手拉右手”，SAS 全等 + 60° 夹角一套带走！",
    ),

    # ==================== 22.9 轨迹·尺规作图·折叠 (+2 -> 5题) ====================
    _mk_q(
        qid="Q_REC_229_04",
        kp="22.9",
        section="选择题",
        num=5,
        exam="上海八上期末必考作图识别 · 尺规作图痕迹判断（中垂线 vs 角平分线）",
        stem=r"在 △ABC 中，按以下步骤尺规作图：① 分别以点 B、C 为圆心，大于 \frac{1}{2}BC 的长为半径画弧，两弧交于点 M、N；② 作直线 MN 交 AB 于点 D，连结 CD。若 AB = 8，AC = 5，则 △ACD 的周长为（  ）\n(A) 11　　(B) 13　　(C) 16　　(D) 21",
        stem_tagged="[c1:分别以 B、C 为圆心画等半径弧交于 M、N] ⇒ [c2:MN 是 BC 的垂直平分线] ⇒ [c3:DB = DC]，转化 △ACD 周长。",
        answer="B",
        key_point="识别尺规作图痕迹为线段 BC 的垂直平分线，由中垂线性质得 DB = DC，将 △ACD 周长转化为 AB + AC = 13。",
        conditions=[
            {"id": "c1", "text": "以 B、C 为圆心等半径画弧交于 M、N"},
            {"id": "c2", "text": "直线 MN 为线段 BC 的垂直平分线"},
            {"id": "c3", "text": "D 在 MN 上 ⇒ DB = DC"},
        ],
        deductions=[
            {"stage": "识图得性质", "uses": ["c1", "c2", "c3"], "action": "由中垂线性质得 DC = DB", "yields": "C_{△ACD} = AD + DC + AC = (AD + DB) + AC = AB + AC = 8 + 5 = 13，选 B", "kp_refs": ["22.9", "22.4"]},
        ],
        pitfalls="切忌把“分别以两端点为圆心画弧（中垂线）”和“以角顶点为圆心画弧（角平分线）”认混！",
        scholar_tips="尺规辨识口诀：两个端点起弧是中垂线（出等线段），一个顶点起弧是角平分线（出等角）。",
    ),
    _mk_q(
        qid="Q_REC_229_05",
        kp="22.9",
        section="填空题",
        num=17,
        exam="上海八上期末#17压轴填空 · 矩形折叠落点与勾股方程求折痕边长",
        stem="如图，在长方形纸片 ABCD 中，AB = 6，BC = 8，将纸片沿折痕 EF 折叠，使顶点 C 恰好与顶点 A 重合，则折痕上线段 FC 的长为 ______。",
        stem_tagged="[c1:长方形 AB = 6，BC = 8]，折叠使 [c2:C 与 A 重合 ⇒ AF = FC]，在 [c3:Rt△ABF 中列勾股方程]。",
        answer=r"\frac{25}{4}",
        key_point="折叠前后对应边相等（AF = FC），设 FC = x 则 BF = 8 - x，在 Rt△ABF 中列 6² + (8 - x)² = x²。",
        conditions=[
            {"id": "c1", "text": "∠B = 90°，AB = 6，BC = 8"},
            {"id": "c2", "text": "点 C 折到点 A ⇒ AF = FC = x"},
            {"id": "c3", "text": "BF = BC - FC = 8 - x"},
        ],
        deductions=[
            {"stage": "折叠转边列方程", "uses": ["c1", "c2", "c3"], "action": "在 Rt△ABF 中应用勾股定理", "yields": r"6² + (8 - x)² = x² ⇒ 36 + 64 - 16x + x² = x² ⇒ 16x = 100 ⇒ x = \frac{25}{4}", "kp_refs": ["22.9", "22.3"]},
        ],
        pitfalls=r"注意化简 \frac{100}{16} = \frac{25}{4}（最简分数），且折痕 EF 是 AC 的垂直平分线，△AFC 是等腰三角形！",
        scholar_tips="矩形对角折叠题黄金四步：找折叠等边 AF = FC → 设 x → 标出 (总长 - x) → 在直角三角形列勾股方程！",
    ),
]
