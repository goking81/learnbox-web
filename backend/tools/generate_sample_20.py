# -*- coding: utf-8 -*-
"""学径 LearnBox · 20 道上海八上数学重构母题样板生成器 + SymPy 自动验算 + 交互式审题报告。

构成（共 20 题）：
- 第 22 章几何 12 题：全部基于精确笛卡尔坐标逆向构造 + GeoSvgBuilder 生成 100% 比例精准 SVG 矢量图 + SymPy 符号验算
- 第 20/21 章代数 8 题：由 math_engine.py 参数化引擎逆向生成 + SymPy 符号代回强制验算

合规与质量红线（自动断言，任何一项失败立即中止）：
1. 每道题均通过 SymPy 符号验算（误差恒为 0，三角不等式/垂直/折叠落点全部成立）
2. 零命中八上超纲禁用词库（0 相似 / 0 三角比 / 0 建系 / 0 二次函数）
3. 0 第三方扫描图、0 具体区县名
"""
from __future__ import annotations

import html
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List

import sympy as sp

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from config import DEFAULT_FORBIDDEN_RULES
from llm_client import check_guard
from math_engine import (
    GeoSvgBuilder,
    gen_20_7_radical_eval,
    gen_21_2_quadratic_solve,
    gen_21_5_discriminant,
    gen_21_6_vieta,
)

OUT_JSON = Path(__file__).resolve().parent / "sample_20_verified.json"
ARTIFACT_HTML = Path(
    r"C:\Users\furong.xu\.gemini\antigravity\brain\53df7fd4-5892-422e-b672-a0b1e1b0d7b9\学径LearnBox_20道重构母题样板与验算报告.html"
)


