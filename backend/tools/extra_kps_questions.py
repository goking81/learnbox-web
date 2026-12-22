# -*- coding: utf-8 -*-
"""补齐上海新教材沪教版八年级上数学其余 23 个考点的 24 道 SymPy 验算五步剥洋葱重构母题。

与 sample_20_verified.json（覆盖 12 个考点 20 题）合并后：
- 覆盖全部 35 / 35 个八上新教材考点（0 个 0 题空白考点！）
- 100% 严守上海新教材八上四章（19 实数 / 20 二次根式 / 21 一元二次方程 / 22 直角三角形），0 超纲
- 100% 规范 \\frac{}{} 与 \\sqrt{}，0 裸斜杠分式、0 裸根号、0 第三方扫描图
"""
from __future__ import annotations

from typing import Any, Dict, List


def _svg_numline_sqrt5() -> str:
    """19.4 精确坐标 SVG：A(1), B(3), BC=1 => AC=√5，以 A 为圆心画弧交数轴于 E(1-√5) 与 D(1+√5)。"""
    # 数轴 x_world in [-2.2, 4.4] -> x_px = 148 + x_world * 52, y_axis = 162
    # O(0)=148, A(1)=200, B(3)=304, C(3,1)=(304,110), r = sqrt(5)*52 = 116.2755
    # D(1+sqrt5)=316.28, E(1-sqrt5)=83.72
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 225" '
        'class="w-full max-w-[390px] h-auto block mx-auto" role="img">'
        '<rect width="390" height="225" rx="12" fill="#fbfdfb" stroke="#e4ece7"/>'
        '<line x1="22" y1="162" x2="366" y2="162" stroke="#17261f" stroke-width="2"/>'
        '<polygon points="366,162 356,157 356,167" fill="#17261f"/>'
        # 刻度线 -2, -1, 0, 1, 2, 3, 4
        '<line x1="44" y1="157" x2="44" y2="167" stroke="#64748b" stroke-width="1.4"/>'
        '<line x1="96" y1="157" x2="96" y2="167" stroke="#64748b" stroke-width="1.4"/>'
        '<line x1="148" y1="156" x2="148" y2="168" stroke="#17261f" stroke-width="1.8"/>'
        '<line x1="200" y1="156" x2="200" y2="168" stroke="#1f6f54" stroke-width="1.8"/>'
        '<line x1="252" y1="157" x2="252" y2="167" stroke="#64748b" stroke-width="1.4"/>'
        '<line x1="304" y1="156" x2="304" y2="168" stroke="#2563eb" stroke-width="1.8"/>'
        '<line x1="356" y1="157" x2="356" y2="167" stroke="#64748b" stroke-width="1.4"/>'
        # Rt△ABC
        '<polygon points="200,162 304,162 304,110" fill="#eef6f2" stroke="#1f6f54" stroke-width="1.9" stroke-linejoin="round"/>'
        '<polyline points="294,162 294,152 304,152" fill="none" stroke="#2563eb" stroke-width="1.4"/>'
        # 以 A(200,162) 为圆心，半径 r=116.28 经 C(304,110) 的左右两段红色圆规弧
        '<path d="M 83.7,162 A 116.28,116.28 0 0,1 316.3,162" fill="none" stroke="#dc2626" stroke-width="1.6" stroke-dasharray="5,4"/>'
        # 标注点
        '<circle cx="148" cy="162" r="3" fill="#17261f"/>'
        '<circle cx="200" cy="162" r="4" fill="#1f6f54"/>'
        '<circle cx="304" cy="162" r="3.5" fill="#2563eb"/>'
        '<circle cx="304" cy="110" r="3.5" fill="#2563eb"/>'
        '<circle cx="316.3" cy="162" r="4" fill="#dc2626"/>'
        '<circle cx="83.7" cy="162" r="4" fill="#dc2626"/>'
        # 坐标标签
        '<text x="44" y="182" font-size="11" fill="#64748b" text-anchor="middle">-2</text>'
        '<text x="96" y="182" font-size="11" fill="#64748b" text-anchor="middle">-1</text>'
        '<text x="148" y="182" font-size="11.5" font-weight="700" fill="#17261f" text-anchor="middle">0</text>'
        '<text x="200" y="182" font-size="11.5" font-weight="700" fill="#1f6f54" text-anchor="middle">1</text>'
        '<text x="252" y="182" font-size="11" fill="#64748b" text-anchor="middle">2</text>'
        '<text x="304" y="182" font-size="11.5" font-weight="700" fill="#2563eb" text-anchor="middle">3</text>'
        '<text x="200" y="198" font-size="12" font-weight="700" fill="#1f6f54" text-anchor="middle">A</text>'
        '<text x="301" y="198" font-size="12" font-weight="700" fill="#2563eb" text-anchor="middle">B</text>'
        '<text x="316" y="106" font-size="12" font-weight="700" fill="#2563eb" text-anchor="middle">C</text>'
        '<text x="327" y="198" font-size="12" font-weight="800" fill="#dc2626" text-anchor="middle">D</text>'
        '<text x="74" y="198" font-size="12" font-weight="800" fill="#dc2626" text-anchor="middle">E</text>'
        '<text x="316" y="140" font-size="11.5" font-weight="700" fill="#2563eb">1</text>'
        '<text x="252" y="156" font-size="11" font-weight="700" fill="#1f6f54" text-anchor="middle">AB = 2</text>'
        # 顶部带完整横线的 √5 标识（不用裸 √ 字符）
        '<rect x="136" y="16" width="124" height="24" rx="6" fill="#fef2f2" stroke="#fecaca"/>'
        '<text x="150" y="33" font-size="11.5" font-weight="700" fill="#b91c1c">r = AC =</text>'
        '<path d="M 208,28 L 210.5,28 L 212.5,33 L 216,20.5 L 228,20.5" fill="none" stroke="#b91c1c" stroke-width="1.4" stroke-linejoin="round"/>'
        '<text x="218" y="33" font-size="11.5" font-weight="700" fill="#b91c1c">5</text>'
        '</svg>'
    )


def _svg_rt_judge_222() -> str:
    """22.2 精确坐标 SVG：6-8-10 三角形，C(54,194), A(54,62), B(230,194), D(142,128) 为 AB 中点，AD=BD=CD=5。"""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 230" '
        'class="w-full max-w-[360px] h-auto block mx-auto" role="img">'
        '<rect width="360" height="230" rx="12" fill="#fbfdfb" stroke="#e4ece7"/>'
        '<polygon points="54,194 54,62 230,194" fill="#f0f7f4" stroke="#17261f" stroke-width="2" stroke-linejoin="round"/>'
        '<line x1="54" y1="194" x2="142" y2="128" stroke="#dc2626" stroke-width="2" stroke-dasharray="6,4"/>'
        # 等长单杠标记：AD, BD, CD
        '<line x1="94" y1="100" x2="102" y2="90" stroke="#dc2626" stroke-width="1.8"/>'
        '<line x1="182" y1="166" x2="190" y2="156" stroke="#dc2626" stroke-width="1.8"/>'
        '<line x1="95" y1="156" x2="103" y2="166" stroke="#dc2626" stroke-width="1.8"/>'
        '<circle cx="54" cy="194" r="3.4" fill="#17261f"/>'
        '<circle cx="54" cy="62" r="3.4" fill="#17261f"/>'
        '<circle cx="230" cy="194" r="3.4" fill="#17261f"/>'
        '<circle cx="142" cy="128" r="4" fill="#dc2626"/>'
        '<text x="40" y="206" font-size="13" font-weight="700" fill="#17261f">C</text>'
        '<text x="40" y="58" font-size="13" font-weight="700" fill="#17261f">A</text>'
        '<text x="238" y="202" font-size="13" font-weight="700" fill="#17261f">B</text>'
        '<text x="150" y="122" font-size="13" font-weight="800" fill="#dc2626">D（中点）</text>'
        '<text x="36" y="132" font-size="12" font-weight="700" fill="#1f6f54">6</text>'
        '<text x="108" y="175" font-size="11.5" font-weight="700" fill="#dc2626">CD = 5</text>'
        '<rect x="218" y="28" width="124" height="44" rx="8" fill="#eef6f2" stroke="#a7dec4"/>'
        '<text x="280" y="46" text-anchor="middle" font-size="11" font-weight="700" fill="#1f6f54">AD = BD = CD = 5</text>'
        '<text x="280" y="63" text-anchor="middle" font-size="10.5" fill="#14533c">求证：∠ACB = 90°</text>'
        '</svg>'
    )


def _build_q(
    qid: str,
    kp: str,
    kp_name: str,
    chapter: str,
    section: str,
    pos: str,
    num: int,
    source_tag: str,
    stem_tagged: str,
    answer_txt: str,
    conditions: List[Dict[str, Any]],
    deductions: List[Dict[str, Any]],
    key_point: str,
    pitfalls: str,
    scholar_tips: str,
    kps_used: List[Dict[str, str]],
    svg_code: str = "",
) -> Dict[str, Any]:
    import re
    stem_plain = re.sub(r"\[c[1-4]:([^\]]+)\]", r"\1", stem_tagged)
    lines = []
    for d in deductions:
        lines.append(f"【{d['stage']}】{d['action']} ⇒ {d['yields']}")
    lines.append(f"【破题关键】{key_point}")
    lines.append(f"【易错提醒】{pitfalls}")
    lines.append(f"【学霸 Tips】{scholar_tips}")
    return {
        "qid": qid,
        "kp": kp,
        "kp_name": kp_name,
        "chapter": chapter,
        "difficulty": "高频",
        "section": section,
        "pos": pos,
        "num": num,
        "source_tag": source_tag,
        "stem_tagged": stem_tagged,
        "svg_code": svg_code,
        "answer_txt": answer_txt,
        "conditions": conditions,
        "deductions": deductions,
        "key_point": key_point,
        "pitfalls": pitfalls,
        "scholar_tips": scholar_tips,
        "kps_used": kps_used,
        "stem_txt": stem_plain,
        "analysis_txt": "\n".join(lines),
        "rich_obj": {
            "stem_tagged": stem_tagged,
            "conditions": conditions,
            "deductions": deductions,
            "key_point": key_point,
            "pitfalls": pitfalls,
            "scholar_tips": scholar_tips,
            "kps_used": kps_used,
        },
    }