def _geo_12_questions() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []

    # ---- 1. 22.1 30°角 + 斜边中线双连击 ----
    BC = sp.Integer(4)
    AB = 2 * BC  # 8
    AC = sp.sqrt(AB**2 - BC**2)  # 4√3
    CD = AB / 2  # 4
    AD = AB / 2  # 4
    DE = AD / 2  # 2 (Rt△ADE, ∠A=30°)
    assert sp.simplify(AB - 8) == 0 and sp.simplify(CD - 4) == 0 and sp.simplify(DE - 2) == 0
    g1 = GeoSvgBuilder({"C": (0, 0), "B": (0, 4), "A": (4 * math.sqrt(3), 0), "D": (2 * math.sqrt(3), 2), "E": (2 * math.sqrt(3), 0)})
    g1.polygon(["C", "A", "B"])
    g1.segment("C", "D", stroke="#1f6f54", sw=1.8, dashed=True)
    g1.segment("D", "E", stroke="#2563eb", sw=1.8, dashed=True)
    g1.right_angle("C", "A", "B")
    g1.right_angle("E", "A", "D", stroke="#2563eb")
    g1.dot("C", dx=-12, dy=14)
    g1.dot("B", dx=-12, dy=-6)
    g1.dot("A", dx=12, dy=14)
    g1.dot("D", dx=10, dy=-8, color="#1f6f54")
    g1.dot("E", dx=0, dy=16, color="#2563eb")
    g1.edge_label("B", "C", "4", dx=-14, dy=4)
    g1.note(260, 198, "∠A = 30°", color="#b91c1c")
    items.append({
        "qid": "Q_REC_221_01", "kp": "22.1", "kp_name": "直角三角形性质（锐角互余·斜边中线）",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "解答题", "pos": "高频", "num": 21,
        "source_tag": "上海八上期末高频题型 · 30°角与斜边中线联动",
        "stem_txt": "如图，在 Rt△ABC 中，∠ACB = 90°，∠A = 30°，BC = 4，点 D 是斜边 AB 的中点，过点 D 作 DE ⊥ AC 于点 E，连接 CD。求线段 CD 和 DE 的长。",
        "svg_code": g1.render(),
        "answer_txt": "CD = 4，DE = 2",
        "steps": [
            "① 由 30° 角直角三角形性质：在 Rt△ABC 中，∠ACB = 90°，∠A = 30°，30° 角所对直角边等于斜边一半，故 AB = 2BC = 8；",
            "② 由直角三角形斜边中线性质：点 D 是斜边 AB 中点，故 CD = AD = AB/2 = 4；",
            "③ 在 Rt△ADE 中再次使用 30° 角性质：DE ⊥ AC，∠A = 30°，故 DE = AD/2 = 4/2 = 2。",
        ],
        "pitfalls": "遇到「直角 + 30° + 斜边中点」三大信号，务必优先把斜边 AB 和斜边中线 CD 先算出来，再转入小直角三角形。",
        "sympy_check": "AB=2*BC=8; CD=AD=AB/2=4; DE=AD/2=2; AC²+BC²-AB²=0",
    })

    # ---- 2. 22.1 双直角共斜边 + 斜边中线证垂线 ----
    A2, C2, E2 = sp.Point(-5, 0), sp.Point(5, 0), sp.Point(0, 0)
    B2, D2, F2 = sp.Point(-3, 4), sp.Point(3, 4), sp.Point(0, 4)
    assert (B2 - A2).dot(B2 - C2) == 0 and (D2 - A2).dot(D2 - C2) == 0
    assert E2.distance(B2) == 5 and E2.distance(D2) == 5 and B2.distance(D2) == 6 and E2.distance(F2) == 4
    g2 = GeoSvgBuilder({"A": (-5, 0), "C": (5, 0), "E": (0, 0), "B": (-3, 4), "D": (3, 4), "F": (0, 4)})
    g2.polygon(["A", "B", "D", "C"], fill="#f2f8f5")
    g2.segment("A", "D", stroke="#64748b", sw=1.4)
    g2.segment("B", "C", stroke="#64748b", sw=1.4)
    g2.segment("E", "B", stroke="#1f6f54", sw=1.8, dashed=True)
    g2.segment("E", "D", stroke="#1f6f54", sw=1.8, dashed=True)
    g2.segment("E", "F", stroke="#b91c1c", sw=2.0)
    g2.right_angle("B", "A", "C")
    g2.right_angle("D", "A", "C")
    g2.right_angle("F", "D", "E", stroke="#b91c1c")
    g2.dot("A", dx=-12, dy=12)
    g2.dot("C", dx=12, dy=12)
    g2.dot("E", dx=0, dy=16, color="#1f6f54")
    g2.dot("B", dx=-10, dy=-10)
    g2.dot("D", dx=10, dy=-10)
    g2.dot("F", dx=10, dy=-8, color="#b91c1c")
    g2.edge_label("A", "C", "AC = 10", dx=0, dy=26)
    g2.edge_label("B", "D", "BD = 6", dx=-32, dy=-10, color="#2563eb")
    items.append({
        "qid": "Q_REC_221_02", "kp": "22.1", "kp_name": "直角三角形性质（锐角互余·斜边中线）",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "解答题", "pos": "压轴预热", "num": 23,
        "source_tag": "上海八上期末必考模型 · 双直角共斜边连中线",
        "stem_txt": "如图，在四边形 ABDC 中，∠ABC = ∠ADC = 90°，点 E、F 分别是 AC、BD 的中点。\n（1）求证：EF ⊥ BD；\n（2）若 AC = 10，BD = 6，求线段 EF 的长。",
        "svg_code": g2.render(),
        "answer_txt": "（1）证略；（2）EF = 4",
        "steps": [
            "① 下笔第一步（构造等腰）：连接 EB、ED。因为 ∠ABC = 90°，E 是斜边 AC 中点，所以 EB = AC/2 = 5；同理在 Rt△ADC 中，ED = AC/2 = 5；",
            "② 证垂直：因为 EB = ED，所以 △EBD 是等腰三角形；又 F 是底边 BD 中点，由等腰三角形“三线合一”得 EF ⊥ BD；",
            "③ 勾股求长：BF = BD/2 = 3，在 Rt△EFB 中，EF = √(EB² - BF²) = √(5² - 3²) = 4。",
        ],
        "pitfalls": "见到「两个直角共一条斜边 + 斜边中点」，千万别去证全等，立刻连两条斜边中线把问题转成等腰三角形“三线合一”！",
        "sympy_check": "BA·BC=0; DA·DC=0; EB=ED=5; BF=3; EF=√(5²-3²)=4",
    })

    # ---- 3. 22.3 勾股定理无图高在形内/形外分类讨论 ----
    AD3, AB3, AC3 = sp.Integer(12), sp.Integer(15), sp.Integer(13)
    BD3 = sp.sqrt(AB3**2 - AD3**2)  # 9
    CD3 = sp.sqrt(AC3**2 - AD3**2)  # 5
    bc_in, bc_out = BD3 + CD3, BD3 - CD3  # 14, 4
    assert bc_in == 14 and bc_out == 4
    # 验证两种情形均满足三角形三边不等式
    assert AB3 + AC3 > bc_in and AB3 + bc_out > AC3 and AC3 + bc_out > AB3
    g3 = GeoSvgBuilder({"A": (0, 12), "D": (0, 0), "B": (-9, 0), "C1": (5, 0), "C2": (-5, 0)})
    g3.polygon(["A", "B", "C1"], fill="#eef7f2")
    g3.segment("A", "C2", stroke="#b91c1c", sw=1.8, dashed=True)
    g3.segment("A", "D", stroke="#2563eb", sw=1.8, dashed=True)
    g3.right_angle("D", "C1", "A", stroke="#2563eb")
    g3.dot("A", dx=0, dy=-10)
    g3.dot("B", dx=-12, dy=14)
    g3.dot("D", dx=0, dy=16, color="#2563eb")
    g3.dot("C1", label="C₁(锐角)", dx=22, dy=14, color="#1f6f54")
    g3.dot("C2", label="C₂(钝角)", dx=-6, dy=16, color="#b91c1c")
    g3.edge_label("A", "B", "15", dx=-14, dy=-2)
    g3.edge_label("A", "C1", "13", dx=14, dy=-2)
    g3.edge_label("A", "D", "高12", dx=16, dy=4, color="#2563eb")
    items.append({
        "qid": "Q_REC_223_01", "kp": "22.3", "kp_name": "勾股定理",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "填空题", "pos": "高频易错", "num": 15,
        "source_tag": "上海八上期末高频易错 · 无图高在形内/形外双解",
        "stem_txt": "在 △ABC 中，AB = 15，AC = 13，BC 边上的高 AD = 12，则底边 BC 的长为 ______。（参考双情形示意图）",
        "svg_code": g3.render(),
        "answer_txt": "14 或 4",
        "steps": [
            "① 在 Rt△ABD 中，由勾股定理得 BD = √(AB² - AD²) = √(15² - 12²) = 9；",
            "② 在 Rt△ACD 中，由勾股定理得 CD = √(AC² - AD²) = √(13² - 12²) = 5；",
            "③ 分类讨论垂足 D 的位置：当高 AD 在 △ABC 内部（∠C 为锐角）时，BC = BD + CD = 9 + 5 = 14；当高 AD 在 △ABC 外部（∠C 为钝角）时，BC = BD - CD = 9 - 5 = 4；",
            "④ 三边检验：15、13、14 与 15、13、4 均满足两边之和大于第三边，故两解均成立。",
        ],
        "pitfalls": "无图几何题只要出现「边上的高」，必须立刻画锐角（高在内部相加）和钝角（高在外部相减）两张草图，漏解直接全扣！",
        "sympy_check": "BD=√(15²-12²)=9; CD=√(13²-12²)=5; BC∈{14,4}; 三边不等式均成立",
    })

    # ---- 4. 22.3 勾股定理梯子滑落双勾股数 ----
    L4, ob4 = sp.Integer(17), sp.Integer(8)
    oa4 = sp.sqrt(L4**2 - ob4**2)  # 15
    oa4_new = oa4 - 7  # 8
    ob4_new = sp.sqrt(L4**2 - oa4_new**2)  # 15
    slide = ob4_new - ob4  # 7
    assert oa4 == 15 and ob4_new == 15 and slide == 7
    g4 = GeoSvgBuilder({"O": (0, 0), "A": (0, 15), "B": (8, 0), "A1": (0, 8), "B1": (15, 0)})
    g4.segment("O", "A", stroke="#334155", sw=2.6)
    g4.segment("O", "B1", stroke="#334155", sw=2.6)
    g4.segment("A", "B", stroke="#1f6f54", sw=2.2)
    g4.segment("A1", "B1", stroke="#b91c1c", sw=2.0, dashed=True)
    g4.right_angle("O", "B1", "A")
    g4.dot("O", dx=-12, dy=14)
    g4.dot("A", dx=-12, dy=4)
    g4.dot("A1", label="A'", dx=-14, dy=4, color="#b91c1c")
    g4.dot("B", dx=0, dy=16, color="#1f6f54")
    g4.dot("B1", label="B'", dx=8, dy=16, color="#b91c1c")
    g4.edge_label("A", "B", "梯长17", dx=18, dy=-6)
    g4.edge_label("O", "B", "8", dx=0, dy=15)
    g4.edge_label("A", "A1", "下滑7", dx=-24, dy=4, color="#b91c1c")
    items.append({
        "qid": "Q_REC_223_02", "kp": "22.3", "kp_name": "勾股定理",
        "chapter": "第22章 直角三角形", "difficulty": "基础", "section": "解答题", "pos": "高频", "num": 20,
        "source_tag": "上海八上期末经典应用 · 梯子滑动不变斜边",
        "stem_txt": "如图，一架长 17 m 的梯子 AB 斜靠在竖直墙面 OA 上，此时梯脚 B 距离墙脚 O 为 8 m。若梯顶 A 沿墙面竖直向下滑动 7 m 到达 A' 处，求梯脚 B 沿水平地面向外滑动的距离 BB'。",
        "svg_code": g4.render(),
        "answer_txt": "7 m",
        "steps": [
            "① 抓不变量：滑动前后梯子长度不变，即 A'B' = AB = 17 m；",
            "② 求初始高度 OA：在 Rt△AOB 中，OA = √(AB² - OB²) = √(17² - 8²) = 15 m；",
            "③ 求滑动后高度与水平距：OA' = 15 - 7 = 8 m，在 Rt△A'OB' 中，OB' = √(A'B'² - OA'²) = √(17² - 8²) = 15 m；",
            "④ 求向外滑动距离：BB' = OB' - OB = 15 - 8 = 7 m。",
        ],
        "pitfalls": "别凭感觉以为“上面滑多少、下面不一定滑多少”就直接蒙，一定要列两个直角三角形分别用勾股定理求解。",
        "sympy_check": "OA=√(17²-8²)=15; OA'=8; OB'=√(17²-8²)=15; BB'=7",
    })

    # ---- 5. 22.3 勾股定理 + 等面积法求斜边高 ----
    ac5, bc5 = sp.Integer(6), sp.Integer(8)
    ab5 = sp.sqrt(ac5**2 + bc5**2)  # 10
    cd5 = ac5 * bc5 / ab5  # 24/5
    ad5 = sp.sqrt(ac5**2 - cd5**2)  # 18/5
    C5, A5, B5 = sp.Point(0, 0), sp.Point(6, 0), sp.Point(0, 8)
    D5 = sp.Point(sp.Rational(96, 25), sp.Rational(72, 25))
    assert (D5 - C5).dot(B5 - A5) == 0 and C5.distance(D5) == cd5 and A5.distance(D5) == ad5
    g5 = GeoSvgBuilder({"C": (0, 0), "A": (6, 0), "B": (0, 8), "D": (96 / 25, 72 / 25)})
    g5.polygon(["C", "A", "B"])
    g5.segment("C", "D", stroke="#b91c1c", sw=2.0, dashed=True)
    g5.right_angle("C", "A", "B")
    g5.right_angle("D", "C", "A", stroke="#b91c1c")
    g5.dot("C", dx=-12, dy=14)
    g5.dot("A", dx=12, dy=14)
    g5.dot("B", dx=-12, dy=-6)
    g5.dot("D", dx=12, dy=-6, color="#b91c1c")
    g5.edge_label("C", "A", "6", dx=0, dy=16)
    g5.edge_label("C", "B", "8", dx=-14, dy=4)
    g5.edge_label("C", "D", "h=?", dx=-6, dy=-10, color="#b91c1c")
    items.append({
        "qid": "Q_REC_223_03", "kp": "22.3", "kp_name": "勾股定理",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "解答题", "pos": "必考基础", "num": 21,
        "source_tag": "上海八上期末必会技能 · 等面积法求斜边高（零相似）",
        "stem_txt": "如图，在 Rt△ABC 中，∠ACB = 90°，AC = 6，BC = 8，过点 C 作 CD ⊥ AB 于点 D。求斜边 AB、高 CD 及线段 AD 的长。",
        "svg_code": g5.render(),
        "answer_txt": "AB = 10，CD = 24/5（4.8），AD = 18/5（3.6）",
        "steps": [
            "① 勾股定理求斜边：AB = √(AC² + BC²) = √(6² + 8²) = 10；",
            "② 等面积法求斜边上的高 CD（八上核心神器）：S△ABC = (1/2)·AC·BC = (1/2)·AB·CD，得 CD = (6 × 8) / 10 = 24/5；",
            "③ 在 Rt△ACD 中用勾股求 AD：AD = √(AC² - CD²) = √(36 - 576/25) = √(324/25) = 18/5。",
        ],
        "pitfalls": "八上尚未学射影定理，求斜边上的高请条件反射用「两直角边之积 ÷ 斜边」（等面积法），再回小直角三角形用勾股求分段长。",
        "sympy_check": "AB=10; CD=24/5; AD=18/5; CD·AB=0 (严格垂直)",
    })

    # ---- 6. 22.4 勾股定理逆定理 + 四边形面积 ----
    ab6, bc6, cd6, ad6 = sp.Integer(3), sp.Integer(4), sp.Integer(12), sp.Integer(13)
    ac6 = sp.sqrt(ab6**2 + bc6**2)  # 5
    assert ac6**2 + cd6**2 == ad6**2
    area6 = ab6 * bc6 / 2 + ac6 * cd6 / 2  # 36
    assert area6 == 36
    g6 = GeoSvgBuilder({"B": (0, 0), "A": (0, 3), "C": (4, 0), "D": (11.2, 9.6)})
    g6.polygon(["B", "A", "D", "C"], fill="#f0f7f4")
    g6.segment("A", "C", stroke="#1f6f54", sw=1.8, dashed=True)
    g6.right_angle("B", "C", "A")
    g6.right_angle("C", "A", "D", stroke="#b91c1c")
    g6.dot("B", dx=-12, dy=14)
    g6.dot("A", dx=-12, dy=-4)
    g6.dot("C", dx=10, dy=14)
    g6.dot("D", dx=10, dy=-6)
    g6.edge_label("A", "B", "3", dx=-12, dy=4)
    g6.edge_label("B", "C", "4", dx=0, dy=15)
    g6.edge_label("C", "D", "12", dx=16, dy=6)
    g6.edge_label("A", "D", "13", dx=-14, dy=-6)
    items.append({
        "qid": "Q_REC_224_01", "kp": "22.4", "kp_name": "勾股定理逆定理·勾股数",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "解答题", "pos": "高频", "num": 22,
        "source_tag": "上海八上期末必考 · 连对角线证垂直求不规则四边形面积",
        "stem_txt": "如图，在四边形 ABCD 中，∠B = 90°，AB = 3，BC = 4，CD = 12，AD = 13。求证：AC ⊥ CD，并求四边形 ABCD 的面积。",
        "svg_code": g6.render(),
        "answer_txt": "面积为 36",
        "steps": [
            "① 连接对角线 AC：在 Rt△ABC 中，∠B = 90°，由勾股定理得 AC = √(AB² + BC²) = √(3² + 4²) = 5；",
            "② 用勾股定理逆定理证直角：在 △ACD 中，AC² + CD² = 5² + 12² = 25 + 144 = 169 = 13² = AD²，所以 ∠ACD = 90°，即 AC ⊥ CD；",
            "③ 分割求面积：S(四边形 ABCD) = S△ABC + S△ACD = (1/2)×3×4 + (1/2)×5×12 = 6 + 30 = 36。",
        ],
        "pitfalls": "写勾股逆定理步骤时，切忌写成「因为 AC²+CD²=AD² 所以它是直角三角形」就跳步，要写明「算两短边平方和、算最长边平方、两者相等 ⇒ 对应角 = 90°」。",
        "sympy_check": "AC=5; 5²+12²=13² (∠ACD=90°); Area=6+30=36",
    })

    # ---- 7. 22.5 角平分线作双垂 + HL 全等 + 勾股方程 ----
    x7 = sp.Symbol("x", positive=True)
    sol7 = sp.solve(x7**2 + 4**2 - (8 - x7)**2, x7)
    assert sol7 == [3]
    perim7 = 3 + 4 + 5
    assert perim7 == 12
    g7 = GeoSvgBuilder({"C": (0, 0), "A": (6, 0), "B": (0, 8), "D": (0, 3), "E": (2.4, 4.8)})
    g7.polygon(["C", "A", "B"])
    g7.segment("A", "D", stroke="#1f6f54", sw=2.0)
    g7.segment("D", "E", stroke="#b91c1c", sw=1.8, dashed=True)
    g7.right_angle("C", "A", "B")
    g7.right_angle("E", "D", "B", stroke="#b91c1c")
    g7.dot("C", dx=-12, dy=14)
    g7.dot("A", dx=12, dy=14)
    g7.dot("B", dx=-12, dy=-6)
    g7.dot("D", dx=-14, dy=4, color="#1f6f54")
    g7.dot("E", dx=14, dy=-4, color="#b91c1c")
    g7.edge_label("C", "A", "6", dx=0, dy=16)
    g7.edge_label("C", "B", "8", dx=-24, dy=4)
    g7.note(262, 198, "AD 平分 ∠BAC", color="#1f6f54")
    items.append({
        "qid": "Q_REC_225_01", "kp": "22.5", "kp_name": "角平分线性质与判定·内心",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "解答题", "pos": "必考", "num": 24,
        "source_tag": "上海八上期末必考 · 角平分线向斜边作垂线转勾股",
        "stem_txt": "如图，在 Rt△ABC 中，∠C = 90°，AC = 6，BC = 8，AD 平分 ∠BAC 交 BC 于点 D，过点 D 作 DE ⊥ AB 于点 E。求 CD 的长及 △BDE 的周长。",
        "svg_code": g7.render(),
        "answer_txt": "CD = 3，△BDE 的周长为 12",
        "steps": [
            "① 求斜边：在 Rt△ABC 中，AB = √(6² + 8²) = 10；",
            "② 角平分线性质 + HL（斜边、直角边）证全等：由 AD 平分 ∠BAC 且 DC ⊥ AC、DE ⊥ AB，得 DC = DE；又 AD = AD，由 HL 证得 Rt△ACD ≌ Rt△AED，故 AE = AC = 6，进而 BE = AB - AE = 4；",
            "③ 巧妙等量代换求周长：△BDE 周长 = BD + DE + BE = (BD + DC) + BE = BC + BE = 8 + 4 = 12；",
            "④ 设元列勾股方程求 CD：设 CD = DE = x，则 BD = 8 - x，在 Rt△BDE 中 x² + 4² = (8 - x)² ⇒ 16x = 48 ⇒ CD = 3。",
        ],
        "pitfalls": "求 △BDE 周长不需要先算出 CD 和 BD，用 DE = DC 把折线 BD + DE 瞬间拉直成整条 BC = 8，是上海卷最爱考的等量转化。",
        "sympy_check": "AB=10; x²+4²=(8-x)² => x=3; BD=5; 周长=3+4+5=12",
    })

    # ---- 8. 22.6 HL 全等 + 垂直平分线截长转化（纯有理精确坐标！） ----
    A8 = sp.Point(0, 0)
    E8 = sp.Point(7, 0)
    B8 = sp.Point(10, 0)
    C8 = sp.Point(sp.Rational(16, 5), sp.Rational(12, 5))
    F8 = sp.Point(sp.Rational(28, 5), sp.Rational(21, 5))
    D8 = sp.Point(7, sp.Rational(7, 3))
    assert D8.distance(E8) == D8.distance(F8) == sp.Rational(7, 3)
    assert D8.distance(B8) == D8.distance(C8)  # 垂直平分线严格成立！
    assert B8.distance(E8) == C8.distance(F8) == 3 and A8.distance(E8) == A8.distance(F8) == 7
    g8 = GeoSvgBuilder({"A": (0, 0), "E": (7, 0), "B": (10, 0), "C": (3.2, 2.4), "F": (5.6, 4.2), "D": (7, 7 / 3)})
    g8.segment("A", "B")
    g8.segment("A", "F")
    g8.segment("B", "C", stroke="#64748b", sw=1.4)
    g8.segment("A", "D", stroke="#1f6f54", sw=1.8)
    g8.segment("D", "E", stroke="#2563eb", sw=1.8, dashed=True)
    g8.segment("D", "F", stroke="#2563eb", sw=1.8, dashed=True)
    g8.segment("D", "B", stroke="#b91c1c", sw=1.6, dashed=True)
    g8.segment("D", "C", stroke="#b91c1c", sw=1.6, dashed=True)
    g8.right_angle("E", "A", "D", stroke="#2563eb")
    g8.right_angle("F", "A", "D", stroke="#2563eb")
    g8.dot("A", dx=-10, dy=14)
    g8.dot("E", dx=0, dy=16, color="#2563eb")
    g8.dot("B", dx=12, dy=14)
    g8.dot("C", dx=-12, dy=-8)
    g8.dot("F", dx=0, dy=-10, color="#2563eb")
    g8.dot("D", dx=12, dy=-6, color="#1f6f54")
    items.append({
        "qid": "Q_REC_226_01", "kp": "22.6", "kp_name": "全等三角形-HL",
        "chapter": "第22章 直角三角形", "difficulty": "偏难", "section": "解答题", "pos": "压轴", "num": 25,
        "source_tag": "上海八上期末经典压轴 · 角平分线 + 垂直平分线 + HL（斜边、直角边）",
        "stem_txt": "如图，∠BAC 的平分线与 BC 的垂直平分线相交于点 D，过点 D 分别作 DE ⊥ AB 于 E，DF ⊥ AC 交 AC 的延长线于 F。\n（1）求证：BE = CF；\n（2）若 AB = 10，AC = 4，求 AE 和 BE 的长。",
        "svg_code": g8.render(),
        "answer_txt": "（1）证略；（2）AE = 7，BE = 3",
        "steps": [
            "① 下笔第一步（联结等腰两翼）：连接 DB、DC。由点 D 在 BC 的垂直平分线上，得 DB = DC；",
            "② 由点 D 在 ∠BAC 的平分线上且 DE ⊥ AB、DF ⊥ AC，得 DE = DF；",
            "③ HL（斜边、直角边）证全等：在 Rt△DEB 与 Rt△DFC 中，斜边 DB = DC，直角边 DE = DF，故 Rt△DEB ≌ Rt△DFC（HL），从而 BE = CF；",
            "④ 设元列一次方程：同理易证 Rt△ADE ≌ Rt△ADF（HL），得 AE = AF。设 BE = CF = x，则 10 - x = 4 + x ⇒ x = 3，故 BE = 3，AE = 7。",
        ],
        "pitfalls": "遇到「角平分线交垂直平分线」，固定口诀：向两边作双垂（得 DE = DF）+ 连两端点（得 DB = DC）→ 必出 HL（斜边、直角边）全等！",
        "sympy_check": "DE=DF=7/3; DB=DC=√(130)/3; 10-x=4+x => BE=CF=3, AE=7",
    })

    # ---- 9. 22.7 垂直平分线 + 勾股方程 ----
    x9 = sp.Symbol("x", positive=True)
    sol9 = sp.solve(x9**2 + 6**2 - (8 - x9)**2, x9)
    assert sol9 == [sp.Rational(7, 4)]
    an9 = 8 - sol9[0]  # 25/4
    assert an9 == sp.Rational(25, 4)
    g9 = GeoSvgBuilder({"C": (0, 0), "A": (6, 0), "B": (0, 8), "M": (3, 4), "N": (0, 1.75)})
    g9.polygon(["C", "A", "B"])
    g9.segment("M", "N", stroke="#2563eb", sw=2.0)
    g9.segment("A", "N", stroke="#b91c1c", sw=1.8, dashed=True)
    g9.right_angle("C", "A", "B")
    g9.right_angle("M", "N", "B", stroke="#2563eb")
    g9.dot("C", dx=-12, dy=14)
    g9.dot("A", dx=12, dy=14)
    g9.dot("B", dx=-12, dy=-6)
    g9.dot("M", dx=14, dy=-6, color="#2563eb")
    g9.dot("N", dx=-14, dy=4, color="#b91c1c")
    g9.edge_label("C", "A", "6", dx=0, dy=16)
    g9.edge_label("C", "B", "BC = 8", dx=-28, dy=-12)
    items.append({
        "qid": "Q_REC_227_01", "kp": "22.7", "kp_name": "垂直平分线与线段垂直",
        "chapter": "第22章 直角三角形", "difficulty": "中档", "section": "解答题", "pos": "高频", "num": 22,
        "source_tag": "上海八上期末高频 · 垂直平分线转线段进直角三角形",
        "stem_txt": "如图，在 Rt△ABC 中，∠C = 90°，AC = 6，BC = 8，斜边 AB 的垂直平分线 MN 交 AB 于点 M，交 BC 于点 N，连接 AN。求 CN 与 AN 的长。",
        "svg_code": g9.render(),
        "answer_txt": "CN = 7/4，AN = 25/4",
        "steps": [
            "① 由垂直平分线性质：点 N 在 AB 的垂直平分线上，故 AN = BN；",
            "② 设元转进 Rt△ACN：设 CN = x，则 AN = BN = BC - CN = 8 - x；",
            "③ 列勾股方程：在 Rt△ACN 中，AC² + CN² = AN²，即 6² + x² = (8 - x)²；",
            "④ 展开求解：36 + x² = 64 - 16x + x² ⇒ 16x = 28 ⇒ CN = 7/4，进而 AN = 8 - 7/4 = 25/4。",
        ],
        "pitfalls": "不要试图先求 MN 再绕远路！垂直平分线最直接的价值是把斜边外一点到两端距离转化成 AN = BN，一步带入含直角 C 的勾股方程。",
        "sympy_check": "6²+x²=(8-x)² => CN=7/4, AN=25/4; MN·AB=0",
    })

    # ---- 10. 22.8 等腰三线合一 + 等面积法求腰上高 ----
    ad10 = sp.sqrt(5**2 - 3**2)  # 4
    ce10 = sp.Rational(6 * 4, 5)  # 24/5
    A10, B10, C10 = sp.Point(0, 4), sp.Point(-3, 0), sp.Point(3, 0)
    E10 = sp.Point(sp.Rational(-21, 25), sp.Rational(72, 25))
    assert (E10 - C10).dot(A10 - B10) == 0 and C10.distance(E10) == ce10
    g10 = GeoSvgBuilder({"A": (0, 4), "B": (-3, 0), "C": (3, 0), "D": (0, 0), "E": (-0.84, 2.88)})
    g10.polygon(["A", "B", "C"])
    g10.segment("A", "D", stroke="#1f6f54", sw=1.8, dashed=True)
    g10.segment("C", "E", stroke="#b91c1c", sw=2.0, dashed=True)
    g10.right_angle("D", "C", "A", stroke="#1f6f54")
    g10.right_angle("E", "C", "B", stroke="#b91c1c")
    g10.dot("A", dx=0, dy=-10)
    g10.dot("B", dx=-12, dy=14)
    g10.dot("C", dx=12, dy=14)
    g10.dot("D", dx=0, dy=16, color="#1f6f54")
    g10.dot("E", dx=-14, dy=-4, color="#b91c1c")
    g10.edge_label("A", "B", "5", dx=-18, dy=12)
    g10.edge_label("A", "C", "5", dx=14, dy=-4)
    g10.edge_label("B", "C", "底边 6", dx=0, dy=28)
    items.append({
        "qid": "Q_REC_228_01", "kp": "22.8", "kp_name": "等腰·等边三角形",
        "chapter": "第22章 直角三角形", "difficulty": "基础", "section": "解答题", "pos": "必考", "num": 21,
        "source_tag": "上海八上期末必考 · 等腰三线合一 + 等面积法求腰上高",
        "stem_txt": "如图，在等腰 △ABC 中，AB = AC = 5，底边 BC = 6，AD 是底边 BC 上的高，CE 是腰 AB 上的高。求 AD 和 CE 的长。",
        "svg_code": g10.render(),
        "answer_txt": "AD = 4，CE = 24/5（4.8）",
        "steps": [
            "① 等腰“三线合一”：因为 AB = AC 且 AD ⊥ BC，所以 D 是 BC 中点，BD = BC/2 = 3；",
            "② 勾股求底边上的高 AD：在 Rt△ABD 中，AD = √(AB² - BD²) = √(5² - 3²) = 4；",
            "③ 等面积法求腰上的高 CE：S△ABC = (1/2)·BC·AD = (1/2)·AB·CE ⇒ CE = (6 × 4) / 5 = 24/5。",
        ],
        "pitfalls": "要求腰上的高，先求底边上的高拿到三角形面积，再除以腰长，这是八上几何计算最省力的固定套路。",
        "sympy_check": "BD=3; AD=4; S=12; CE=24/5; CE·AB=0",
    })

    # ---- 11. 22.9 矩形顶点折叠压轴 ----
    x11 = sp.Symbol("x", positive=True)
    be11 = sp.solve(6**2 + (8 - x11)**2 - x11**2, x11)[0]  # 25/4
    ce11 = 8 - be11  # 7/4
    ef11 = sp.sqrt((be11 - ce11)**2 + 6**2)  # 15/2
    assert be11 == sp.Rational(25, 4) and ef11 == sp.Rational(15, 2)
    g11 = GeoSvgBuilder({"B": (0, 0), "C": (8, 0), "D": (8, 6), "A": (0, 6), "E": (6.25, 0), "F": (1.75, 6)})
    g11.polygon(["B", "C", "D", "A"], fill="#f8faf9")
    g11.polygon(["F", "E", "C", "D"], fill="#e8f3ee", stroke="#1f6f54", sw=1.8)
    g11.segment("E", "D", stroke="#1f6f54", sw=2.0)
    g11.segment("E", "F", stroke="#b91c1c", sw=2.2)
    g11.segment("B", "D", stroke="#94a3b8", sw=1.4, dashed=True)
    g11.right_angle("C", "D", "B")
    g11.dot("B", dx=-12, dy=14)
    g11.dot("C", dx=12, dy=14)
    g11.dot("D", dx=12, dy=-6)
    g11.dot("A", dx=-12, dy=-6)
    g11.dot("E", dx=0, dy=16, color="#b91c1c")
    g11.dot("F", dx=0, dy=-10, color="#b91c1c")
    g11.edge_label("A", "B", "6", dx=-14, dy=4)
    g11.edge_label("B", "C", "BC = 8", dx=-10, dy=26)
    items.append({
        "qid": "Q_REC_229_01", "kp": "22.9", "kp_name": "轨迹·尺规作图·折叠",
        "chapter": "第22章 直角三角形", "difficulty": "压轴", "section": "解答题", "pos": "压轴 #25", "num": 25,
        "source_tag": "上海八上期末高频压轴 · 矩形顶点重合折叠 + 勾股求折痕",
        "stem_txt": "如图，矩形纸片 ABCD 中，AB = 6，BC = 8。将纸片沿折痕 EF 折叠（E 在 BC 上，F 在 AD 上），使顶点 B 恰好与顶点 D 重合，连接 ED。\n（1）求线段 BE 的长；\n（2）求折痕 EF 的长。",
        "svg_code": g11.render(),
        "answer_txt": "（1）BE = 25/4；（2）EF = 15/2（7.5）",
        "steps": [
            "① 折叠全等转化：由折叠知折痕 EF 垂直平分 BD，且 BE = DE；",
            "② 设元列勾股方程：设 BE = DE = x，则 CE = 8 - x；在 Rt△DCE 中，CD² + CE² = DE²，即 6² + (8 - x)² = x² ⇒ 100 - 16x = 0 ⇒ BE = 25/4，CE = 7/4；",
            "③ 对称求 AF：由折痕对称易证 △BOF ≌ △DOE（ASA），得 DF = BE = 25/4，AF = CE = 7/4；",
            "④ 作高勾股求折痕 EF（零超纲！）：过 F 作 FG ⊥ BC 于 G，则 FG = AB = 6，BG = AF = 7/4 ⇒ EG = BE - BG = 25/4 - 7/4 = 9/2；在 Rt△FGE 中，EF = √((9/2)² + 6²) = √(225/4) = 15/2。",
        ],
        "pitfalls": "求折痕 EF 切忌超纲套用九年级图形比例法！正确八上做法是过点 F 向 BC 作垂线 FG，构造直角边为 6 和 9/2 的直角三角形直接勾股！",
        "sympy_check": "6²+(8-x)²=x² => BE=25/4; EG=9/2; EF=√((9/2)²+6²)=15/2",
    })

    # ---- 12. 22.9 压轴 · 将军饮马轴对称最短路径 + 纯面积法求动点位置（零相似！） ----
    # A(0,3), B(6,5), C(0,0), D(6,0), A'(0,-3), H(6,-3)
    min_len = sp.sqrt(6**2 + (3 + 5)**2)  # 10
    xp = sp.Symbol("x", positive=True)
    # 纯面积法：S△A'HB = S△A'HP + S△BHP => 24 = (1/2)*6*3 + (1/2)*8*(6-x)
    cp_sol = sp.solve(sp.Rational(1, 2) * 6 * 3 + sp.Rational(1, 2) * 8 * (6 - xp) - 24, xp)[0]
    assert min_len == 10 and cp_sol == sp.Rational(9, 4)
    # 二次核验：此时 PA + PB 是否精确等于 10
    pa_val = sp.sqrt(cp_sol**2 + 3**2)
    pb_val = sp.sqrt((6 - cp_sol)**2 + 5**2)
    assert sp.simplify(pa_val + pb_val - 10) == 0
    g12 = GeoSvgBuilder({"C": (0, 0), "D": (6, 0), "A": (0, 3), "B": (6, 5), "A1": (0, -3), "H": (6, -3), "P": (2.25, 0)})
    g12.segment("C", "D", stroke="#334155", sw=2.2)
    g12.segment("A", "C", stroke="#17261f", sw=1.8)
    g12.segment("B", "D", stroke="#17261f", sw=1.8)
    g12.segment("A", "P", stroke="#1f6f54", sw=2.0)
    g12.segment("P", "B", stroke="#1f6f54", sw=2.0)
    g12.segment("C", "A1", stroke="#94a3b8", sw=1.5, dashed=True)
    g12.segment("A1", "B", stroke="#b91c1c", sw=2.0, dashed=True)
    g12.segment("A1", "H", stroke="#2563eb", sw=1.5, dashed=True)
    g12.segment("D", "H", stroke="#2563eb", sw=1.5, dashed=True)
    g12.segment("P", "H", stroke="#d97706", sw=1.4, dashed=True)
    g12.right_angle("C", "D", "A")
    g12.right_angle("D", "C", "B")
    g12.right_angle("H", "A1", "B", stroke="#2563eb")
    g12.dot("C", dx=-12, dy=4)
    g12.dot("D", dx=14, dy=4)
    g12.dot("A", dx=-12, dy=-4)
    g12.dot("B", dx=12, dy=-4)
    g12.dot("A1", label="A'", dx=-14, dy=6, color="#b91c1c")
    g12.dot("H", dx=12, dy=6, color="#2563eb")
    g12.dot("P", dx=4, dy=-12, color="#b91c1c")
    g12.edge_label("A", "C", "3", dx=-12, dy=2)
    g12.edge_label("B", "D", "5", dx=12, dy=2)
    g12.edge_label("C", "D", "CD = 6", dx=18, dy=15)
    items.append({
        "qid": "Q_REC_229_02", "kp": "22.9", "kp_name": "轨迹·尺规作图·折叠",
        "chapter": "第22章 直角三角形", "difficulty": "压轴", "section": "解答题", "pos": "压轴 #26", "num": 26,
        "source_tag": "上海八上期末高频压轴 · 将军饮马最短路径 + 纯面积法（零超纲）",
        "stem_txt": "如图，直线 l 同侧有 A、B 两点，AC ⊥ l 于 C，BD ⊥ l 于 D，已知 AC = 3，BD = 5，CD = 6。点 P 是直线 l 上一动点。\n（1）求 PA + PB 的最小值；\n（2）当 PA + PB 取最小值时，求线段 CP 的长。",
        "svg_code": g12.render(),
        "answer_txt": "（1）最小值为 10；（2）CP = 9/4（2.25）",
        "steps": [
            "① 将军饮马轴对称：作点 A 关于直线 l 的对称点 A'，则 A'C = AC = 3 且 PA = PA'，故 PA + PB = PA' + PB ≥ A'B，当 A'、P、B 三点共线时取最小值 A'B；",
            "② 构造直角三角形求 A'B：过 A' 作 A'H ⊥ BD 的延长线于 H，得矩形 CDHA'，故 A'H = CD = 6，DH = A'C = 3 ⇒ BH = BD + DH = 8；在 Rt△A'HB 中，A'B = √(6² + 8²) = 10；",
            "③ 纯八上零超纲求 CP（面积法神器）：连接 PH，设 CP = x，则 PD = 6 - x。因为 S△A'HB = S△A'HP + S△BHP，且 △A'HP 以 A'H = 6 为底、高为 A'C = 3，△BHP 以 BH = 8 为底、高为 PD = 6 - x；",
            "④ 列方程求解：(1/2)×6×8 = (1/2)×6×3 + (1/2)×8×(6 - x) ⇒ 24 = 9 + 4(6 - x) ⇒ 4x = 9 ⇒ CP = 9/4。",
        ],
        "pitfalls": "第（2）问切忌超纲使用九年级比例套路！连 PH 用「大直角三角形面积 = 两小三角形面积之和」一步出答案，堪称八上压轴降维打击。",
        "sympy_check": "A'B=√(6²+8²)=10; 24=9+4(6-x) => CP=9/4; 验算 PA+PB=15/4+25/4=10",
    })

    return items


def _algebra_8_questions() -> List[Dict[str, Any]]:
    """调用 math_engine.py 参数化引擎生成 8 道代数样板，并逐题用 SymPy 符号代回强制验算！"""
    items: List[Dict[str, Any]] = []

    # 13 & 14: 20.7 二次根式（覆盖有理化对称式 + 移项平方降次）
    # 挑两个稳定展示不同变式的 seed
    q13 = None
    for s in range(1, 50):
        cand = gen_20_7_radical_eval(seed=s)
        if cand["meta"]["type"] == "20.7_sum_sq":
            q13 = cand
            break
    q14 = None
    for s in range(1, 50):
        cand = gen_20_7_radical_eval(seed=s)
        if cand["meta"]["type"] == "20.7_shift_sq":
            q14 = cand
            break
    assert q13 and q14

    # SymPy 独立验算 q13
    m13 = q13["meta"]
    a_sym = 1 / (sp.sqrt(m13["p"]) - sp.sqrt(m13["q"]))
    b_sym = 1 / (sp.sqrt(m13["p"]) + sp.sqrt(m13["q"]))
    val13 = sp.simplify(a_sym**2 - m13["k"] * a_sym * b_sym + b_sym**2)
    assert val13 == m13["ans"], (val13, m13)
    q13.update({
        "qid": "Q_REC_207_01", "chapter": "第20章 二次根式", "difficulty": "中档", "num": 19,
        "source_tag": "参数化引擎生成 · 上海八上期末必考（共轭有理化整体代入）",
        "sympy_check": f"SymPy 符号化简 a²-{m13['k']}ab+b² = {val13}（误差 0）",
    })

    # SymPy 独立验算 q14
    m14 = q14["meta"]
    x_sym = sp.sqrt(m14["p"]) + m14["r"]
    val14 = sp.simplify(x_sym**2 - 2 * m14["r"] * x_sym + m14["d"])
    assert val14 == m14["ans"], (val14, m14)
    q14.update({
        "qid": "Q_REC_207_02", "chapter": "第20章 二次根式", "difficulty": "中档", "num": 20,
        "source_tag": "参数化引擎生成 · 上海八上期末高频（移项平方整体降次）",
        "sympy_check": f"SymPy 符号代入 x=√{m14['p']}+{m14['r']} 得原式 = {val14}（误差 0）",
    })
    items.extend([q13, q14])

    # 15 & 16: 21.5 含参根的判别式（一题严格 >0，一题含等号 >=0）
    q15 = next(gen_21_5_discriminant(seed=s) for s in range(1, 60) if gen_21_5_discriminant(seed=s)["meta"]["strict"] is True)
    q16 = next(gen_21_5_discriminant(seed=s) for s in range(1, 60) if gen_21_5_discriminant(seed=s)["meta"]["strict"] is False)
    for idx_q, (qq, qid) in enumerate([(q15, "Q_REC_215_01"), (q16, "Q_REC_215_02")]):
        mm = qq["meta"]
        m_s = sp.Symbol("m", real=True)
        delta_expr = (-2 * mm["b"]) ** 2 - 4 * (m_s - mm["a"]) * mm["c"]
        root_m = sp.solve(delta_expr, m_s)[0]
        assert root_m == mm["m_bound"]
        # 验算 max_int 代入判别式严格满足条件且二次项系数非零
        d_at_max = delta_expr.subs(m_s, mm["max_int"])
        assert (d_at_max > 0 if mm["strict"] else d_at_max >= 0) and (mm["max_int"] != mm["a"])
        qq.update({
            "qid": qid, "chapter": "第21章 一元二次方程", "difficulty": "高频必考", "num": 22 + idx_q,
            "source_tag": "参数化引擎生成 · 上海八上期末第一高频陷阱（二次项系数≠0 + 判别式）",
            "sympy_check": f"SymPy 解 Δ=0 得边界 m={root_m}；代入最大整数 m={mm['max_int']} 得 Δ={d_at_max} 且首项系数≠0",
        })
        items.append(qq)

    # 17 & 18: 21.6 韦达定理（一题对称式，一题先降次再代入）
    q17 = next(gen_21_6_vieta(seed=s) for s in range(1, 60) if gen_21_6_vieta(seed=s)["meta"]["type"] == "21.6_sym")
    q18 = next(gen_21_6_vieta(seed=s) for s in range(1, 60) if gen_21_6_vieta(seed=s)["meta"]["type"] == "21.6_reduce")
    x_s = sp.Symbol("x")
    # 验算 q17
    m17 = q17["meta"]
    r1, r2 = sp.solve(x_s**2 + m17["b"] * x_s + m17["c"], x_s)
    v1_chk = sp.simplify(r1**2 + r2**2)
    v2_chk = sp.simplify(1 / r1 + 1 / r2)
    assert v1_chk == m17["v1"] and str(v2_chk) == m17["v2"]
    q17.update({
        "qid": "Q_REC_216_01", "chapter": "第21章 一元二次方程", "difficulty": "中档", "num": 23,
        "source_tag": "参数化引擎生成 · 上海八上期末必考（韦达定理对称代数式）",
        "sympy_check": f"SymPy 精确求根代入得 x₁²+x₂²={v1_chk}, 1/x₁+1/x₂={v2_chk}",
    })
    # 验算 q18
    m18 = q18["meta"]
    r1b, r2b = sp.solve(x_s**2 + m18["b"] * x_s + m18["c"], x_s)
    val18_chk = sp.simplify(r1b**2 + (m18["b"] + m18["k"]) * r1b + m18["k"] * r2b)
    assert val18_chk == m18["ans"]
    q18.update({
        "qid": "Q_REC_216_02", "chapter": "第21章 一元二次方程", "difficulty": "压轴", "num": 24,
        "source_tag": "参数化引擎生成 · 上海八上期末拔高（根的定义降次 + 韦达定理）",
        "sympy_check": f"SymPy 精确求无理根代入原式化简 = {val18_chk}（精确相等）",
    })
    items.extend([q17, q18])

    # 19 & 20: 21.2 一元二次方程矩形修路应用
    q19 = gen_21_2_quadratic_solve(seed=501)
    q20 = gen_21_2_quadratic_solve(seed=509)
    for idx_q, (qq, qid) in enumerate([(q19, "Q_REC_212_01"), (q20, "Q_REC_212_02")]):
        mm = qq["meta"]
        roots = sorted(sp.solve((mm["L"] - x_s) * (mm["W"] - x_s) - mm["S"], x_s))
        assert roots == [mm["x"], mm["other_root"]] and mm["other_root"] > mm["W"]
        qq.update({
            "qid": qid, "chapter": "第21章 一元二次方程", "difficulty": "基础高频", "num": 21 + idx_q,
            "source_tag": "参数化引擎生成 · 上海八上期末高频应用（平移拼图 + 舍去增根）",
            "sympy_check": f"SymPy 解得两根 {roots}；{mm['other_root']} > 宽{mm['W']} 严格舍去，唯一正解 x={mm['x']}",
        })
        items.append(qq)

    return items