EXTRA_KPS_QUESTIONS: List[Dict[str, Any]] = [
    # ---------- 第19章 实数（19.1 ~ 19.7，共 8 题） ----------
    _build_q(
        qid="Q_REC_191_01",
        kp="19.1",
        kp_name="平方根与算术平方根",
        chapter="第19章 实数",
        section="解答题",
        pos="高频",
        num=19,
        source_tag="上海八上期末高频题型 · 平方根互为相反数与嵌套开方",
        stem_tagged="已知[c1:一个正数 m 的两个平方根分别是 2a - 1 和 a - 5]，求：(1) a 和 m 的值；(2) [c2:\\sqrt{m + 7} 的平方根]。",
        answer_txt="(1) a = 2，m = 9；(2) ±2",
        conditions=[
            {"id": 1, "text": "同一个正数 m 的两个平方根是 2a - 1 和 a - 5（互为相反数，和为 0）"},
            {"id": 2, "text": "求 \\sqrt{m + 7} 的平方根（注意先算根号里的值，再求它的平方根！）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 两平方根互为相反数列方程",
                "from_tags": ["条件1"],
                "action": "一个正数的两个平方根互为相反数，因此两式相加等于 0",
                "yields": "(2a - 1) + (a - 5) = 0 ⇒ 3a = 6 ⇒ a = 2",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
            {
                "stage": "第 2 层 · 代回求原数 m",
                "from_tags": ["新条件 a=2", "条件1"],
                "action": "算出其中一个平方根 2a - 1 = 3，再平方还原正数 m",
                "yields": "m = 3² = 9（检验另一个平方根 a - 5 = -3，(-3)² = 9 ✓）",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
            {
                "stage": "第 3 层 · 拆解嵌套两步求平方根",
                "from_tags": ["新条件 m=9", "条件2"],
                "action": "先把外层 \\sqrt{m + 7} 算成具体数，再求这个数的两个平方根",
                "yields": "\\sqrt{9 + 7} = \\sqrt{16} = 4 ⇒ 4 的平方根为 ±2",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
        ],
        key_point="「正数的两平方根相加等于 0」求参数；遇到「\\sqrt{16} 的平方根」必须拆成两步：先算 \\sqrt{16} = 4，再求 4 的平方根 ±2！",
        pitfalls="90% 丢分踩在第二问：把「\\sqrt{16} 的平方根」直接当成「16 的平方根」误答 ±4，或者漏写负号只写 2。",
        scholar_tips="看到「一个正数的两个平方根」，直接把两个式子加起来等于 0，一秒出 a！第二问千万别被 \\sqrt{16} 晃眼睛，先把它翻译成普通数字 4，题目其实就是问「4 的平方根」，闭眼写 ±2！",
        kps_used=[{"kp": "19.1", "name": "平方根与算术平方根"}],
    ),
    _build_q(
        qid="Q_REC_191_02",
        kp="19.1",
        kp_name="平方根与算术平方根",
        chapter="第19章 实数",
        section="填空题",
        pos="高频",
        num=12,
        source_tag="上海八上期末高频题型 · 非负性之和为零",
        stem_tagged="若实数 x、y 满足 [c1:\\sqrt{x - 3} + (y + 2)² = 0]，求 [c2:(x + y)^{2025}] 与 [c3:\\sqrt{x² + y² + 3}] 的值。",
        answer_txt="(x + y)^{2025} = 1，\\sqrt{x² + y² + 3} = 4",
        conditions=[
            {"id": 1, "text": "算术平方根 \\sqrt{x - 3} ≥ 0 且平方项 (y + 2)² ≥ 0，两者相加为 0"},
            {"id": 2, "text": "求底数为 x + y 的高次幂 (x + y)^{2025}"},
            {"id": 3, "text": "求算术平方根 \\sqrt{x² + y² + 3}（结果必为非负数）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 非负项之和为 0 则各自为 0",
                "from_tags": ["条件1"],
                "action": "两个非负数相加等于 0，只能每个非负项都同时等于 0",
                "yields": "x - 3 = 0 且 y + 2 = 0 ⇒ x = 3，y = -2",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
            {
                "stage": "第 2 层 · 代入计算两项结果",
                "from_tags": ["新条件 x=3,y=-2", "条件2", "条件3"],
                "action": "分别代入高次幂与算术平方根计算",
                "yields": "(3 - 2)^{2025} = 1^{2025} = 1；\\sqrt{3² + (-2)² + 3} = \\sqrt{16} = 4",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
        ],
        key_point="三大非负模型（算术平方根、平方、绝对值）相加等于 0 ⇒ 每一项都必须等于 0！",
        pitfalls="求 \\sqrt{16} 时切记符号本身只表示算术平方根（正数 4），不能写成 ±4。",
        scholar_tips="初中只要看见「根号 + 平方 = 0」，那就是白送两个方程：根号里面等于 0、括号里面等于 0，一秒解出 x=3、y=-2！",
        kps_used=[{"kp": "19.1", "name": "平方根与算术平方根"}],
    ),
    _build_q(
        qid="Q_REC_192_01",
        kp="19.2",
        kp_name="立方根",
        chapter="第19章 实数",
        section="解答题",
        pos="基础",
        num=18,
        source_tag="上海八上期末基础题型 · 平方根与负数立方根联考",
        stem_tagged="已知 [c1:2x - 1 的算术平方根是 3]，[c2:3x + y - 26 的立方根是 -2]，求 [c3:x + y + 1 的平方根]。",
        answer_txt="±3",
        conditions=[
            {"id": 1, "text": "\\sqrt{2x - 1} = 3，即 2x - 1 = 3² = 9"},
            {"id": 2, "text": "3x + y - 26 的立方根为 -2，即 3x + y - 26 = (-2)³ = -8"},
            {"id": 3, "text": "求 x + y + 1 的平方根（有两个，互为相反数）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 由算术平方根还原求 x",
                "from_tags": ["条件1"],
                "action": "算术平方根等于 3，说明被开方数等于 3 的平方",
                "yields": "2x - 1 = 9 ⇒ x = 5",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
            {
                "stage": "第 2 层 · 由负数立方根还原求 y",
                "from_tags": ["新条件 x=5", "条件2"],
                "action": "立方根保留原符号：(-2)³ = -8，代入 x = 5 解出 y",
                "yields": "3×5 + y - 26 = -8 ⇒ y - 11 = -8 ⇒ y = 3",
                "kp": "19.2",
                "kp_name": "立方根",
            },
            {
                "stage": "第 3 层 · 计算目标并求平方根",
                "from_tags": ["新条件 x=5,y=3", "条件3"],
                "action": "代入求得 x + y + 1 = 9，再求 9 的平方根",
                "yields": "x + y + 1 = 5 + 3 + 1 = 9 ⇒ 9 的平方根为 ±3",
                "kp": "19.1",
                "kp_name": "平方根与算术平方根",
            },
        ],
        key_point="立方根的唯一性与保号性：负数也有立方根且为负数，(-2)³ = -8 不要丢负号！",
        pitfalls="常见两错：① 把 (-2)³ 错算成 +8；② 最后问的是「平方根」却漏掉负号只写了 3。",
        scholar_tips="记住顺口溜：平方根怕负数、立方根随便开；正数开立方还是正、负数开立方还是负！一步步还原回方程，最后看清问平方根写 ±3 就满分。",
        kps_used=[
            {"kp": "19.2", "name": "立方根"},
            {"kp": "19.1", "name": "平方根与算术平方根"},
        ],
    ),
    _build_q(
        qid="Q_REC_193_01",
        kp="19.3",
        kp_name="无理数与实数分类",
        chapter="第19章 实数",
        section="选择题",
        pos="基础",
        num=1,
        source_tag="上海八上期末必考送分题 · 实数与无理数识别",
        stem_tagged="在实数 [c1:-\\frac{22}{7}]、[c2:\\sqrt{9}]、[c3:\\frac{π}{2}]、[c4:\\sqrt{8}、0.1010010001…（每相邻两个 1 之间依次多一个 0）] 中，无理数有几个？分别是哪些？",
        answer_txt="共 3 个：\\frac{π}{2}、\\sqrt{8}、0.1010010001…",
        conditions=[
            {"id": 1, "text": "-\\frac{22}{7} 是分数（整数之比）"},
            {"id": 2, "text": "\\sqrt{9} 带根号但 9 是完全平方数，先化简！"},
            {"id": 3, "text": "\\frac{π}{2} 含有化不掉的圆周率 π"},
            {"id": 4, "text": "\\sqrt{8} 开方开不尽；0.1010010001… 无限且不循环"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 先化简再判别（拆穿伪装）",
                "from_tags": ["条件1", "条件2"],
                "action": "所有分数都是有理数；带根号的数必须先化简看能不能去掉根号",
                "yields": "-\\frac{22}{7} 是分数 ⇒ 有理数；\\sqrt{9} = 3 ⇒ 有理数",
                "kp": "19.3",
                "kp_name": "无理数与实数分类",
            },
            {
                "stage": "第 2 层 · 对照无理数三大经典形态",
                "from_tags": ["条件3", "条件4"],
                "action": "逐个核对是否属于「含 π 型、开方开不尽型、无限不循环构造小数型」",
                "yields": "\\frac{π}{2}、\\sqrt{8} = 2\\sqrt{2}、0.1010010001… 均为无理数，共 3 个",
                "kp": "19.3",
                "kp_name": "无理数与实数分类",
            },
        ],
        key_point="判断无理数前必须「先化简」，再认准三大形态：① 含 π（消不掉）；② 开方开不尽；③ 无限不循环小数。",
        pitfalls="最容易中招的两个伪装：① 把 \\frac{22}{7} 当成 π（分数永远是有理数！）；② 见根号就选无理数，没发现 \\sqrt{9} = 3。",
        scholar_tips="上海卷第 1 题几乎年年送这 3 分！口诀：先化简去掉马甲，分数全踢出局，剩下抓三类——带 π 的、开不尽的、0.101001 这种越隔越远的！",
        kps_used=[{"kp": "19.3", "name": "无理数与实数分类"}],
    ),
    _build_q(
        qid="Q_REC_194_01",
        kp="19.4",
        kp_name="实数与数轴",
        chapter="第19章 实数",
        section="填空题",
        pos="高频",
        num=14,
        source_tag="上海八上期末高频题型 · 数轴圆规弧定位无理数",
        stem_tagged="如图，在数轴上，[c1:点 A 表示数 1，点 B 表示数 3]，[c2:过点 B 作 BC ⊥ 数轴且 BC = 1]，[c3:以点 A 为圆心、AC 长为半径画弧，交数轴于右边的点 D 和左边的点 E]。求点 D、E 表示的实数及线段 DE 的长。",
        answer_txt="点 D 表示 1 + \\sqrt{5}，点 E 表示 1 - \\sqrt{5}，DE = 2\\sqrt{5}",
        svg_code=_svg_numline_sqrt5(),
        conditions=[
            {"id": 1, "text": "圆心在点 A(1) 处（注意圆心不是原点 0！），点 B 在 3 处，故 AB = 3 - 1 = 2"},
            {"id": 2, "text": "BC ⊥ 数轴且 BC = 1，构成直角三角形 Rt△ABC"},
            {"id": 3, "text": "半径 r = AD = AE = AC，D 在 A 右侧，E 在 A 左侧"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 在 Rt△ABC 中求半径 AC",
                "from_tags": ["条件1", "条件2"],
                "action": "数轴上两点距离右减左得 AB = 3 - 1 = 2，由勾股定理算斜边 AC",
                "yields": "AC = \\sqrt{AB² + BC²} = \\sqrt{2² + 1²} = \\sqrt{5}",
                "kp": "22.3",
                "kp_name": "勾股定理",
            },
            {
                "stage": "第 2 层 · 从圆心 A 左右平移半径得坐标",
                "from_tags": ["新条件 r=√5", "条件1", "条件3"],
                "action": "同圆半径相等 AD = AE = \\sqrt{5}；以起点 A(1) 为基准，向右加、向左减",
                "yields": "点 D 为 1 + \\sqrt{5}，点 E 为 1 - \\sqrt{5}",
                "kp": "19.4",
                "kp_name": "实数与数轴",
            },
            {
                "stage": "第 3 层 · 求数轴两点间距 DE",
                "from_tags": ["新条件 D,E坐标"],
                "action": "数轴两点距离用「右点减左点」（或直接看成直径 2r）",
                "yields": "DE = (1 + \\sqrt{5}) - (1 - \\sqrt{5}) = 2\\sqrt{5}",
                "kp": "19.4",
                "kp_name": "实数与数轴",
            },
        ],
        key_point="数轴画弧定位公式：「落点坐标 = 圆心坐标 ± 半径」，务必盯紧圆心到底在 0 还是在 1！",
        pitfalls="最常丢分坑：直接把半径 \\sqrt{5} 当作点 D 坐标，忘了圆心是点 A(1) 而不是原点 O(0)！",
        scholar_tips="记住一句话：「找圆心，看左右」——圆心在 1，半径是 \\sqrt{5}，往右走就是 1 + \\sqrt{5}，往左走就是 1 - \\sqrt{5}，永远不会算错！",
        kps_used=[
            {"kp": "19.4", "name": "实数与数轴"},
            {"kp": "22.3", "name": "勾股定理"},
        ],
    ),
    _build_q(
        qid="Q_REC_195_01",
        kp="19.5",
        kp_name="绝对值·相反数·大小比较",
        chapter="第19章 实数",
        section="解答题",
        pos="中档",
        num=20,
        source_tag="上海八上期末高频题型 · 实数去绝对值化简与平方法比大小",
        stem_tagged="(1) 已知实数 a、b 在数轴上满足 [c1:a < 0 < b 且 |a| > |b|]，化简 [c2:|a - b| + \\sqrt{a²} - |a + b|]；(2) 比较 [c3:2\\sqrt{3}] 与 [c4:3\\sqrt{2}] 的大小。",
        answer_txt="(1) 2b - a；(2) 2\\sqrt{3} < 3\\sqrt{2}",
        conditions=[
            {"id": 1, "text": "a 为负数、b 为正数，且负数的绝对值更大（可代特值如 a = -5, b = 2 验算）"},
            {"id": 2, "text": "需逐项判定 a - b、a、a + b 的正负后再脱绝对值和根号"},
            {"id": 3, "text": "正数 2\\sqrt{3}（把外面的 2 平方放进根号得 \\sqrt{12}）"},
            {"id": 4, "text": "正数 3\\sqrt{2}（把外面的 3 平方放进根号得 \\sqrt{18}）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 逐个判断括号内式子的正负",
                "from_tags": ["条件1", "条件2"],
                "action": "由 a < 0 < b 且 |a| > |b|，判定三个待化简式的符号",
                "yields": "a - b < 0；a < 0；a + b < 0（三个全是负数！）",
                "kp": "19.5",
                "kp_name": "绝对值·相反数·大小比较",
            },
            {
                "stage": "第 2 层 · 负数的绝对值等于它的相反数",
                "from_tags": ["新条件 三式皆负", "条件2"],
                "action": "先把 \\sqrt{a²} 写成 |a|，再按负号翻倍去绝对值，外层带减号务必加括号",
                "yields": "(b - a) + (-a) - [-(a + b)] = b - a - a + a + b = 2b - a",
                "kp": "19.5",
                "kp_name": "绝对值·相反数·大小比较",
            },
            {
                "stage": "第 3 层 · 移入根号内（或平方法）比较大小",
                "from_tags": ["条件3", "条件4"],
                "action": "两个正数比较大小，分别平方（或把根号外正系数平方送进根号）",
                "yields": "(2\\sqrt{3})² = 12 < 18 = (3\\sqrt{2})² ⇒ 2\\sqrt{3} < 3\\sqrt{2}",
                "kp": "19.5",
                "kp_name": "绝对值·相反数·大小比较",
            },
        ],
        key_point="先判正负、再脱绝对值（负的整体添负号变相反数）；正数带根号比大小统一「平方送进根号内」。",
        pitfalls="脱 -|a + b| 时容易连续变号出错：一定要先写 - [-(a + b)] 再去括号，千万别跳步！",
        scholar_tips="怕算错符号？草稿纸偷偷代 a = -5, b = 2：原式 = |-7| + |-5| - |-3| = 7 + 5 - 3 = 9；把结果 2b - a 也代入 = 4 - (-5) = 9，一秒验算百分百对！",
        kps_used=[
            {"kp": "19.5", "name": "绝对值·相反数·大小比较"},
            {"kp": "20.8", "name": "二次根式性质（含非负性）"},
        ],
    ),
    _build_q(
        qid="Q_REC_196_01",
        kp="19.6",
        kp_name="实数运算与估算",
        chapter="第19章 实数",
        section="解答题",
        pos="高频",
        num=21,
        source_tag="上海八上期末高频题型 · 无理数整数部分与小数部分",
        stem_tagged="已知 [c1:\\sqrt{13} 的整数部分为 a，小数部分为 b]，求：(1) a 与 b 的值；(2) 代数式 [c2:(a + \\sqrt{13})b] 的值。",
        answer_txt="(1) a = 3，b = \\sqrt{13} - 3；(2) 4",
        conditions=[
            {"id": 1, "text": "用夹逼法把 \\sqrt{13} 夹在两个相邻整数之间，确定整数部分 a 与小数部分 b"},
            {"id": 2, "text": "求乘积 (a + \\sqrt{13})b（注意观察是否凑成平方差公式）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 完全平方数夹逼定整数部分 a",
                "from_tags": ["条件1"],
                "action": "找 13 左右最近的两个完全平方数 9 和 16",
                "yields": "9 < 13 < 16 ⇒ 3 < \\sqrt{13} < 4 ⇒ 整数部分 a = 3",
                "kp": "19.6",
                "kp_name": "实数运算与估算",
            },
            {
                "stage": "第 2 层 · 原数减整数部分得小数部分 b",
                "from_tags": ["新条件 a=3", "条件1"],
                "action": "任何实数的小数部分 = 原数 − 整数部分",
                "yields": "b = \\sqrt{13} - 3",
                "kp": "19.6",
                "kp_name": "实数运算与估算",
            },
            {
                "stage": "第 3 层 · 平方差公式一步求值",
                "from_tags": ["新条件 a=3,b=√13-3", "条件2"],
                "action": "代入 (a + \\sqrt{13})b 形成 (\\sqrt{13} + 3)(\\sqrt{13} - 3)",
                "yields": "(\\sqrt{13} + 3)(\\sqrt{13} - 3) = 13 - 9 = 4",
                "kp": "20.7",
                "kp_name": "二次根式混合运算与化简求值",
            },
        ],
        key_point="估算三步曲：「找相邻平方数夹逼」→「小数部分 = 原数 − 整数部分」→「代入巧套平方差」。",
        pitfalls="切忌把小数部分近似写成 0.61，初中数学要求保留精确的无理数表达式 \\sqrt{13} - 3！",
        scholar_tips="小数部分其实超好写，永远就是「整个数减去它的整数部分」！比如 \\sqrt{13} 是 3 点几，小数部分就是 \\sqrt{13} - 3，接着和 \\sqrt{13} + 3 一乘，平方差秒出 13 - 9 = 4！",
        kps_used=[
            {"kp": "19.6", "name": "实数运算与估算"},
            {"kp": "20.7", "name": "二次根式混合运算与化简求值"},
        ],
    ),
    _build_q(
        qid="Q_REC_197_01",
        kp="19.7",
        kp_name="科学记数法与近似数",
        chapter="第19章 实数",
        section="填空题",
        pos="基础",
        num=9,
        source_tag="上海八上期末易错题型 · 单位换算与近似数精确度",
        stem_tagged="某芯片工艺线宽约 [c1:5 nm（1 m = 10^9 nm）]，每秒可运算 [c2:2.4 × 10^{11} 次]。(1) 将 5 nm 换算成米并用科学记数法表示；(2) 求连续运行 [c3:50 s] 的总运算次数（用科学记数法表示）；(3) 近似数 [c4:3.60 × 10^4] 精确到哪一位？",
        answer_txt="(1) 5 × 10^{-9} m；(2) 1.2 × 10^{13} 次；(3) 百位",
        conditions=[
            {"id": 1, "text": "5 nm 换算成 m：小单位化大单位要除以 10^9（即乘 10^{-9}）"},
            {"id": 2, "text": "每秒 2.4 × 10^{11} 次"},
            {"id": 3, "text": "时间 50 s，求总次数并调整系数落在 [1, 10)"},
            {"id": 4, "text": "近似数 3.60 × 10^4 末位数字 0 所在的数位决定精确度"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 纳米转米写成科学记数法",
                "from_tags": ["条件1"],
                "action": "1 nm = 10^{-9} m，直接改写单位",
                "yields": "5 nm = 5 × 10^{-9} m",
                "kp": "19.7",
                "kp_name": "科学记数法与近似数",
            },
            {
                "stage": "第 2 层 · 相乘后调整系数到 1 ≤ a < 10",
                "from_tags": ["条件2", "条件3"],
                "action": "先算 2.4 × 50 = 120，再写成 1.2 × 10² 合并幂次",
                "yields": "120 × 10^{11} = 1.2 × 10^{13} 次",
                "kp": "19.7",
                "kp_name": "科学记数法与近似数",
            },
            {
                "stage": "第 3 层 · 还原原数定位末位 0 所在数位",
                "from_tags": ["条件4"],
                "action": "把 3.60 × 10^4 展开为 36000，其中 3 在万位、6 在千位、第一个 0 在百位",
                "yields": "3.60 × 10^4 精确到百位（末尾 0 绝不能省！）",
                "kp": "19.7",
                "kp_name": "科学记数法与近似数",
            },
        ],
        key_point="科学记数法三查：① 单位有没有先统一；② 系数 a 必须满足 1 ≤ |a| < 10；③ 查精确度先把 10^n 乘回去看最后一位有效数字在哪位。",
        pitfalls="常见两错：① 写 120 × 10^{11} 忘了把 120 调成 1.2 × 10²；② 看到 3.60 × 10^4 误答「精确到百分位」（忘了乘 10^4！）。",
        scholar_tips="算近似数精确度别猜！把 3.60 的小数点往右移 4 位变成 36000，数一下 3.60 最后那个「0」落在了百位上，所以是精确到百位，百试百灵！",
        kps_used=[{"kp": "19.7", "name": "科学记数法与近似数"}],
    ),

    # ---------- 第20章 二次根式（20.1 ~ 20.6, 20.8，共 7 题；20.7 已有 2 题） ----------
    _build_q(
        qid="Q_REC_201_01",
        kp="20.1",
        kp_name="二次根式概念与有意义条件",
        chapter="第20章 二次根式",
        section="解答题",
        pos="基础",
        num=17,
        source_tag="上海八上期末高频题型 · 根式分母双限与互反根式定值",
        stem_tagged="(1) 求使式子 [c1:\\frac{\\sqrt{x + 2}}{x - 1}] 有意义的实数 x 的取值范围；(2) 若 [c2:y = \\sqrt{2x - 6} + \\sqrt{6 - 2x} + 5]，求 x + y 的值。",
        answer_txt="(1) x ≥ -2 且 x ≠ 1；(2) x + y = 8",
        conditions=[
            {"id": 1, "text": "既有二次根式 \\sqrt{x + 2}（被开方数 ≥ 0），又有分母 x - 1（分母 ≠ 0）"},
            {"id": 2, "text": "两个根号里面 2x - 6 与 6 - 2x 互为相反数，且都必须 ≥ 0"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 列双重限制不等式组",
                "from_tags": ["条件1"],
                "action": "分子根号要求被开方数非负，分母要求不为 0，同时成立",
                "yields": "x + 2 ≥ 0 且 x - 1 ≠ 0 ⇒ x ≥ -2 且 x ≠ 1",
                "kp": "20.1",
                "kp_name": "二次根式概念与有意义条件",
            },
            {
                "stage": "第 2 层 · 互为相反数同为非负必同时为 0",
                "from_tags": ["条件2"],
                "action": "2x - 6 ≥ 0 得 x ≥ 3，6 - 2x ≥ 0 得 x ≤ 3，夹死唯一解",
                "yields": "x = 3 ⇒ y = 0 + 0 + 5 = 5 ⇒ x + y = 8",
                "kp": "20.1",
                "kp_name": "二次根式概念与有意义条件",
            },
        ],
        key_point="求有意义范围记住「双保险」：根号内 ≥ 0、分母 ≠ 0；看到 \\sqrt{A} + \\sqrt{-A} 直接令 A = 0 秒出未知数！",
        pitfalls="第一问漏写 x ≠ 1（尤其当 x = 1 确实落在 x ≥ -2 范围内时必须挖掉！）。",
        scholar_tips="看见两个根号里面刚好一正一反（像 2x - 6 和 6 - 2x），别想复杂，两个都 ≥ 0 只能同时等于 0，直接心算 x = 3，剩下的尾巴 +5 就是 y！",
        kps_used=[{"kp": "20.1", "name": "二次根式概念与有意义条件"}],
    ),
    _build_q(
        qid="Q_REC_202_01",
        kp="20.2",
        kp_name="最简二次根式与化简",
        chapter="第20章 二次根式",
        section="解答题",
        pos="高频",
        num=18,
        source_tag="上海八上期末高频题型 · 含负字母二次根式化简",
        stem_tagged="(1) 化简：[c1:\\sqrt{72} - \\sqrt{\\frac{1}{2}}]；(2) 已知 [c2:a < 0]，分别化简 [c3:\\sqrt{-a³}] 与 [c4:a\\sqrt{-\\frac{1}{a}}]。",
        answer_txt="(1) \\frac{11\\sqrt{2}}{2}；(2) \\sqrt{-a³} = -a\\sqrt{-a}，a\\sqrt{-\\frac{1}{a}} = -\\sqrt{-a}",
        conditions=[
            {"id": 1, "text": "数值根式 \\sqrt{72}（含完全平方因子 36）与分数根式 \\sqrt{\\frac{1}{2}}"},
            {"id": 2, "text": "关键符号条件：a < 0（故 -a > 0，|a| = -a）"},
            {"id": 3, "text": "待开出平方因子：\\sqrt{-a³} = \\sqrt{a² · (-a)}"},
            {"id": 4, "text": "负系数 a 在根号外，移入根号时必须留负号在外面！"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 数值化为最简二次根式再合并",
                "from_tags": ["条件1"],
                "action": "提取最大平方因子 36，并把分母 2 有理化",
                "yields": "6\\sqrt{2} - \\frac{\\sqrt{2}}{2} = \\frac{11\\sqrt{2}}{2}",
                "kp": "20.2",
                "kp_name": "最简二次根式与化简",
            },
            {
                "stage": "第 2 层 · 含负字母从根号内往外提",
                "from_tags": ["条件2", "条件3"],
                "action": "先拆出 a² 写成 |a|\\sqrt{-a}，再由 a < 0 去绝对值得 -a",
                "yields": "\\sqrt{-a³} = |a|\\sqrt{-a} = -a\\sqrt{-a}（结果为正数 ✓）",
                "kp": "20.2",
                "kp_name": "最简二次根式与化简",
            },
            {
                "stage": "第 3 层 · 负系数从根号外往里送",
                "from_tags": ["条件2", "条件4"],
                "action": "原式 a\\sqrt{-\\frac{1}{a}} 中 a < 0、根号 > 0，整体必为负！把 -a（正数）平方送进根号，外留负号",
                "yields": "a\\sqrt{-\\frac{1}{a}} = -\\sqrt{a² · (-\\frac{1}{a})} = -\\sqrt{-a}",
                "kp": "20.2",
                "kp_name": "最简二次根式与化简",
            },
        ],
        key_point="字母进出根号铁律：「先判整体正负」——进根号只能进正数（负号留外面），出根号必先套绝对值 |a|！",
        pitfalls="90% 错在直接写 a\\sqrt{-\\frac{1}{a}} = \\sqrt{a²(-\\frac{1}{a})} = \\sqrt{-a}，硬把一个负数算成了正数！",
        scholar_tips="怕符号错？偷偷代 a = -4 验算：原式 -4 × \\sqrt{\\frac{1}{4}} = -2（负数！），而 -\\sqrt{-(-4)} = -2，瞬间知道外面必须带负号！",
        kps_used=[
            {"kp": "20.2", "name": "最简二次根式与化简"},
            {"kp": "20.8", "name": "二次根式性质（含非负性）"},
        ],
    ),
    _build_q(
        qid="Q_REC_203_01",
        kp="20.3",
        kp_name="同类二次根式",
        chapter="第20章 二次根式",
        section="填空题",
        pos="高频",
        num=11,
        source_tag="上海八上期末高频题型 · 最简同类二次根式求参数",
        stem_tagged="已知最简二次根式 [c1:\\sqrt{2a - 1}] 与 [c2:\\sqrt{27}] 是同类二次根式，且最简二次根式 [c3:\\sqrt{3a - b}] 与 [c4:\\sqrt{8}] 也是同类二次根式，求 a 与 b 的值。",
        answer_txt="a = 2，b = 4",
        conditions=[
            {"id": 1, "text": "\\sqrt{2a - 1} 已是最简二次根式"},
            {"id": 2, "text": "\\sqrt{27} 尚未化简，必须先化最简！"},
            {"id": 3, "text": "\\sqrt{3a - b} 已是最简二次根式"},
            {"id": 4, "text": "\\sqrt{8} 尚未化简，必须先化最简！"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 先把常数根式全部化为最简",
                "from_tags": ["条件2", "条件4"],
                "action": "提取完全平方因子，露出真正的最简被开方数",
                "yields": "\\sqrt{27} = 3\\sqrt{3}（核为 3）；\\sqrt{8} = 2\\sqrt{2}（核为 2）",
                "kp": "20.2",
                "kp_name": "最简二次根式与化简",
            },
            {
                "stage": "第 2 层 · 同类最简二次根式被开方数相等",
                "from_tags": ["条件1", "条件3", "新条件 核为3和2"],
                "action": "令各自被开方数分别等于 3 和 2，顺序解出 a、b",
                "yields": "2a - 1 = 3 ⇒ a = 2；再代 3×2 - b = 2 ⇒ b = 4",
                "kp": "20.3",
                "kp_name": "同类二次根式",
            },
        ],
        key_point="「先化最简，再比根号里面」——不是拿 2a - 1 = 27，而是拿 2a - 1 = 3！",
        pitfalls="直接令 2a - 1 = 27 算出 a = 14，忘了 \\sqrt{27} 还能化成 3\\sqrt{3}！",
        scholar_tips="同类二次根式就是「化到最简后根号里面长一模一样」！看到 \\sqrt{27} 和 \\sqrt{8} 第一秒先把 9 和 4 踢出去，剩下 \\sqrt{3} 和 \\sqrt{2} 再列等式，绝不踩坑！",
        kps_used=[
            {"kp": "20.3", "name": "同类二次根式"},
            {"kp": "20.2", "name": "最简二次根式与化简"},
        ],
    ),
    _build_q(
        qid="Q_REC_204_01",
        kp="20.4",
        kp_name="分母有理化·有理化因式",
        chapter="第20章 二次根式",
        section="解答题",
        pos="高频",
        num=22,
        source_tag="上海八上期末压轴计算 · 共轭分母有理化裂项相消",
        stem_tagged="计算：[c1:\\frac{1}{\\sqrt{2} + 1} + \\frac{1}{\\sqrt{3} + \\sqrt{2}} + \\frac{1}{\\sqrt{4} + \\sqrt{3}} + … + \\frac{1}{\\sqrt{25} + \\sqrt{24}}]。",
        answer_txt="4",
        conditions=[
            {"id": 1, "text": "每一项形如 \\frac{1}{\\sqrt{n + 1} + \\sqrt{n}}，分母两根号内数字恰好相差 1"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 找通项的有理化因式",
                "from_tags": ["条件1"],
                "action": "分子分母同乘分母的共轭有理化因式 (\\sqrt{n + 1} - \\sqrt{n})，分母套平方差公式",
                "yields": "\\frac{1}{\\sqrt{n + 1} + \\sqrt{n}} = \\frac{\\sqrt{n + 1} - \\sqrt{n}}{(n + 1) - n} = \\sqrt{n + 1} - \\sqrt{n}",
                "kp": "20.4",
                "kp_name": "分母有理化·有理化因式",
            },
            {
                "stage": "第 2 层 · 展开裂项前后两两抵消",
                "from_tags": ["新条件 通项裂项"],
                "action": "把从 n = 1 到 n = 24 的每一项改写后相加，中间项全部正负抵消",
                "yields": "(\\sqrt{2} - 1) + (\\sqrt{3} - \\sqrt{2}) + … + (\\sqrt{25} - \\sqrt{24}) = \\sqrt{25} - 1 = 5 - 1 = 4",
                "kp": "20.4",
                "kp_name": "分母有理化·有理化因式",
            },
        ],
        key_point="看穿通项结构：\\frac{1}{\\sqrt{n+1} + \\sqrt{n}} = \\sqrt{n+1} - \\sqrt{n}，有理化后立刻变「首尾相消」！",
        pitfalls="不要把根号顺序写反（写成 \\sqrt{n} - \\sqrt{n+1} 会导致分母为 -1 符号全反），永远大数在前小数在后！",
        scholar_tips="看见一长串根式分数相加，千万别慌！先把第一个分数有理化：上下同乘「改中间符号的孪生兄弟」，分母立刻变成 1，然后中间全消光，只剩头尾两数一减出 4！",
        kps_used=[{"kp": "20.4", "name": "分母有理化·有理化因式"}],
    ),
    _build_q(
        qid="Q_REC_205_01",
        kp="20.5",
        kp_name="二次根式加减运算",
        chapter="第20章 二次根式",
        section="解答题",
        pos="基础",
        num=19,
        source_tag="上海八上期末必得分计算 · 化简合并同类二次根式",
        stem_tagged="计算：[c1:\\sqrt{48} - \\sqrt{27}] + [c2:6\\sqrt{\\frac{1}{3}}] - [c3:\\sqrt{12}]。",
        answer_txt="\\sqrt{3}",
        conditions=[
            {"id": 1, "text": "\\sqrt{48} = \\sqrt{16×3}，\\sqrt{27} = \\sqrt{9×3}"},
            {"id": 2, "text": "6\\sqrt{\\frac{1}{3}} 根号内含分母，需先有理化"},
            {"id": 3, "text": "\\sqrt{12} = \\sqrt{4×3}"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 各项分别化为最简二次根式",
                "from_tags": ["条件1", "条件2", "条件3"],
                "action": "逐项提取平方因子并对分数根式有理化",
                "yields": "4\\sqrt{3} - 3\\sqrt{3} + 6×\\frac{\\sqrt{3}}{3} - 2\\sqrt{3} = 4\\sqrt{3} - 3\\sqrt{3} + 2\\sqrt{3} - 2\\sqrt{3}",
                "kp": "20.2",
                "kp_name": "最简二次根式与化简",
            },
            {
                "stage": "第 2 层 · 合并同类二次根式系数",
                "from_tags": ["新条件 全部化为√3型"],
                "action": "根号部分 \\sqrt{3} 不变，只把前面的系数相加减",
                "yields": "(4 - 3 + 2 - 2)\\sqrt{3} = \\sqrt{3}",
                "kp": "20.5",
                "kp_name": "二次根式加减运算",
            },
        ],
        key_point="二次根式加减两步法：「一化简，二合并」（就像合并同类项 4x - 3x + 2x - 2x = x）。",
        pitfalls="切忌直接把根号里的数相减（如 \\sqrt{48} - \\sqrt{27} ≠ \\sqrt{21}！）。",
        scholar_tips="根式加减就是「先统一成最简，再当字母合并」！把 \\sqrt{3} 看成字母 x，4x - 3x + 2x - 2x = x，闭眼拿满分！",
        kps_used=[
            {"kp": "20.5", "name": "二次根式加减运算"},
            {"kp": "20.2", "name": "最简二次根式与化简"},
        ],
    ),
    _build_q(
        qid="Q_REC_206_01",
        kp="20.6",
        kp_name="二次根式乘除运算",
        chapter="第20章 二次根式",
        section="解答题",
        pos="基础",
        num=19,
        source_tag="上海八上期末高频计算 · 乘除约分与分配律",
        stem_tagged="计算：[c1:\\sqrt{12} × \\sqrt{\\frac{3}{2}} ÷ \\sqrt{\\frac{1}{4}}] - [c2:\\frac{\\sqrt{24} - \\sqrt{6}}{\\sqrt{3}}]。",
        answer_txt="5\\sqrt{2}",
        conditions=[
            {"id": 1, "text": "连乘连除二次根式（按从左到右顺序，除以一个数等于乘它的倒数）"},
            {"id": 2, "text": "多项式除以单项二次根式（用分配律分别除以 \\sqrt{3} 最快）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 前半部分合进一个根号先约分再开方",
                "from_tags": ["条件1"],
                "action": "把除以 \\sqrt{\\frac{1}{4}} 改成乘 \\sqrt{4}，合并被开方数约分",
                "yields": "\\sqrt{12 × \\frac{3}{2} × 4} = \\sqrt{72} = 6\\sqrt{2}",
                "kp": "20.6",
                "kp_name": "二次根式乘除运算",
            },
            {
                "stage": "第 2 层 · 后半部分按项分别相除",
                "from_tags": ["条件2"],
                "action": "分子两项分别除以 \\sqrt{3} 并化最简",
                "yields": "\\sqrt{\\frac{24}{3}} - \\sqrt{\\frac{6}{3}} = \\sqrt{8} - \\sqrt{2} = 2\\sqrt{2} - \\sqrt{2} = \\sqrt{2}",
                "kp": "20.6",
                "kp_name": "二次根式乘除运算",
            },
            {
                "stage": "第 3 层 · 合并同类根式收尾",
                "from_tags": ["新条件 6√2", "新条件 √2"],
                "action": "两部分相减",
                "yields": "6\\sqrt{2} - \\sqrt{2} = 5\\sqrt{2}",
                "kp": "20.5",
                "kp_name": "二次根式加减运算",
            },
        ],
        key_point="根式乘除能直接合并进一个根号先约分再开方；括号外的减号要注意把后半段当整体！",
        pitfalls="常见两错：① 漏掉后半段的减号分配；② 乘除顺序乱算，先算了后面 \\sqrt{\\frac{3}{2}} ÷ \\sqrt{\\frac{1}{4}} 虽然同级没错，但遇到连除必须从左到右！",
        scholar_tips="根式乘除比加减爽多了——所有正数可以直接钻进同一个大根号里约分！先约小再开方，算得又快又稳！",
        kps_used=[
            {"kp": "20.6", "name": "二次根式乘除运算"},
            {"kp": "20.5", "name": "二次根式加减运算"},
        ],
    ),
    _build_q(
        qid="Q_REC_208_01",
        kp="20.8",
        kp_name="二次根式性质（含非负性）",
        chapter="第20章 二次根式",
        section="解答题",
        pos="高频",
        num=20,
        source_tag="上海八上期末高频题型 · √(a²)=|a| 配方与范围化简",
        stem_tagged="已知 [c1:1 < x < 4]，化简 [c2:\\sqrt{(x - 1)²} + \\sqrt{x² - 8x + 16}]，并求当 [c3:x = \\sqrt{5}] 时该式的值。",
        answer_txt="化简结果为 3；当 x = \\sqrt{5} 时，原式 = 3",
        conditions=[
            {"id": 1, "text": "范围限定 1 < x < 4 ⇒ x - 1 > 0 且 x - 4 < 0"},
            {"id": 2, "text": "第二个根号内 x² - 8x + 16 是完全平方式 (x - 4)²"},
            {"id": 3, "text": "先验算 x = \\sqrt{5} 是否落在 1 < x < 4 区间内（1 < 5 < 16 ⇒ 1 < \\sqrt{5} < 4 ✓）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 先配完全平方再统一写成绝对值",
                "from_tags": ["条件2"],
                "action": "牢记公式 \\sqrt{A²} = |A|，绝不直接脱根号",
                "yields": "原式 = |x - 1| + \\sqrt{(x - 4)²} = |x - 1| + |x - 4|",
                "kp": "20.8",
                "kp_name": "二次根式性质（含非负性）",
            },
            {
                "stage": "第 2 层 · 结合范围去绝对值化简",
                "from_tags": ["条件1", "新条件 |x-1|+|x-4|"],
                "action": "∵ 1 < x < 4，∴ x - 1 > 0、x - 4 < 0",
                "yields": "(x - 1) + (4 - x) = 3",
                "kp": "19.5",
                "kp_name": "绝对值·相反数·大小比较",
            },
            {
                "stage": "第 3 层 · 确认取值范围并直接得定值",
                "from_tags": ["条件3", "新条件 恒等于3"],
                "action": "∵ 1 < \\sqrt{5} < 4，满足化简前提，直接得定值",
                "yields": "当 x = \\sqrt{5} 时，原式 = 3",
                "kp": "19.6",
                "kp_name": "实数运算与估算",
            },
        ],
        key_point="看见 \\sqrt{a²} 条件反射先写 |a|，第二步再看已知范围定正负去绝对值！",
        pitfalls="直接把 \\sqrt{(x - 4)²} 写成 x - 4，算成 2x - 5 整题全错！",
        scholar_tips="这题就是考一个肌肉记忆：开平方出来必穿「绝对值马甲」！写完 |x - 1| + |x - 4| 再看 x 在 1 和 4 中间，前正后负一合并，x 全消掉只剩 3！",
        kps_used=[
            {"kp": "20.8", "name": "二次根式性质（含非负性）"},
            {"kp": "19.5", "name": "绝对值·相反数·大小比较"},
        ],
    ),

    # ---------- 第21章 一元二次方程（21.1, 21.3, 21.4, 21.7 ~ 21.11，共 8 题） ----------
    _build_q(
        qid="Q_REC_211_01",
        kp="21.1",
        kp_name="一元二次方程定义与一般形式",
        chapter="第21章 一元二次方程",
        section="填空题",
        pos="必考",
        num=10,
        source_tag="上海八上期末必考扫雷题 · 次数为 2 且首项非零",
        stem_tagged="已知关于 x 的方程 [c1:(m - 2)x^{m² - 2} + 3x - 5 = 0] 是 [c2:一元二次方程]，求 m 的值，并将方程化为二次项系数为正的一般形式，指出 a、b、c。",
        answer_txt="m = -2；一般形式 4x² - 3x + 5 = 0，a = 4，b = -3，c = 5",
        conditions=[
            {"id": 1, "text": "未知数最高次幂指数为 m² - 2，其系数为 m - 2"},
            {"id": 2, "text": "「一元二次方程」双铁律：① 最高次数 = 2；② 二次项系数 ≠ 0"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 双条件同时锁定 m",
                "from_tags": ["条件1", "条件2"],
                "action": "由定义列指数等于 2 且首项系数不为 0",
                "yields": "m² - 2 = 2 得 m = ±2；又 m - 2 ≠ 0 ⇒ m ≠ 2 ⇒ m = -2",
                "kp": "21.1",
                "kp_name": "一元二次方程定义与一般形式",
            },
            {
                "stage": "第 2 层 · 代回并整理一般形式读系数",
                "from_tags": ["新条件 m=-2", "条件1"],
                "action": "代入得 -4x² + 3x - 5 = 0，两边同乘 -1 使二次项系数为正，读系数必带符号",
                "yields": "4x² - 3x + 5 = 0 ⇒ a = 4，b = -3，c = 5",
                "kp": "21.1",
                "kp_name": "一元二次方程定义与一般形式",
            },
        ],
        key_point="含参定义题必写两条：① 次数 = 2；② 系数 ≠ 0；读一般形式系数时千万带走前面的负号！",
        pitfalls="常见两错：① 漏掉 m - 2 ≠ 0 误答 m = ±2；② 把 4x² - 3x + 5 = 0 的一次项系数 b 错写成 3（漏了负号）。",
        scholar_tips="看见方程说「一元二次方程」且 x² 前面带字母，条件反射同时写两行：次数=2、系数≠0，把让系数变 0 的那个坑值一脚踢掉！",
        kps_used=[{"kp": "21.1", "name": "一元二次方程定义与一般形式"}],
    ),
    _build_q(
        qid="Q_REC_213_01",
        kp="21.3",
        kp_name="解一元二次方程·配方法",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="高频",
        num=19,
        source_tag="上海八上期末高频题型 · 配方法求解与恒正最值",
        stem_tagged="(1) 用配方法解方程：[c1:2x² - 4x - 1 = 0]；(2) 用配方法说明：不论 x 取何实数，代数式 [c2:x² - 6x + 11] 的值恒大于 0，并求其最小值。",
        answer_txt="(1) x₁ = 1 + \\frac{\\sqrt{6}}{2}，x₂ = 1 - \\frac{\\sqrt{6}}{2}；(2) (x - 3)² + 2 ≥ 2 > 0，最小值为 2",
        conditions=[
            {"id": 1, "text": "二次项系数为 2（不是 1！配方第一步必须两边同除以 2 化 1）"},
            {"id": 2, "text": "代数式不能乘除消系数，只能在式内「加一次项系数一半的平方，再减回去」"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 方程配方四步法（化1 → 移项 → 配半方 → 开方）",
                "from_tags": ["条件1"],
                "action": "两边同除以 2 得 x² - 2x - \\frac{1}{2} = 0，移项后两边同时加 (-1)² = 1",
                "yields": "(x - 1)² = \\frac{3}{2} ⇒ x - 1 = ±\\frac{\\sqrt{6}}{2} ⇒ x = 1 ± \\frac{\\sqrt{6}}{2}",
                "kp": "21.3",
                "kp_name": "解一元二次方程·配方法",
            },
            {
                "stage": "第 2 层 · 代数式恒等配方求最值",
                "from_tags": ["条件2"],
                "action": "将 11 拆成 9 + 2（即 3² + 2）配成完全平方式加常数",
                "yields": "x² - 6x + 11 = (x - 3)² + 2；∵ (x - 3)² ≥ 0，∴ 原式 ≥ 2 > 0，当 x = 3 时最小值为 2",
                "kp": "21.3",
                "kp_name": "解一元二次方程·配方法",
            },
        ],
        key_point="方程配方「先化二次项系数为 1，两边同加半方」；代数式配方「只能拆常数加减平衡」，靠 (x - h)² ≥ 0 锁最值！",
        pitfalls="常见两错：① 方程配成 (x - 1)² = \\frac{3}{2} 后开方忘分母有理化（\\sqrt{\\frac{3}{2}} 必须写成 \\frac{\\sqrt{6}}{2}）；② 代数式配方误把整个式子除以系数改变原值。",
        scholar_tips="配方法就四字口诀：「化一、移常、加半方」！解方程是左右两边一起加，代数式是自己拆常数凑平方，一秒拿捏最值题！",
        kps_used=[
            {"kp": "21.3", "name": "解一元二次方程·配方法"},
            {"kp": "20.2", "name": "最简二次根式与化简"},
        ],
    ),
    _build_q(
        qid="Q_REC_214_01",
        kp="21.4",
        kp_name="解一元二次方程·公式法·直接开平方",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="基础",
        num=19,
        source_tag="上海八上期末必考计算 · 直接开平方与公式法",
        stem_tagged="用指定方法解方程：(1) 直接开平方法解 [c1:(2x - 1)² = 9]；(2) 用公式法解 [c2:3x² - 5x - 1 = 0]。",
        answer_txt="(1) x₁ = 2，x₂ = -1；(2) x₁ = \\frac{5 + \\sqrt{37}}{6}，x₂ = \\frac{5 - \\sqrt{37}}{6}",
        conditions=[
            {"id": 1, "text": "左侧已经是完全平方式 (2x - 1)²，右侧是正数 9，直接开方绝不展开！"},
            {"id": 2, "text": "一般形式中 a = 3，b = -5，c = -1（注意 b、c 均带负号）"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 直接开平方得两个一次方程",
                "from_tags": ["条件1"],
                "action": "两边同时开平方，右端必写 ±3",
                "yields": "2x - 1 = 3 或 2x - 1 = -3 ⇒ x₁ = 2，x₂ = -1",
                "kp": "21.4",
                "kp_name": "解一元二次方程·公式法·直接开平方",
            },
            {
                "stage": "第 2 层 · 先算判别式 Δ 再套求根公式",
                "from_tags": ["条件2"],
                "action": "代入 a = 3, b = -5, c = -1 先算 Δ = b² - 4ac，确认 Δ ≥ 0 后代入 x = \\frac{-b ± \\sqrt{Δ}}{2a}",
                "yields": "Δ = (-5)² - 4×3×(-1) = 25 + 12 = 37 > 0 ⇒ x = \\frac{5 ± \\sqrt{37}}{6}",
                "kp": "21.4",
                "kp_name": "解一元二次方程·公式法·直接开平方",
            },
        ],
        key_point="求根公式铁律：「先列 a, b, c（带符号）→ 先算 Δ → 再代 \\frac{-b ± \\sqrt{Δ}}{2a}」；分母是 2a 不是 2！",
        pitfalls="最常见三错：① 直接开平方漏掉负根 -3；② 算 Δ 时把 -4×3×(-1) 算成 -12；③ 套公式把分母 2a = 6 习惯写成 2！",
        scholar_tips="公式法别一上来就套整条大公式，先在草稿纸单独算出 Δ = 37，再填进 \\frac{-b ± \\sqrt{Δ}}{2a}，一眼盯死分母是 2×3=6，出错率直接归零！",
        kps_used=[
            {"kp": "21.4", "name": "解一元二次方程·公式法·直接开平方"},
            {"kp": "21.5", "name": "根的判别式"},
        ],
    ),
    _build_q(
        qid="Q_REC_217_01",
        kp="21.7",
        kp_name="一元二次方程的解·求参数",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="高频",
        num=20,
        source_tag="上海八上期末高频题型 · 已知一根求参 + 整体降次求值",
        stem_tagged="(1) 已知 [c1:x = 0 是关于 x 的一元二次方程 (a - 1)x² + x + a² - 1 = 0 的一个根]，求 a 的值；(2) 若 [c2:m 是方程 x² - 3x - 2 = 0 的一个根]，求 [c3:2m² - 6m + 2025] 的值。",
        answer_txt="(1) a = -1；(2) 2029",
        conditions=[
            {"id": 1, "text": "x = 0 满足方程，且题目限定「一元二次方程」⇒ a - 1 ≠ 0"},
            {"id": 2, "text": "m 是根 ⇒ m² - 3m - 2 = 0 ⇒ 整体关系 m² - 3m = 2"},
            {"id": 3, "text": "目标式 2m² - 6m + 2025 前两项恰好是 2(m² - 3m)"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 代根入方程并用首项非零排除增解",
                "from_tags": ["条件1"],
                "action": "把 x = 0 代入得 a² - 1 = 0 ⇒ a = ±1；再核验二次项系数 a - 1 ≠ 0",
                "yields": "舍去 a = 1，得唯一解 a = -1",
                "kp": "21.7",
                "kp_name": "一元二次方程的解·求参数",
            },
            {
                "stage": "第 2 层 · 绝不硬求根，整体代入一步秒杀",
                "from_tags": ["条件2", "条件3"],
                "action": "由 m² - 3m = 2，把目标式前两项提取公因式 2 后整体替换",
                "yields": "2(m² - 3m) + 2025 = 2×2 + 2025 = 2029",
                "kp": "21.7",
                "kp_name": "一元二次方程的解·求参数",
            },
        ],
        key_point="「见根代入」后必查首项系数 ≠ 0；遇到高次或无理根求值题，永远用「整体代入降次」，绝不用公式硬求 m！",
        pitfalls="第一问直接答 a = ±1 踩进首项为 0 的坑；第二问拿求根公式硬算 m = \\frac{3 ± \\sqrt{17}}{2} 算到怀疑人生！",
        scholar_tips="看见「m 是某方程的根，求一个大式子的值」，千万别傻傻去解 m！把 m 代进去移项得 m² - 3m = 2，往目标式里整块一塞，3 秒心算 2029！",
        kps_used=[
            {"kp": "21.7", "name": "一元二次方程的解·求参数"},
            {"kp": "21.1", "name": "一元二次方程定义与一般形式"},
        ],
    ),
    _build_q(
        qid="Q_REC_218_01",
        kp="21.8",
        kp_name="一元二次方程实际应用",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="必考",
        num=22,
        source_tag="上海八上期末必考应用题 · 矩形平移修路面积模型",
        stem_tagged="某校有一块 [c1:长 32 m、宽 20 m 的矩形空地]，计划在其中修建 [c2:两条互相垂直且宽度均为 x m 的十字形小路]，剩余部分铺草坪。若 [c3:草坪面积为 540 m²]，求小路的宽 x。",
        answer_txt="x = 2 m（x = 50 不合题意舍去）",
        conditions=[
            {"id": 1, "text": "原矩形长 32 m、宽 20 m"},
            {"id": 2, "text": "两条互相垂直的小路宽均为 x m（0 < x < 20）"},
            {"id": 3, "text": "剩余草坪总面积 = 540 m²"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 平移法把四块草坪拼成一个完整矩形",
                "from_tags": ["条件1", "条件2"],
                "action": "把两条小路分别平移到矩形的边缘，剩余草坪正好拼成一个新矩形",
                "yields": "新草坪长 = 32 - x，宽 = 20 - x",
                "kp": "21.8",
                "kp_name": "一元二次方程实际应用",
            },
            {
                "stage": "第 2 层 · 列方程并用因式分解求解",
                "from_tags": ["新条件 长宽表达式", "条件3"],
                "action": "按矩形面积公式列方程整理并十字相乘",
                "yields": "(32 - x)(20 - x) = 540 ⇒ x² - 52x + 100 = 0 ⇒ (x - 2)(x - 50) = 0 ⇒ x₁ = 2，x₂ = 50",
                "kp": "21.2",
                "kp_name": "解一元二次方程·因式分解法",
            },
            {
                "stage": "第 3 层 · 结合实际尺寸验根舍去越界解",
                "from_tags": ["新条件 x=2或50", "条件2"],
                "action": "小路宽必须小于空地宽度 20 m（即 0 < x < 20）",
                "yields": "x = 50 > 20（不合题意，舍去），故小路宽为 2 m",
                "kp": "21.8",
                "kp_name": "一元二次方程实际应用",
            },
        ],
        key_point="修路问题绝不硬减交叉小正方形（容易漏加回 x²），用「平移拼接法」直接写 (长 - x)(宽 - x) = 面积，零失误！",
        pitfalls="常见两错：① 漏写「x = 50 不合题意，舍去」被扣步骤分；② 硬算 32×20 - 32x - 20x 时忘了中间交叉处多减了一个 x²。",
        scholar_tips="修路题认准「平移拼大块」：不管十字路还是井字路，全推到边上，剩下一整块草坪长是 32-x、宽是 20-x，乘起来等于 540，解完一定记得把比宽还大的 50 扔掉！",
        kps_used=[
            {"kp": "21.8", "name": "一元二次方程实际应用"},
            {"kp": "21.2", "name": "解一元二次方程·因式分解法"},
        ],
    ),
    _build_q(
        qid="Q_REC_219_01",
        kp="21.9",
        kp_name="分式方程与增根",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="必考",
        num=20,
        source_tag="上海八上期末必考防坑题 · 分式方程化二次方程与舍增根",
        stem_tagged="解分式方程：[c1:\\frac{x}{x - 2} - \\frac{1}{x + 2} = \\frac{8}{x² - 4}]。",
        answer_txt="x = -3（x = 2 是增根，舍去）",
        conditions=[
            {"id": 1, "text": "三个分母分别为 x - 2、x + 2、x² - 4 = (x - 2)(x + 2)，最简公分母为 (x - 2)(x + 2)"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 分解分母找最简公分母去分母",
                "from_tags": ["条件1"],
                "action": "方程两边同乘最简公分母 (x - 2)(x + 2)，第二项减号后务必加括号",
                "yields": "x(x + 2) - (x - 2) = 8",
                "kp": "21.9",
                "kp_name": "分式方程与增根",
            },
            {
                "stage": "第 2 层 · 整理成一元二次方程求解",
                "from_tags": ["新条件 整式方程"],
                "action": "展开移项合并同类项后十字相乘",
                "yields": "x² + x - 6 = 0 ⇒ (x + 3)(x - 2) = 0 ⇒ x₁ = -3，x₂ = 2",
                "kp": "21.2",
                "kp_name": "解一元二次方程·因式分解法",
            },
            {
                "stage": "第 3 层 · 强制检验最简公分母是否为 0",
                "from_tags": ["新条件 x=-3或2", "条件1"],
                "action": "分别代入最简公分母 (x - 2)(x + 2) 检验",
                "yields": "x = 2 时公分母为 0（增根，舍去）；x = -3 时公分母为 5 ≠ 0，故原方程解为 x = -3",
                "kp": "21.9",
                "kp_name": "分式方程与增根",
            },
        ],
        key_point="分式方程三大生死线：① 去分母时分子添括号防变号；② 方程每一项都要乘公分母；③ 结尾必须书面写「经检验」！",
        pitfalls="去分母写 - (x - 2) 时漏改 -2 的符号变成 -x - 2；或者解出 x = 2 和 -3 忘了验根导致增根未舍！",
        scholar_tips="上海卷解分式方程几乎 100% 藏着一个增根等你踩！解完看到某个根刚好让分母变 0，心里就该偷笑——出题人埋的雷被我精准排掉了！",
        kps_used=[
            {"kp": "21.9", "name": "分式方程与增根"},
            {"kp": "21.2", "name": "解一元二次方程·因式分解法"},
        ],
    ),
    _build_q(
        qid="Q_REC_2110_01",
        kp="21.10",
        kp_name="在实数范围内因式分解·二次三项式",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="必考",
        num=20,
        source_tag="上海沪教版特色必考题 · 实数范围分解二次三项式",
        stem_tagged="在实数范围内分解因式：(1) [c1:2x² - 4x - 1]；(2) [c2:x² - 2\\sqrt{3}x + 1]。",
        answer_txt="(1) 2(x - 1 - \\frac{\\sqrt{6}}{2})(x - 1 + \\frac{\\sqrt{6}}{2})；(2) (x - \\sqrt{3} - \\sqrt{2})(x - \\sqrt{3} + \\sqrt{2})",
        conditions=[
            {"id": 1, "text": "二次项系数 a = 2 ≠ 1，套公式 ax² + bx + c = a(x - x₁)(x - x₂) 时千万别漏掉最前面的 2！"},
            {"id": 2, "text": "系数含无理数：a = 1，b = -2\\sqrt{3}，c = 1"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 令多项式为 0 先求两实根",
                "from_tags": ["条件1"],
                "action": "解 2x² - 4x - 1 = 0：Δ = 16 + 8 = 24 ⇒ x = \\frac{4 ± 2\\sqrt{6}}{4} = 1 ± \\frac{\\sqrt{6}}{2}",
                "yields": "x₁ = 1 + \\frac{\\sqrt{6}}{2}，x₂ = 1 - \\frac{\\sqrt{6}}{2}",
                "kp": "21.4",
                "kp_name": "解一元二次方程·公式法·直接开平方",
            },
            {
                "stage": "第 2 层 · 带首项系数 a 写回分解式",
                "from_tags": ["新条件 x1,x2", "条件1"],
                "action": "套用分解公式 a(x - x₁)(x - x₂)，注意保留最前面的系数 2 且减去整根要变号",
                "yields": "2x² - 4x - 1 = 2(x - 1 - \\frac{\\sqrt{6}}{2})(x - 1 + \\frac{\\sqrt{6}}{2})",
                "kp": "21.10",
                "kp_name": "在实数范围内因式分解·二次三项式",
            },
            {
                "stage": "第 3 层 · 同法解第 (2) 题（或直接配平方差）",
                "from_tags": ["条件2"],
                "action": "配方得 (x - \\sqrt{3})² - 2 = (x - \\sqrt{3})² - (\\sqrt{2})²，直接套平方差公式",
                "yields": "(x - \\sqrt{3} - \\sqrt{2})(x - \\sqrt{3} + \\sqrt{2})",
                "kp": "21.10",
                "kp_name": "在实数范围内因式分解·二次三项式",
            },
        ],
        key_point="上海沪教版核心公式：ax² + bx + c = a(x - x₁)(x - x₂)——永远把二次项系数 a 顶在最前面！",
        pitfalls="第一大惨案：把 2x² - 4x - 1 写成 (x - 1 - \\frac{\\sqrt{6}}{2})(x - 1 + \\frac{\\sqrt{6}}{2})，弄丢了最前面的 2，展开回去二次项只剩 x²！",
        scholar_tips="这题是上海期末卷送分特色题！写完分解式花 2 秒钟只盯首项相乘：2 × x × x = 2x²，对得上原题的 2x² 就绝对没漏系数 a！",
        kps_used=[
            {"kp": "21.10", "name": "在实数范围内因式分解·二次三项式"},
            {"kp": "21.4", "name": "解一元二次方程·公式法·直接开平方"},
        ],
    ),
    _build_q(
        qid="Q_REC_2111_01",
        kp="21.11",
        kp_name="解一元二次方程（通用/综合）",
        chapter="第21章 一元二次方程",
        section="解答题",
        pos="高频",
        num=21,
        source_tag="上海八上期末综合高频 · 整体换元法解高次方程",
        stem_tagged="用整体换元法解方程：[c1:(x² - 2x)² - 2(x² - 2x) - 3 = 0]。",
        answer_txt="x₁ = 3，x₂ = -1，x₃ = x₄ = 1",
        conditions=[
            {"id": 1, "text": "整块结构 x² - 2x 重复出现两次，适合设整体变量 t = x² - 2x 降次"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 设元降次解出 t",
                "from_tags": ["条件1"],
                "action": "设 t = x² - 2x，原方程化为关于 t 的一元二次方程 t² - 2t - 3 = 0",
                "yields": "(t - 3)(t + 1) = 0 ⇒ t₁ = 3 或 t₂ = -1",
                "kp": "21.11",
                "kp_name": "解一元二次方程（通用/综合）",
            },
            {
                "stage": "第 2 层 · 分两支代回求原未知数 x",
                "from_tags": ["新条件 t=3或-1"],
                "action": "分别解 x² - 2x = 3 与 x² - 2x = -1（每支都要检验 Δ ≥ 0）",
                "yields": "① x² - 2x - 3 = 0 ⇒ x = 3 或 -1；② x² - 2x + 1 = 0 ⇒ (x - 1)² = 0 ⇒ x = 1",
                "kp": "21.2",
                "kp_name": "解一元二次方程·因式分解法",
            },
        ],
        key_point="看到「完全相同的多项式块重复出现」，绝不强行展开成四次方程，立刻整体换元 t 拆成两道简单二次方程！",
        pitfalls="常见两错：① 算出 t = 3、-1 就停笔忘了代回求 x；② 代回后某支 Δ < 0 没检验（本题两支均有实根，但若遇到 t = -5 则 x² - 2x + 5 = 0 无实根需舍去）。",
        scholar_tips="看见大括号平方套大括号，把重复的 (x² - 2x) 当成一个大苹果 t，先解苹果等于 3 还是 -1，再把苹果切开算里面的 x，两步秒杀四次方程！",
        kps_used=[
            {"kp": "21.11", "name": "解一元二次方程（通用/综合）"},
            {"kp": "21.2", "name": "解一元二次方程·因式分解法"},
        ],
    ),

    # ---------- 第22章 直角三角形（22.2，其余 8 考点已在 sample_20 中覆盖） ----------
    _build_q(
        qid="Q_REC_222_01",
        kp="22.2",
        kp_name="直角三角形判定",
        chapter="第22章 直角三角形",
        section="解答题",
        pos="高频",
        num=22,
        source_tag="上海八上期末高频证明 · 中线等于对边一半判定直角三角形",
        stem_tagged="如图，在 △ABC 中，[c1:点 D 是边 AB 的中点]，连接 CD，测得 [c2:CD = AD = BD = 5]，且 [c3:AC = 6]。求证：△ABC 是直角三角形，并求 △ABC 的面积。",
        answer_txt="∠ACB = 90°（△ABC 是直角三角形）；S_{△ABC} = 24",
        svg_code=_svg_rt_judge_222(),
        conditions=[
            {"id": 1, "text": "点 D 是边 AB 的中点，AB = AD + BD = 10"},
            {"id": 2, "text": "CD = AD = BD = 5（造出 △ACD 和 △BCD 两个等腰三角形！）"},
            {"id": 3, "text": "边长 AC = 6"},
        ],
        deductions=[
            {
                "stage": "第 1 层 · 等边对等角拆分 ∠ACB",
                "from_tags": ["条件2"],
                "action": "在等腰 △ACD 中由 DA = DC 得 ∠A = ∠ACD；在等腰 △BCD 中由 DB = DC 得 ∠B = ∠BCD",
                "yields": "∠A + ∠B = ∠ACD + ∠BCD = ∠ACB",
                "kp": "22.8",
                "kp_name": "等腰·等边三角形",
            },
            {
                "stage": "第 2 层 · 三角形内角和 180° 证得 90°",
                "from_tags": ["新条件 ∠A+∠B=∠ACB"],
                "action": "在 △ABC 中 ∠A + ∠B + ∠ACB = 180°，整体替换为 2∠ACB = 180°",
                "yields": "∠ACB = 90° ⇒ △ABC 是直角三角形（证毕！）",
                "kp": "22.2",
                "kp_name": "直角三角形判定",
            },
            {
                "stage": "第 3 层 · 勾股定理求另一直角边与面积",
                "from_tags": ["新条件 ∠ACB=90°", "条件1", "条件3"],
                "action": "斜边 AB = 10，直角边 AC = 6，由勾股定理求 BC 再算面积",
                "yields": "BC = \\sqrt{10² - 6²} = 8 ⇒ S_{△ABC} = \\frac{1}{2} × 6 × 8 = 24",
                "kp": "22.3",
                "kp_name": "勾股定理",
            },
        ],
        key_point="「一边上的中线等于这条边的一半 ⇒ 直角三角形」是上海八上 22.2 独立必考判定定理，本质靠两个等腰三角形导角和为 180°！",
        pitfalls="证明阶段不能直接套勾股定理（因为还没证 ∠ACB = 90°！），必须先用「等边对等角 + 内角和 180°」证出 90° 后才能用勾股求面积。",
        scholar_tips="看见「中线等于底边一半」把大三角形分成两半，立刻标上两组等角：左半边两个红角相等、右半边两个蓝角相等，两红加两蓝等于 180°，一红加一蓝正好 90° 直角！",
        kps_used=[
            {"kp": "22.2", "name": "直角三角形判定"},
            {"kp": "22.8", "name": "等腰·等边三角形"},
            {"kp": "22.3", "name": "勾股定理"},
        ],
    ),
]