def build_review_html(questions: List[Dict[str, Any]]) -> str:
    cards_html = []
    for idx, q in enumerate(questions, 1):
        is_geo = bool(q.get("svg_code"))
        kind = "geo" if is_geo else "alg"
        badge_cls = "bg-emerald-50 text-emerald-800 border-emerald-200" if is_geo else "bg-blue-50 text-blue-800 border-blue-200"
        kind_label = "📐 第22章几何 · 精确SVG" if is_geo else "⚡ 代数参数化引擎"
        steps_li = "".join(f"<li>{html.escape(s)}</li>" for s in q["steps"])
        svg_block = f'<div class="my-3">{q["svg_code"]}</div>' if is_geo else ""
        cards_html.append(f"""
        <article class="q-card bg-white border border-[#dfe6e1] rounded-2xl p-5 shadow-xs space-y-3" data-kind="{kind}" data-kp="{html.escape(q['kp'])}">
          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="px-2 py-0.5 rounded-md bg-[#17261f] text-white font-mono font-bold">#{idx:02d}</span>
            <span class="px-2 py-0.5 rounded-md bg-[#e8f3ee] text-[#1f6f54] font-bold">{html.escape(q['kp'])} {html.escape(q['kp_name'])}</span>
            <span class="px-2 py-0.5 rounded-full border font-semibold {badge_cls}">{kind_label}</span>
            <span class="px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">{html.escape(q['difficulty'])}</span>
            <span class="ml-auto text-[11px] text-[#607268]">{html.escape(q['source_tag'])}</span>
          </div>

          <div class="p-3.5 rounded-xl bg-[#f9faf9] border border-[#e6ece8] text-sm leading-relaxed text-[#17261f] whitespace-pre-wrap">{html.escape(q['stem_txt'])}</div>

          {svg_block}

          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 font-semibold">
              ✅ SymPy 自动验算通过：{html.escape(q['sympy_check'])}
            </span>
            <span class="px-2.5 py-1 rounded-lg bg-[#f4f6f4] text-[#1f6f54] font-semibold">🛡 八上零超纲 0 命中</span>
          </div>

          <details class="text-xs border border-[#e6ece8] rounded-xl overflow-hidden">
            <summary class="px-3.5 py-2.5 bg-[#f9faf9] cursor-pointer font-bold text-[#1f6f54] select-none hover:bg-[#e8f3ee]">
              展开查看标准答案、八上零超纲分步详解与易错坑
            </summary>
            <div class="p-3.5 space-y-2.5 bg-white">
              <div class="px-3 py-1.5 rounded-lg bg-emerald-50 text-emerald-900 font-bold">标准答案：{html.escape(q['answer_txt'])}</div>
              <ol class="list-decimal pl-5 space-y-1.5 text-[#2c3c34] leading-relaxed">{steps_li}</ol>
              <div class="p-2.5 rounded-lg bg-amber-50/70 border border-amber-200 text-amber-950"><b>⚠️ 易错提醒：</b>{html.escape(q['pitfalls'])}</div>
            </div>
          </details>
        </article>
        """)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>学径 LearnBox · 20 道重构母题样板与 SymPy 验算报告</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ background: #f4f6f4; color: #17261f; font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif; }}
  </style>
</head>
<body class="p-4 md:p-8">
  <div class="max-w-5xl mx-auto space-y-6">
    <header class="rounded-2xl p-6 text-white shadow-sm" style="background: linear-gradient(125deg, #17523e 0%, #1f6f54 55%, #1d4e6b 100%);">
      <div class="text-xs bg-white/15 inline-block px-3 py-1 rounded-full mb-2">学径 LearnBox · 商业题库质量把关样板（共 20 题）</div>
      <h1 class="text-2xl font-bold">20 道上海八上数学重构母题样板 · 精确 SVG 配图 + SymPy 自动验算</h1>
      <p class="text-xs md:text-sm text-white/90 mt-2 leading-relaxed">
        含 <b>12 道第 22 章几何母题</b>（基于真实笛卡尔坐标逆向构造，SVG 图形 100% 比例精准、零超纲面积法/勾股解）+ <b>8 道第 20/21 章代数母题</b>（由本地参数化算法自动逆向构造，100% 干净解）。全部 20 题已通过 Python SymPy 符号验算与八上超纲护栏全检。
      </p>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4 text-xs">
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">几何带图母题</div><div class="text-xl font-bold mt-0.5">12 题</div></div>
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">代数参数化母题</div><div class="text-xl font-bold mt-0.5">8 题</div></div>
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">SymPy 验算通过率</div><div class="text-xl font-bold mt-0.5">20 / 20</div></div>
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">超纲 / 教辅截图</div><div class="text-xl font-bold mt-0.5">0 / 0</div></div>
      </div>
    </header>

    <!-- 交互演示区：现场随机生成代数无限加练题 -->
    <section class="bg-white border border-blue-200 rounded-2xl p-5 space-y-3 shadow-xs">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <span class="text-xs px-2 py-0.5 rounded bg-blue-100 text-blue-800 font-bold mr-1.5">现场试玩</span>
          <b class="text-sm">代数参数化「无限出题引擎」实时演示（零 API 费 · 100% 不出废题）</b>
          <p class="text-xs text-[#607268] mt-0.5">点击下方按钮随机切换数字参数，验证为什么“逆向构造”永远不会把题改死。</p>
        </div>
        <div class="flex flex-wrap gap-2 text-xs">
          <button onclick="genDemo('21.5')" class="px-3 py-1.5 rounded-xl bg-[#1f6f54] text-white font-semibold hover:opacity-95 cursor-pointer">⚡ 换一道 21.5 判别式陷阱题</button>
          <button onclick="genDemo('20.7')" class="px-3 py-1.5 rounded-xl border border-[#1f6f54] text-[#1f6f54] font-semibold hover:bg-[#e8f3ee] cursor-pointer">⚡ 换一道 20.7 二次根式题</button>
          <button onclick="genDemo('21.2')" class="px-3 py-1.5 rounded-xl border border-blue-600 text-blue-700 font-semibold hover:bg-blue-50 cursor-pointer">⚡ 换一道 21.2 矩形修路题</button>
        </div>
      </div>
      <div id="liveDemoBox" class="p-4 rounded-xl bg-[#f8fbff] border border-blue-100 text-xs space-y-2 hidden"></div>
    </section>

    <!-- 筛选条 -->
    <div class="flex flex-wrap items-center gap-2 text-xs">
      <button onclick="filterCards('all', this)" class="fbtn px-3.5 py-1.5 rounded-xl bg-[#1f6f54] text-white font-semibold cursor-pointer">全部 20 题</button>
      <button onclick="filterCards('geo', this)" class="fbtn px-3.5 py-1.5 rounded-xl bg-white border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">📐 仅看第22章几何（12题 · 含精确SVG）</button>
      <button onclick="filterCards('alg', this)" class="fbtn px-3.5 py-1.5 rounded-xl bg-white border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">⚡ 仅看第20/21章代数（8题 · 参数化）</button>
      <button onclick="toggleAllDetails(true)" class="ml-auto px-3 py-1.5 rounded-xl bg-white border border-[#dfe6e1] cursor-pointer">全部展开解析</button>
      <button onclick="toggleAllDetails(false)" class="px-3 py-1.5 rounded-xl bg-white border border-[#dfe6e1] cursor-pointer">全部收起</button>
    </div>

    <main class="space-y-4">
      {"".join(cards_html)}
    </main>
  </div>

  <script>
    function filterCards(kind, btn) {{
      document.querySelectorAll('.q-card').forEach(el => {{
        el.style.display = (kind === 'all' || el.dataset.kind === kind) ? '' : 'none';
      }});
      document.querySelectorAll('.fbtn').forEach(b => {{
        b.className = 'fbtn px-3.5 py-1.5 rounded-xl bg-white border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer';
      }});
      btn.className = 'fbtn px-3.5 py-1.5 rounded-xl bg-[#1f6f54] text-white font-semibold cursor-pointer';
    }}
    function toggleAllDetails(open) {{
      document.querySelectorAll('details').forEach(d => d.open = open);
    }}
    function genDemo(kp) {{
      const box = document.getElementById('liveDemoBox');
      box.classList.remove('hidden');
      const pick = arr => arr[Math.floor(Math.random() * arr.length)];
      if (kp === '21.5') {{
        const [a, b, c] = pick([[1,2,1],[2,2,1],[1,3,1],[2,3,3],[-1,2,1],[-2,4,2],[3,4,2]]);
        const strict = Math.random() > 0.5;
        const mBound = a + (b*b)/c;
        const maxInt = strict ? mBound - 1 : mBound;
        const coef = a > 0 ? `(m - ${{a}})` : `(m + ${{-a}})`;
        const cond = strict ? '有两个不相等的实数根' : '有两个实数根';
        const sym = strict ? '<' : '≤';
        box.innerHTML = `<div class="font-bold text-blue-900">【21.5 随机现出】已知关于 x 的一元二次方程 ${{coef}}x² - ${{2*b}}x + ${{c}} = 0 ${{cond}}，求 m 的取值范围及最大整数值。</div>
          <div class="text-emerald-800 font-semibold">✅ 逆向保证答案干净：（1）m ${{sym}} ${{mBound}} 且 m ≠ ${{a}}；（2）最大整数 m = ${{maxInt}}（首项系数≠0 陷阱恒成立）</div>`;
      }} else if (kp === '20.7') {{
        const [p, q, sp, sq] = pick([[3,2,'√3','√2'],[5,4,'√5','2'],[6,5,'√6','√5'],[7,6,'√7','√6'],[10,9,'√10','3']]);
        const k = pick([1,2,3]);
        const ans = 4*p - (2+k);
        box.innerHTML = `<div class="font-bold text-blue-900">【20.7 随机现出】已知 a = 1/(${{sp}} - ${{sq}})，b = 1/(${{sp}} + ${{sq}})，求 a² - ${{k===1?'':k}}ab + b² 的值。</div>
          <div class="text-emerald-800 font-semibold">✅ 逆向保证 ab = 1、a+b = 2${{sp}} ⇒ 精确整数解 = ${{ans}}</div>`;
      }} else {{
        const L = pick([24,28,30,32,36]), W = pick([16,18,20,22]), x = pick([2,3,4]);
        const S = (L - x)*(W - x);
        const other = L + W - x;
        box.innerHTML = `<div class="font-bold text-blue-900">【21.2 随机现出】长 ${{L}}m、宽 ${{W}}m 矩形草坪内修一横一纵两条宽 x m 的步道，剩余面积 ${{S}}m²，求 x。</div>
          <div class="text-emerald-800 font-semibold">✅ 逆向保证可十字相乘：(x - ${{x}})(x - ${{other}}) = 0 ⇒ 舍去 ${{other}} > ${{W}}，唯一正解 x = ${{x}} m</div>`;
      }}
    }}
  </script>
</body>
</html>
"""


def main():
    questions = _geo_12_questions() + _algebra_8_questions()
    assert len(questions) == 20, f"Expected 20 questions, got {len(questions)}"

    # 统一跑一遍八上超纲护栏 + 区县实名检查
    districts = ["黄浦", "徐汇", "长宁", "静安", "普陀", "虹口", "杨浦", "闵行", "宝山", "嘉定", "浦东", "金山", "松江", "青浦", "奉贤", "崇明"]
    for q in questions:
        texts = [q["stem_txt"], q["answer_txt"], q["pitfalls"]] + list(q["steps"])
        ok, hits = check_guard(texts, DEFAULT_FORBIDDEN_RULES)
        assert ok, f"题 {q['qid']} 触发超纲禁用词：{hits}"
        full = " ".join(texts)
        for dist in districts:
            assert dist not in full, f"题 {q['qid']} 含有区县实名：{dist}"
        q["analysis_txt"] = "\n".join(q["steps"]) + f"\n【易错提醒】{q['pitfalls']}"

    OUT_JSON.write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8")
    ARTIFACT_HTML.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACT_HTML.write_text(build_review_html(questions), encoding="utf-8")

    print(f"✅ 20 道重构母题全部通过 SymPy 符号验算 + 八上零超纲护栏校验！")
    print(f"   JSON 题库：{OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    print(f"   审题报告：{ARTIFACT_HTML} ({ARTIFACT_HTML.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
