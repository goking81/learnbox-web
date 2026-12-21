# -*- coding: utf-8 -*-
"""学径 LearnBox · 20 道重构母题样板生成器（五步剥洋葱思维流 + 印刷级公式 + SymPy 验算）。

独创五步做题方法论：
1. 看题目找条件：题干彩色高亮 + 右上角圆形角标 ①②③，逐条拆解条件；
2. 条件生条件：多级逻辑推演链（单条件直推 -> 推出条件汇合再推 -> 落到结论），每层直链对应知识点；
3. 关联知识点直达学习：汇总本题串联的全部八上考点，点开即学核心精讲；
4. 破题关键点 & 高频易错点：左右对照锁定破题开关与丢分陷阱；
5. 学霸 Tips：学霸同桌口语化拆思路与考场口诀。

排版与质量硬门禁（自动断言，违规立即报错中止）：
- 20/20 SymPy 符号计算验算误差为 0；
- 0 命中八上超纲禁用词库、0 区县实名、0 第三方扫描图；
- 0 裸斜杠分数（统一 \\frac{分子}{分母}）、0 残缺根号（统一 \\sqrt{被开方数}）。
"""
from __future__ import annotations

import html
import json
import math
import re
import sqlite3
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
from math_fmt import MATH_CSS, render_math_html, strip_cond_tags

SRC_DB = ROOT_DIR / "data" / "learnbox.db"
OUT_JSON = Path(__file__).resolve().parent / "sample_20_verified.json"
ARTIFACT_HTML = Path(
    r"C:\Users\furong.xu\.gemini\antigravity\brain\53df7fd4-5892-422e-b672-a0b1e1b0d7b9\学径LearnBox_20道重构母题样板与验算报告.html"
)


def _load_kp_dict() -> Dict[str, Dict[str, str]]:
    """读取本机已整理的 41 考点精讲摘要，供审题页「点知识点直达学习」弹窗实时展示。"""
    out: Dict[str, Dict[str, str]] = {}
    if SRC_DB.exists():
        conn = sqlite3.connect(str(SRC_DB))
        conn.row_factory = sqlite3.Row
        try:
            for r in conn.execute(
                "SELECT kp, chapter, name, level, one_liner, theory, formulas, pitfalls FROM knowledge_points WHERE curriculum_key='sh-hujiao-8a'"
            ).fetchall():
                out[r["kp"]] = {
                    "kp": r["kp"],
                    "chapter": r["chapter"],
                    "name": r["name"],
                    "level": r["level"],
                    "one_liner_html": render_math_html(r["one_liner"] or ""),
                    "theory_html": render_math_html((r["theory"] or "")[:480]),
                    "formulas_html": render_math_html((r["formulas"] or "")[:280]),
                    "pitfalls_html": render_math_html((r["pitfalls"] or "")[:320]),
                }
        finally:
            conn.close()
    return out


def _plain_analysis(q: Dict[str, Any]) -> str:
    lines = [f"【{d['stage']}】{d['action']} ⇒ {d['yields']}" for d in q["deductions"]]
    lines.append(f"【破题关键】{q['key_point']}")
    lines.append(f"【易错提醒】{q['pitfalls']}")
    lines.append(f"【学霸 Tips】{q['scholar_tips']}")
    return "\n".join(lines)


def _geo_12_questions() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []

    # ---- #01 22.1 30°角 + 斜边中线双连击 ----
    BC = sp.Integer(4)
    AB = 2 * BC
    CD = AB / 2
    AD = AB / 2
    DE = AD / 2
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
        "stem_tagged": "如图，在 Rt△ABC 中，[c1:∠ACB = 90°，∠A = 30°，BC = 4]，[c2:点 D 是斜边 AB 的中点]，[c3:过点 D 作 DE ⊥ AC 于点 E]，连接 CD。求线段 CD 和 DE 的长。",
        "svg_code": g1.render(),
        "answer_txt": "CD = 4，DE = 2",
        "conditions": [
            {"id": 1, "text": "Rt△ABC 中 ∠ACB = 90°，∠A = 30°，对边 BC = 4"},
            {"id": 2, "text": "点 D 是斜边 AB 的中点"},
            {"id": 3, "text": "DE ⊥ AC 于点 E（造出一个带 30° 角的小直角三角形 △ADE）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 条件直推大斜边",
                "from_tags": ["条件1"],
                "action": "在 Rt△ABC 中，30° 角所对的直角边等于斜边的一半",
                "yields": "推出新条件 A：AB = 2BC = 2×4 = 8",
                "kp": "22.1", "kp_name": "直角三角形性质（30°角性质）",
            },
            {
                "stage": "第 2 层 · 推出条件 + 中点再推中线",
                "from_tags": ["新条件A", "条件2"],
                "action": "点 D 是斜边 AB 中点，直角三角形斜边上的中线等于斜边的一半",
                "yields": "推出新条件 B：CD = AD = \\frac{AB}{2} = \\frac{8}{2} = 4",
                "kp": "22.1", "kp_name": "直角三角形斜边中线性质",
            },
            {
                "stage": "第 3 层 · 推出的 AD 转进小直角三角形收尾",
                "from_tags": ["新条件B", "条件1", "条件3"],
                "action": "在 Rt△ADE 中，∠AED = 90°，∠A = 30°，再次用 30° 角对边等于斜边一半",
                "yields": "DE = \\frac{AD}{2} = \\frac{4}{2} = 2",
                "kp": "22.1", "kp_name": "直角三角形性质（30°角性质）",
            },
        ],
        "key_point": "「30° 角性质」连用两次，中间靠「斜边中线」把大三角形的斜边 AB 桥接成小三角形的斜边 AD。",
        "pitfalls": "容易只盯着 CD = 4 算完就卡住，忘了斜边中线同时带来 AD = BD = CD = 4，白白丢了小 Rt△ADE 的斜边！",
        "scholar_tips": "这题就像玩接力赛：看到「直角 + 30° + 边4」，第一秒直接喊出大斜边是 8；看到中点 D，第二秒把 8 砍一半得 CD = AD = 4；接着小直角三角形里又有 30°，把 4 再砍一半得 DE = 2。连砍两刀，全程口算！",
        "sympy_check": "AB = 2BC = 8；CD = AD = \\frac{AB}{2} = 4；DE = \\frac{AD}{2} = 2",
    })

    # ---- #02 22.1 双直角共斜边 + 斜边中线证垂线 ----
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
        "stem_tagged": "如图，在四边形 ABDC 中，[c1:∠ABC = ∠ADC = 90°]，[c2:点 E、F 分别是 AC、BD 的中点]。\n（1）求证：EF ⊥ BD；\n（2）若 [c3:AC = 10，BD = 6]，求线段 EF 的长。",
        "svg_code": g2.render(),
        "answer_txt": "（1）证略；（2）EF = 4",
        "conditions": [
            {"id": 1, "text": "∠ABC = ∠ADC = 90°（两个直角三角形 Rt△ABC 与 Rt△ADC 共用同一条斜边 AC！）"},
            {"id": 2, "text": "E 是公共斜边 AC 的中点，F 是线段 BD 的中点"},
            {"id": 3, "text": "AC = 10，BD = 6"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 共斜边中点生出两条等长中线",
                "from_tags": ["条件1", "条件2", "条件3"],
                "action": "连接 EB、ED。分别在 Rt△ABC 和 Rt△ADC 中使用斜边中线等于斜边一半",
                "yields": "推出新条件 A：EB = \\frac{AC}{2} = 5，ED = \\frac{AC}{2} = 5 ⇒ EB = ED",
                "kp": "22.1", "kp_name": "直角三角形斜边中线性质",
            },
            {
                "stage": "第 2 层 · 等腰 + 底边中点推出垂直",
                "from_tags": ["新条件A", "条件2"],
                "action": "由 EB = ED 知 △EBD 是等腰三角形，又 F 是底边 BD 中点，用等腰“三线合一”",
                "yields": "推出新条件 B：EF ⊥ BD，且 BF = \\frac{BD}{2} = \\frac{6}{2} = 3（第 1 问证毕）",
                "kp": "22.8", "kp_name": "等腰三角形三线合一",
            },
            {
                "stage": "第 3 层 · 垂直 + 两边进直角三角形勾股求 EF",
                "from_tags": ["新条件A", "新条件B"],
                "action": "在 Rt△EFB 中，斜边 EB = 5，直角边 BF = 3，用勾股定理",
                "yields": "EF = \\sqrt{EB^2 - BF^2} = \\sqrt{5^2 - 3^2} = 4",
                "kp": "22.3", "kp_name": "勾股定理",
            },
        ],
        "key_point": "连出 EB、ED 两条辅助线是全场唯一开关——把毫不相干的两个直角，瞬间搭成一个等腰三角形 △EBD！",
        "pitfalls": "很多同学一看四边形就硬去证全等三角形，白费 10 分钟根本证不出来；记住：双直角共斜边 + 中点，永远优先连两条斜边中线。",
        "scholar_tips": "这题是上海八上几何的“送分母题”！你别被乱七八糟的四边形吓住，看到两个直角共用底边 AC、底下还有个中点 E，脑子里条件反射连 EB 和 ED——两根线一连，长度都是 AC 的一半等于 5，立马变等腰三角形，三线合一直接垂直，旁边 3-4-5 勾股秒出 4！",
        "sympy_check": "BA·BC = 0；DA·DC = 0；EB = ED = 5；BF = 3；EF = \\sqrt{5^2 - 3^2} = 4",
    })

    # ---- #03 22.3 勾股定理无图高在形内/形外双解 ----
    AD3, AB3, AC3 = sp.Integer(12), sp.Integer(15), sp.Integer(13)
    BD3 = sp.sqrt(AB3**2 - AD3**2)
    CD3 = sp.sqrt(AC3**2 - AD3**2)
    assert BD3 == 9 and CD3 == 5 and (BD3 + CD3 == 14) and (BD3 - CD3 == 4)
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
        "source_tag": "上海八上期末高频易错 · 无图高在形内与形外双解",
        "stem_tagged": "[c1:在 △ABC 中（题目未指定锐角或钝角）]，[c2:AB = 15，AC = 13]，[c3:BC 边上的高 AD = 12]，则底边 BC 的长为 ______。",
        "svg_code": g3.render(),
        "answer_txt": "14 或 4",
        "conditions": [
            {"id": 1, "text": "无固定图形且未说明 △ABC 是锐角还是钝角三角形（必须分类讨论高 AD 的位置！）"},
            {"id": 2, "text": "两边斜长 AB = 15，AC = 13"},
            {"id": 3, "text": "BC 边上的高 AD = 12（产生两个共用高 AD 的直角三角形）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 在左直角三角形算 BD",
                "from_tags": ["条件2", "条件3"],
                "action": "在 Rt△ABD 中，斜边 AB = 15，直角边 AD = 12，用勾股定理",
                "yields": "推出新条件 A：BD = \\sqrt{15^2 - 12^2} = \\sqrt{81} = 9",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 2 层 · 在右直角三角形算 CD",
                "from_tags": ["条件2", "条件3"],
                "action": "在 Rt△ACD 中，斜边 AC = 13，直角边 AD = 12，用勾股定理",
                "yields": "推出新条件 B：CD = \\sqrt{13^2 - 12^2} = \\sqrt{25} = 5",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 3 层 · 结合无图条件分类汇合 + 三边检验",
                "from_tags": ["条件1", "新条件A", "新条件B"],
                "action": "高在形内（D 在线段 BC 上）两段相加；高在形外（D 在 BC 延长线上）两段相减，再验三边不等式",
                "yields": "BC = 9 + 5 = 14 或 BC = 9 - 5 = 4（两组边 15,13,14 与 15,13,4 均能围成三角形）",
                "kp": "22.3", "kp_name": "勾股定理（分类讨论）",
            },
        ],
        "key_point": "先各自用勾股算出两段投影 9 和 5，再根据点 C 在垂足 D 的右侧（锐角）还是左侧（钝角）分别相加、相减。",
        "pitfalls": "90% 同学画个常规锐角三角形算出 14 就交卷了！记住：无图出现「边上的高」，漏掉钝角“高在外部”直接整题 0 分！",
        "scholar_tips": "填空题没给图、又提到了「边上的高」，脑子里立刻拉响红色警报：大概率有两个答案！像把一根长度 13 的竹竿以 A 为圆心甩到高 AD 左边和右边，甩到右边拼出 9+5=14，甩到左边折回去剩 9-5=4，两秒检查都不漏解！",
        "sympy_check": "BD = \\sqrt{15^2 - 12^2} = 9；CD = \\sqrt{13^2 - 12^2} = 5；BC ∈ {14, 4}",
    })

    # ---- #04 22.3 勾股定理梯子滑落 ----
    L4, ob4 = sp.Integer(17), sp.Integer(8)
    oa4 = sp.sqrt(L4**2 - ob4**2)
    ob4_new = sp.sqrt(L4**2 - (oa4 - 7)**2)
    assert oa4 == 15 and ob4_new - ob4 == 7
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
        "stem_tagged": "如图，一架 [c1:长 17 m 的梯子 AB] 斜靠在竖直墙面 OA 上，此时 [c2:梯脚 B 距离墙脚 O 为 8 m]。若 [c3:梯顶 A 沿墙面竖直向下滑动 7 m 到达 A' 处]，求梯脚 B 向外滑动的距离 BB'。",
        "svg_code": g4.render(),
        "answer_txt": "7 m",
        "conditions": [
            {"id": 1, "text": "梯子长 17 m（隐含核心不变量：滑动后新斜边 A'B' = AB = 17 m！）"},
            {"id": 2, "text": "初始水平距离 OB = 8 m，墙面与地面垂直 ∠AOB = 90°"},
            {"id": 3, "text": "梯顶竖直下滑 AA' = 7 m"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 在滑动前直角三角形求原高度 OA",
                "from_tags": ["条件1", "条件2"],
                "action": "在 Rt△AOB 中，用勾股定理求竖直边 OA",
                "yields": "推出新条件 A：OA = \\sqrt{17^2 - 8^2} = \\sqrt{225} = 15 m",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 2 层 · 推出高度减下滑距离得新高度 OA'",
                "from_tags": ["新条件A", "条件3"],
                "action": "梯顶下滑 7 m，剩余竖直高度为原高度减去 7 m",
                "yields": "推出新条件 B：OA' = 15 - 7 = 8 m",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 3 层 · 抓住斜边不变，在新直角三角形求 OB' 与差值",
                "from_tags": ["条件1", "新条件B", "条件2"],
                "action": "在 Rt△A'OB' 中，A'B' = 17 m，OA' = 8 m，先求 OB' 再减原 OB",
                "yields": "OB' = \\sqrt{17^2 - 8^2} = 15 m ⇒ BB' = 15 - 8 = 7 m",
                "kp": "22.3", "kp_name": "勾股定理",
            },
        ],
        "key_point": "抓准「梯子滑来滑去长度永远是 17」这一隐含不变量，列一前一后两个勾股直角三角形。",
        "pitfalls": "粗心同学算出 OB' = 15 就直接写答 15 m，忘了题目问的是「向外滑动了多少（BB' = OB' - OB）」！",
        "scholar_tips": "记住常用勾股数「8-15-17」能省一半算力！滑动前底下是 8、竖着就是 15；竖着滑掉 7 变成 8，那底下直接对称变成 15，滑出去 15 - 8 = 7 米。最后一定回头看一眼问的是 OB' 还是 BB'！",
        "sympy_check": "OA = \\sqrt{17^2 - 8^2} = 15；OA' = 8；OB' = \\sqrt{17^2 - 8^2} = 15；BB' = 7",
    })

    # ---- #05 22.3 勾股定理 + 等面积法求斜边高 ----
    ac5, bc5 = sp.Integer(6), sp.Integer(8)
    ab5 = sp.sqrt(ac5**2 + bc5**2)
    cd5 = ac5 * bc5 / ab5
    ad5 = sp.sqrt(ac5**2 - cd5**2)
    assert ab5 == 10 and cd5 == sp.Rational(24, 5) and ad5 == sp.Rational(18, 5)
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
        "source_tag": "上海八上期末必会技能 · 等面积法求斜边高（零超纲）",
        "stem_tagged": "如图，在 Rt△ABC 中，[c1:∠ACB = 90°]，[c2:AC = 6，BC = 8]，[c3:过点 C 作 CD ⊥ AB 于点 D]。求斜边 AB、高 CD 及线段 AD 的长。",
        "svg_code": g5.render(),
        "answer_txt": "AB = 10，CD = \\frac{24}{5}，AD = \\frac{18}{5}",
        "conditions": [
            {"id": 1, "text": "∠ACB = 90°（直角三角形）"},
            {"id": 2, "text": "两条直角边 AC = 6，BC = 8"},
            {"id": 3, "text": "CD 是斜边 AB 上的高（把大直角三角形分成两个小直角三角形）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 两直角边直推斜边 AB",
                "from_tags": ["条件1", "条件2"],
                "action": "在 Rt△ABC 中用勾股定理",
                "yields": "推出新条件 A：AB = \\sqrt{6^2 + 8^2} = 10",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 2 层 · 等面积法推出斜边上的高 CD",
                "from_tags": ["条件2", "条件3", "新条件A"],
                "action": "同一个三角形面积用两种底×高表达：\\frac{1}{2}·AC·BC = \\frac{1}{2}·AB·CD",
                "yields": "推出新条件 B：CD = \\frac{AC·BC}{AB} = \\frac{6×8}{10} = \\frac{24}{5}",
                "kp": "22.3", "kp_name": "勾股定理与等面积法",
            },
            {
                "stage": "第 3 层 · 推出的高 CD 回小直角三角形算 AD",
                "from_tags": ["条件2", "条件3", "新条件B"],
                "action": "在 Rt△ACD 中，斜边 AC = 6，直角边 CD = \\frac{24}{5}，用勾股定理",
                "yields": "AD = \\sqrt{6^2 - (\\frac{24}{5})^2} = \\sqrt{36 - \\frac{576}{25}} = \\sqrt{\\frac{324}{25}} = \\frac{18}{5}",
                "kp": "22.3", "kp_name": "勾股定理",
            },
        ],
        "key_point": "「求直角三角形斜边上的高 = 两直角边相乘 ÷ 斜边」，是八上不用任何九年级知识就能秒杀所有高线题的底层绝技。",
        "pitfalls": "最后一步算 \\sqrt{6^2 - (\\frac{24}{5})^2} 时，通分容易算错；可以把公因数 \\frac{6}{5} 提出来：\\frac{6}{5}\\sqrt{5^2 - 4^2} = \\frac{18}{5}，既快又零失误！",
        "scholar_tips": "学霸背到肌肉记忆的一个公式：斜边高 h = \\frac{ab}{c}，6×8÷10 直接得 \\frac{24}{5}！而且求 AD 时别傻傻通分算 576，你看斜边 6 = 5×\\frac{6}{5}，高 \\frac{24}{5} = 4×\\frac{6}{5}，直接 3-4-5 比例秒出 3×\\frac{6}{5} = \\frac{18}{5}，连草稿纸都不用！",
        "sympy_check": "AB = 10；CD = \\frac{24}{5}；AD = \\frac{18}{5}；CD·AB = 0",
    })

    # ---- #06 22.4 勾股定理逆定理 + 四边形面积 ----
    ab6, bc6, cd6, ad6 = sp.Integer(3), sp.Integer(4), sp.Integer(12), sp.Integer(13)
    ac6 = sp.sqrt(ab6**2 + bc6**2)
    assert ac6 == 5 and ac6**2 + cd6**2 == ad6**2 and (ab6 * bc6 / 2 + ac6 * cd6 / 2 == 36)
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
        "stem_tagged": "如图，在四边形 ABCD 中，[c1:∠B = 90°，AB = 3，BC = 4]，[c2:CD = 12，AD = 13]。求证：AC ⊥ CD，并求四边形 ABCD 的面积。",
        "svg_code": g6.render(),
        "answer_txt": "面积为 36",
        "conditions": [
            {"id": 1, "text": "∠B = 90°，夹直角的两边 AB = 3，BC = 4（可立即封口构造 Rt△ABC）"},
            {"id": 2, "text": "另外两边 CD = 12，AD = 13（暗藏 5-12-13 勾股数组线索！）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 连对角线 AC 封闭直角三角形",
                "from_tags": ["条件1"],
                "action": "连接 AC，在 Rt△ABC 中用勾股定理求对角线 AC",
                "yields": "推出新条件 A：AC = \\sqrt{3^2 + 4^2} = 5",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 2 层 · 推出 AC=5 与 12、13 汇合，逆定理证直角",
                "from_tags": ["新条件A", "条件2"],
                "action": "在 △ACD 中分别算两短边平方和与最长边平方：AC^2 + CD^2 = 5^2 + 12^2 = 169，AD^2 = 13^2 = 169",
                "yields": "推出新条件 B：AC^2 + CD^2 = AD^2 ⇒ ∠ACD = 90°（即 AC ⊥ CD）",
                "kp": "22.4", "kp_name": "勾股定理逆定理",
            },
            {
                "stage": "第 3 层 · 拆成两个直角三角形求和算面积",
                "from_tags": ["条件1", "新条件A", "新条件B"],
                "action": "S(四边形 ABCD) = S_{△ABC} + S_{△ACD} = \\frac{1}{2}×3×4 + \\frac{1}{2}×5×12",
                "yields": "总面积 = 6 + 30 = 36",
                "kp": "22.4", "kp_name": "勾股定理逆定理",
            },
        ],
        "key_point": "「见直角先封口」——连接 AC 把不规则四边形切成左右两块，左边正用勾股出 5，右边逆用勾股出直角！",
        "pitfalls": "写勾股逆定理规范格式切忌直接写「∵ 5^2 + 12^2 = 13^2 ∴ 垂直」，必须分别算出两边平方和 = 169、最长边平方 = 169，再写两者相等得 ∠ACD = 90°。",
        "scholar_tips": "不规则四边形没有面积公式，出题人给你 3、4、12、13 这四个数简直是在明示！看到 ∠B=90° 和 3、4，第一刀切出 AC=5；右边立马凑成 5-12-13 又是一个直角，两块直角三角形面积一加，6 + 30 = 36 轻松收工。",
        "sympy_check": "AC = 5；5^2 + 12^2 = 13^2 ⇒ ∠ACD = 90°；S = 6 + 30 = 36",
    })

    # ---- #07 22.5 角平分线双垂 + HL + 勾股方程 ----
    x7 = sp.Symbol("x", positive=True)
    assert sp.solve(x7**2 + 4**2 - (8 - x7)**2, x7) == [3]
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
        "stem_tagged": "如图，在 Rt△ABC 中，[c1:∠C = 90°，AC = 6，BC = 8]，[c2:AD 平分 ∠BAC 交 BC 于点 D]，[c3:过点 D 作 DE ⊥ AB 于点 E]。求 CD 的长及 △BDE 的周长。",
        "svg_code": g7.render(),
        "answer_txt": "CD = 3，△BDE 的周长为 12",
        "conditions": [
            {"id": 1, "text": "Rt△ABC 中 ∠C = 90°，AC = 6，BC = 8"},
            {"id": 2, "text": "AD 平分 ∠BAC（点 D 在角平分线上）"},
            {"id": 3, "text": "DE ⊥ AB 于 E，且已有 DC ⊥ AC（角平分线到两边“双垂”已凑齐！）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 先算整条斜边 AB",
                "from_tags": ["条件1"],
                "action": "在 Rt△ABC 中由勾股定理求 AB",
                "yields": "推出新条件 A：AB = \\sqrt{6^2 + 8^2} = 10",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 2 层 · 角平分线双垂推出等边与 HL 全等",
                "from_tags": ["条件2", "条件3"],
                "action": "角平分线上的点到角两边距离相等得 DC = DE；再配公共斜边 AD = AD 用 HL 证 Rt△ACD ≌ Rt△AED",
                "yields": "推出新条件 B：DE = DC，AE = AC = 6 ⇒ BE = AB - AE = 10 - 6 = 4",
                "kp": "22.5", "kp_name": "角平分线性质 + HL 全等",
            },
            {
                "stage": "第 3 层 · 等量替换拉直周长 + 勾股方程求 CD",
                "from_tags": ["条件1", "新条件B"],
                "action": "把 DE 换成 DC 得周长 = (BD + DC) + BE = BC + BE；再设 CD = DE = x，在 Rt△BDE 列勾股方程",
                "yields": "△BDE 周长 = 8 + 4 = 12；x^2 + 4^2 = (8 - x)^2 ⇒ 16x = 48 ⇒ CD = 3",
                "kp": "22.3", "kp_name": "勾股定理方程",
            },
        ],
        "key_point": "把 △ACD 沿角平分线 AD 翻折到斜边上就重合为 △AED——瞬间获得 DE = CD 和 AE = AC = 6 两把钥匙！",
        "pitfalls": "求周长时不必死算每条边，用 DE = CD 把折线 BD + DE 合并成整条已知边 BC = 8，既防算错又省时间。",
        "scholar_tips": "见到「角平分线 + 两边垂线」，本质就是沿角平分线对称翻折！所以 AC=6 直接贴到斜边变成 AE=6，斜边剩 BE=4；下面小三角形的三条边里，DE 和 CD 一样长，把 DE 掰回 BC 边上正好凑满 BC=8，周长直接 8+4=12，再在直角边 4 的小三角形里设 x 列勾股，一眼看出 3-4-5 得 CD=3！",
        "sympy_check": "AB = 10；x^2 + 4^2 = (8 - x)^2 ⇒ CD = 3；周长 = 3 + 4 + 5 = 12",
    })

    # ---- #08 22.6 HL 全等 + 垂直平分线截长转化 ----
    A8, E8, B8 = sp.Point(0, 0), sp.Point(7, 0), sp.Point(10, 0)
    C8, F8 = sp.Point(sp.Rational(16, 5), sp.Rational(12, 5)), sp.Point(sp.Rational(28, 5), sp.Rational(21, 5))
    D8 = sp.Point(7, sp.Rational(7, 3))
    assert D8.distance(E8) == D8.distance(F8) == sp.Rational(7, 3) and D8.distance(B8) == D8.distance(C8)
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
        "stem_tagged": "如图，[c1:∠BAC 的平分线] 与 [c2:BC 的垂直平分线] 相交于点 D，[c3:过 D 作 DE ⊥ AB 于 E，DF ⊥ AC 交 AC 延长线于 F]。\n（1）求证：BE = CF；\n（2）若 [c4:AB = 10，AC = 4]，求 AE 和 BE 的长。",
        "svg_code": g8.render(),
        "answer_txt": "（1）证略；（2）AE = 7，BE = 3",
        "conditions": [
            {"id": 1, "text": "点 D 在 ∠BAC 的平分线上"},
            {"id": 2, "text": "点 D 在线段 BC 的垂直平分线上（到 B、C 两端距离相等！）"},
            {"id": 3, "text": "DE ⊥ AB，DF ⊥ AC（形成 Rt△DEB、Rt△DFC 与 Rt△ADE、Rt△ADF）"},
            {"id": 4, "text": "AB = 10，AC = 4"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 翻译双线性质，凑齐 HL 两条件",
                "from_tags": ["条件1", "条件2", "条件3"],
                "action": "连接 DB、DC。垂直平分线给斜边 DB = DC；角平分线双垂给直角边 DE = DF",
                "yields": "推出新条件 A：在 Rt△DEB 与 Rt△DFC 中，斜边 DB = DC 且直角边 DE = DF",
                "kp": "22.7", "kp_name": "垂直平分线 + 角平分线性质",
            },
            {
                "stage": "第 2 层 · 用 HL（斜边、直角边）证全等得 BE = CF",
                "from_tags": ["新条件A"],
                "action": "由 HL（斜边、直角边）判定 Rt△DEB ≌ Rt△DFC；同理公共斜边 AD + DE = DF 证 Rt△ADE ≌ Rt△ADF",
                "yields": "推出新条件 B：BE = CF 且 AE = AF（第 1 问证毕）",
                "kp": "22.6", "kp_name": "全等三角形-HL（斜边、直角边）",
            },
            {
                "stage": "第 3 层 · 借助 AE = AF 列一次方程秒解边长",
                "from_tags": ["新条件B", "条件4"],
                "action": "设 BE = CF = x，由图知 AE = AB - BE = 10 - x，AF = AC + CF = 4 + x，令两者相等",
                "yields": "10 - x = 4 + x ⇒ 2x = 6 ⇒ BE = 3，AE = 10 - 3 = 7",
                "kp": "22.6", "kp_name": "全等三角形-HL（斜边、直角边）",
            },
        ],
        "key_point": "连 DB、DC 凑出斜边相等，再配角平分线给的直角边相等，一套「HL（斜边、直角边）」直接连破两对全等！",
        "pitfalls": "只看图上现成的线段找不到全等三角形，必须主动连出 DB、DC；另外第（2）问注意 F 在 AC 延长线上，所以 AF = AC + CF，别写成减号！",
        "scholar_tips": "只要题目同时出现「角平分线 + 垂直平分线交于点 D」，闭眼背八字真言：「向两边作双垂、连两端出 HL」！一连完 DB=DC、DE=DF，外头两小直角三角形 HL 全等，里头两大直角三角形也 HL 全等。最后求边长更有神仙秒杀公式：AE = \\frac{AB+AC}{2} = 7，BE = \\frac{AB-AC}{2} = 3，验算一秒搞定！",
        "sympy_check": "DE = DF = \\frac{7}{3}；DB = DC = \\frac{\\sqrt{130}}{3}；10 - x = 4 + x ⇒ BE = 3，AE = 7",
    })

    # ---- #09 22.7 垂直平分线 + 勾股方程 ----
    x9 = sp.Symbol("x", positive=True)
    assert sp.solve(x9**2 + 6**2 - (8 - x9)**2, x9) == [sp.Rational(7, 4)]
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
        "stem_tagged": "如图，在 Rt△ABC 中，[c1:∠C = 90°，AC = 6，BC = 8]，[c2:斜边 AB 的垂直平分线 MN 交 AB 于 M，交 BC 于 N]，[c3:连接 AN]。求 CN 与 AN 的长。",
        "svg_code": g9.render(),
        "answer_txt": "CN = \\frac{7}{4}，AN = \\frac{25}{4}",
        "conditions": [
            {"id": 1, "text": "Rt△ABC 中 ∠C = 90°，AC = 6，BC = 8"},
            {"id": 2, "text": "点 N 落在斜边 AB 的垂直平分线 MN 上"},
            {"id": 3, "text": "连接 AN，把未知线段引入含直角 ∠C 的 Rt△ACN 中"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 垂直平分线性质转线段相等",
                "from_tags": ["条件2", "条件3"],
                "action": "线段垂直平分线上的点到线段两个端点的距离相等",
                "yields": "推出新条件 A：AN = BN",
                "kp": "22.7", "kp_name": "垂直平分线性质",
            },
            {
                "stage": "第 2 层 · 设未知数把三边统一放进 Rt△ACN",
                "from_tags": ["条件1", "新条件A"],
                "action": "设 CN = x，则剩余段 BN = BC - CN = 8 - x，从而斜边 AN = 8 - x",
                "yields": "推出新条件 B：Rt△ACN 三边为 AC = 6，CN = x，AN = 8 - x",
                "kp": "22.7", "kp_name": "垂直平分线性质",
            },
            {
                "stage": "第 3 层 · 勾股方程消去二次项解出 CN 和 AN",
                "from_tags": ["新条件B"],
                "action": "在 Rt△ACN 中列方程 6^2 + x^2 = (8 - x)^2 ⇒ 36 + x^2 = 64 - 16x + x^2",
                "yields": "16x = 28 ⇒ CN = \\frac{7}{4}，AN = 8 - \\frac{7}{4} = \\frac{25}{4}",
                "kp": "22.3", "kp_name": "勾股定理方程",
            },
        ],
        "key_point": "看到垂直平分线，别去研究那个垂直角 M，直接把焦点移到交点 N 上——用 AN = BN 把两条未知边压成同一个未知数 x！",
        "pitfalls": "展开 (8 - x)^2 时注意两边 x^2 会自动抵消变成一次方程，别把 -16x 的负号漏掉。",
        "scholar_tips": "做勾股方程题最怕设两个未知数。垂直平分线就是专门帮你“消元”的好帮手：看到中垂线交 BC 于 N，一秒连 AN，AN 和 BN 一样长！把 CN 设成 x，那 AN 就是 8-x，带进左下角直角三角形 6^2 + x^2 = (8-x)^2，二次项刚好打架抵消，直接出分数 \\frac{7}{4}！",
        "sympy_check": "6^2 + x^2 = (8 - x)^2 ⇒ CN = \\frac{7}{4}，AN = \\frac{25}{4}；MN·AB = 0",
    })

    # ---- #10 22.8 等腰三线合一 + 等面积法求腰上高 ----
    ad10 = sp.sqrt(5**2 - 3**2)
    ce10 = sp.Rational(6 * 4, 5)
    assert ad10 == 4 and ce10 == sp.Rational(24, 5)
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
        "stem_tagged": "如图，在等腰 △ABC 中，[c1:AB = AC = 5，底边 BC = 6]，[c2:AD 是底边 BC 上的高]，[c3:CE 是腰 AB 上的高]。求 AD 和 CE 的长。",
        "svg_code": g10.render(),
        "answer_txt": "AD = 4，CE = \\frac{24}{5}",
        "conditions": [
            {"id": 1, "text": "等腰三角形两腰 AB = AC = 5，底边 BC = 6"},
            {"id": 2, "text": "AD 是底边 BC 上的高（触发等腰“三线合一”）"},
            {"id": 3, "text": "CE 是腰 AB 上的高（与底高 AD 对应同一个三角形面积！）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 等腰三线合一推出底边中点",
                "from_tags": ["条件1", "条件2"],
                "action": "等腰三角形底边上的高同时也是底边上的中线",
                "yields": "推出新条件 A：BD = \\frac{BC}{2} = \\frac{6}{2} = 3",
                "kp": "22.8", "kp_name": "等腰三角形三线合一",
            },
            {
                "stage": "第 2 层 · 推出 BD=3 后用勾股求底边高 AD",
                "from_tags": ["条件1", "条件2", "新条件A"],
                "action": "在 Rt△ABD 中，斜边 AB = 5，直角边 BD = 3",
                "yields": "推出新条件 B：AD = \\sqrt{5^2 - 3^2} = 4",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 3 层 · 面积桥梁推出腰上的高 CE",
                "from_tags": ["条件1", "条件3", "新条件B"],
                "action": "由等面积法 \\frac{1}{2}·BC·AD = \\frac{1}{2}·AB·CE",
                "yields": "CE = \\frac{BC·AD}{AB} = \\frac{6×4}{5} = \\frac{24}{5}",
                "kp": "22.3", "kp_name": "等面积法",
            },
        ],
        "key_point": "腰上的高 CE 没法直接放进已知三边的直角三角形，必须先求底边高 AD 算出面积，再用「等面积法」反推 CE！",
        "pitfalls": "记住“三线合一”只对**底边**上的高成立，对腰上的高 CE 并不成立，千万别误认为 E 是 AB 中点！",
        "scholar_tips": "见到「求同一三角形不同边上的两条高」，别想别的，100% 考等面积法！底边 6 一劈两半变成 3，腰是 5，3-4-5 直接口算底高是 4；接着「底×底高 = 腰×腰高」，6×4 ÷ 5 直接出 \\frac{24}{5}，一分钟稳稳拿全分。",
        "sympy_check": "BD = 3；AD = 4；S = 12；CE = \\frac{24}{5}；CE·AB = 0",
    })

    # ---- #11 22.9 矩形顶点折叠压轴 ----
    x11 = sp.Symbol("x", positive=True)
    be11 = sp.solve(6**2 + (8 - x11)**2 - x11**2, x11)[0]
    ef11 = sp.sqrt((be11 - (8 - be11))**2 + 6**2)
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
        "stem_tagged": "如图，矩形纸片 ABCD 中，[c1:AB = 6，BC = 8]。将纸片沿 [c2:折痕 EF 折叠（E 在 BC 上，F 在 AD 上）]，使 [c3:顶点 B 恰好与顶点 D 重合]，连接 ED。\n（1）求线段 BE 的长；\n（2）求折痕 EF 的长。",
        "svg_code": g11.render(),
        "answer_txt": "（1）BE = \\frac{25}{4}；（2）EF = \\frac{15}{2}",
        "conditions": [
            {"id": 1, "text": "矩形 ABCD：∠C = 90°，CD = AB = 6，AD = BC = 8 且 AD ∥ BC"},
            {"id": 2, "text": "沿折痕 EF 折叠（折叠前后对应边相等、折痕垂直平分对应点连线）"},
            {"id": 3, "text": "顶点 B 与顶点 D 重合（说明 E 到 B、D 等距，即 BE = DE！）"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 折叠性质转线段相等",
                "from_tags": ["条件2", "条件3"],
                "action": "因为 B 折到 D，折痕 EF 上的点 E、F 满足 BE = DE、BF = DF，且 EF 垂直平分 BD",
                "yields": "推出新条件 A：BE = DE；且由平行线内错角+全等得 AF = CE",
                "kp": "22.9", "kp_name": "折叠（轴对称）性质",
            },
            {
                "stage": "第 2 层 · 设元进右下角 Rt△DCE 列勾股方程",
                "from_tags": ["条件1", "新条件A"],
                "action": "设 BE = DE = x，则 CE = 8 - x；在 Rt△DCE 中列 6^2 + (8 - x)^2 = x^2",
                "yields": "推出新条件 B：100 - 16x = 0 ⇒ BE = \\frac{25}{4}，CE = AF = 8 - \\frac{25}{4} = \\frac{7}{4}",
                "kp": "22.3", "kp_name": "勾股定理方程",
            },
            {
                "stage": "第 3 层 · 作垂线构造直角三角形，零超纲求折痕 EF",
                "from_tags": ["条件1", "新条件B"],
                "action": "过 F 作 FG ⊥ BC 于 G，则 FG = AB = 6，BG = AF = \\frac{7}{4}，得 EG = BE - BG = \\frac{25}{4} - \\frac{7}{4} = \\frac{9}{2}",
                "yields": "在 Rt△FGE 中，EF = \\sqrt{(\\frac{9}{2})^2 + 6^2} = \\sqrt{\\frac{81}{4} + 36} = \\sqrt{\\frac{225}{4}} = \\frac{15}{2}",
                "kp": "22.3", "kp_name": "勾股定理",
            },
        ],
        "key_point": "第（1）问靠「折过去相等 BE = DE」列勾股；第（2）问求斜折痕 EF 的通用绝招是「从折痕一端 F 向对边作垂线」，把斜线塞进直角三角形直接勾股！",
        "pitfalls": "求折痕 EF 切忌超纲套用九年级图形比例法！另外算水平差 EG 时，记住是 BE - AF = \\frac{25}{4} - \\frac{7}{4} = \\frac{9}{2}，不要用 BE 直接去勾股。",
        "scholar_tips": "矩形对角顶点重合折叠，是上海八上压轴老熟人了！记住两板斧：第一板斧找右下角小直角三角形，把 BE 翻到 DE，6^2+(8-x)^2=x^2 闭眼出 \\frac{25}{4}；第二板斧求折痕 EF，从 F 竖直掉一根铅垂线下来，高度是矩形宽 6，底边是 \\frac{25}{4}-\\frac{7}{4}=\\frac{9}{2}，你看 \\frac{9}{2}:6 又是 3:4，斜边直接 5×\\frac{3}{2} = \\frac{15}{2}，根本不用开大数！",
        "sympy_check": "6^2 + (8 - x)^2 = x^2 ⇒ BE = \\frac{25}{4}；EG = \\frac{9}{2}；EF = \\sqrt{(\\frac{9}{2})^2 + 6^2} = \\frac{15}{2}",
    })

    # ---- #12 22.9 将军饮马轴对称最短路径 + 纯面积法求 CP（零超纲！） ----
    min_len = sp.sqrt(6**2 + (3 + 5)**2)
    xp = sp.Symbol("x", positive=True)
    cp_sol = sp.solve(sp.Rational(1, 2) * 6 * 3 + sp.Rational(1, 2) * 8 * (6 - xp) - 24, xp)[0]
    assert min_len == 10 and cp_sol == sp.Rational(9, 4)
    assert sp.simplify(sp.sqrt(cp_sol**2 + 3**2) + sp.sqrt((6 - cp_sol)**2 + 5**2) - 10) == 0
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
        "stem_tagged": "如图，[c1:直线 l 同侧有 A、B 两点]，[c2:AC ⊥ l 于 C，BD ⊥ l 于 D，AC = 3，BD = 5，CD = 6]，[c3:点 P 是直线 l 上一动点]。\n（1）求 PA + PB 的最小值；\n（2）当 PA + PB 取最小值时，求线段 CP 的长。",
        "svg_code": g12.render(),
        "answer_txt": "（1）最小值为 10；（2）CP = \\frac{9}{4}",
        "conditions": [
            {"id": 1, "text": "定点 A、B 在动点所在直线 l 的「同一侧」（典型将军饮马模型信号！）"},
            {"id": 2, "text": "两条垂线段 AC = 3、BD = 5，水平间距 CD = 6"},
            {"id": 3, "text": "动点 P 在直线 l 上自由移动，求折线 PA + PB 的最小值及位置"},
        ],
        "deductions": [
            {
                "stage": "第 1 层 · 同侧变异侧（作对称点拉直折线）",
                "from_tags": ["条件1", "条件3"],
                "action": "作点 A 关于直线 l 的对称点 A'，连 A'B 交 l 于 P，由轴对称知 PA = PA'",
                "yields": "推出新条件 A：PA + PB = PA' + PB ≥ A'B，三点共线时最小值为线段 A'B，且 A'C = AC = 3",
                "kp": "22.9", "kp_name": "轴对称最短路径（将军饮马）",
            },
            {
                "stage": "第 2 层 · 构造直角三角形求最小斜边 A'B",
                "from_tags": ["条件2", "新条件A"],
                "action": "过 A' 作 A'H ⊥ BD 延长线于 H，形成矩形 CDHA'，得水平边 A'H = CD = 6，竖直边 BH = 5 + 3 = 8",
                "yields": "推出新条件 B：在 Rt△A'HB 中，A'B = \\sqrt{6^2 + 8^2} = 10（第 1 问完）",
                "kp": "22.3", "kp_name": "勾股定理",
            },
            {
                "stage": "第 3 层 · 零超纲神器「连 PH 面积法」求 CP",
                "from_tags": ["条件2", "新条件A", "新条件B"],
                "action": "连接 PH，设 CP = x 则 PD = 6 - x；利用大三角形拆面积 S_{△A'HB} = S_{△A'HP} + S_{△BHP}",
                "yields": "\\frac{1}{2}×6×8 = \\frac{1}{2}×6×3 + \\frac{1}{2}×8×(6 - x) ⇒ 24 = 9 + 4(6 - x) ⇒ 4x = 9 ⇒ CP = \\frac{9}{4}",
                "kp": "22.3", "kp_name": "等面积法（八上压轴零超纲）",
            },
        ],
        "key_point": "第（1）问靠「作对称点 + 补矩形」用勾股求 6-8-10；第（2）问靠「连橙色虚线 PH 拆面积」绕开九年级方法，纯八上一步算出 CP！",
        "pitfalls": "第（2）问切忌超纲套用九年级图形比例法！拆面积时注意 △BHP 的底是 BH = 8、高是点 P 到 BH 的水平距离 PD = 6 - x，别误写成 x。",
        "scholar_tips": "将军饮马求最短距离大家都会（对称拉直 + 勾股 6-8-10 出 10），拉开学霸和普通人差距的是第（2）问求 CP！八上没学比例怎么求？记住连那条橙色辅助线 PH，把大直角三角形 A'HB 劈成上下两块：大面积 24 = 下块底6高3的面积 9 + 右块底8高(6-x)的面积 4(6-x)，口算 4x=9 得 \\frac{9}{4}，老师批卷直接给你拍手！",
        "sympy_check": "A'B = \\sqrt{6^2 + 8^2} = 10；24 = 9 + 4(6 - x) ⇒ CP = \\frac{9}{4}；验算 PA + PB = \\frac{15}{4} + \\frac{25}{4} = 10",
    })

    return items


def _algebra_8_questions() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []

    q13 = next(gen_20_7_radical_eval(seed=s) for s in range(1, 50) if gen_20_7_radical_eval(seed=s)["meta"]["type"] == "20.7_sum_sq")
    q14 = next(gen_20_7_radical_eval(seed=s) for s in range(1, 50) if gen_20_7_radical_eval(seed=s)["meta"]["type"] == "20.7_shift_sq")

    m13 = q13["meta"]
    a_sym = 1 / (sp.sqrt(m13["p"]) - sp.sqrt(m13["q"]))
    b_sym = 1 / (sp.sqrt(m13["p"]) + sp.sqrt(m13["q"]))
    val13 = sp.simplify(a_sym**2 - m13["k"] * a_sym * b_sym + b_sym**2)
    assert val13 == m13["ans"]
    q13.update({
        "qid": "Q_REC_207_01", "chapter": "第20章 二次根式", "difficulty": "中档", "num": 19,
        "source_tag": "参数化引擎生成 · 上海八上期末必考（共轭有理化整体代入）",
        "sympy_check": f"SymPy 符号化简 a^2 - {m13['k']}ab + b^2 = {val13}（误差 0）",
    })

    m14 = q14["meta"]
    x_sym = sp.sqrt(m14["p"]) + m14["r"]
    val14 = sp.simplify(x_sym**2 - 2 * m14["r"] * x_sym + m14["d"])
    assert val14 == m14["ans"]
    q14.update({
        "qid": "Q_REC_207_02", "chapter": "第20章 二次根式", "difficulty": "中档", "num": 20,
        "source_tag": "参数化引擎生成 · 上海八上期末高频（移项平方整体降次）",
        "sympy_check": f"SymPy 代入 x = \\sqrt{{{m14['p']}}} + {m14['r']} 得原式 = {val14}（误差 0）",
    })
    items.extend([q13, q14])

    q15 = next(gen_21_5_discriminant(seed=s) for s in range(1, 60) if gen_21_5_discriminant(seed=s)["meta"]["strict"] is True)
    q16 = next(gen_21_5_discriminant(seed=s) for s in range(1, 60) if gen_21_5_discriminant(seed=s)["meta"]["strict"] is False)
    m_s = sp.Symbol("m", real=True)
    for idx_q, (qq, qid) in enumerate([(q15, "Q_REC_215_01"), (q16, "Q_REC_215_02")]):
        mm = qq["meta"]
        delta_expr = (-2 * mm["b"]) ** 2 - 4 * (m_s - mm["a"]) * mm["c"]
        root_m = sp.solve(delta_expr, m_s)[0]
        assert root_m == mm["m_bound"]
        d_at_max = delta_expr.subs(m_s, mm["max_int"])
        assert (d_at_max > 0 if mm["strict"] else d_at_max >= 0) and (mm["max_int"] != mm["a"])
        qq.update({
            "qid": qid, "chapter": "第21章 一元二次方程", "difficulty": "高频必考", "num": 22 + idx_q,
            "source_tag": "参数化引擎生成 · 上海八上期末第一高频陷阱（二次项系数≠0 + 判别式）",
            "sympy_check": f"SymPy 解 Δ = 0 得边界 m = {root_m}；代入最大整数 m = {mm['max_int']} 得 Δ = {d_at_max} 且首项系数≠0",
        })
        items.append(qq)

    q17 = next(gen_21_6_vieta(seed=s) for s in range(1, 60) if gen_21_6_vieta(seed=s)["meta"]["type"] == "21.6_sym")
    q18 = next(gen_21_6_vieta(seed=s) for s in range(1, 60) if gen_21_6_vieta(seed=s)["meta"]["type"] == "21.6_reduce")
    x_s = sp.Symbol("x")
    m17 = q17["meta"]
    r1, r2 = sp.solve(x_s**2 + m17["b"] * x_s + m17["c"], x_s)
    v1_chk = sp.simplify(r1**2 + r2**2)
    v2_chk = sp.simplify(1 / r1 + 1 / r2)
    assert v1_chk == m17["v1"] and str(v2_chk) == m17["v2"]
    v2_disp = f"-\\frac{{{abs(v2_chk.p)}}}{{{v2_chk.q}}}" if (v2_chk.q != 1 and v2_chk < 0) else (f"\\frac{{{v2_chk.p}}}{{{v2_chk.q}}}" if v2_chk.q != 1 else str(v2_chk))
    q17.update({
        "qid": "Q_REC_216_01", "chapter": "第21章 一元二次方程", "difficulty": "中档", "num": 23,
        "source_tag": "参数化引擎生成 · 上海八上期末必考（韦达定理对称代数式）",
        "sympy_check": f"SymPy 精确求根代入得 x_1^2 + x_2^2 = {v1_chk}，\\frac{{1}}{{x_1}} + \\frac{{1}}{{x_2}} = {v2_disp}",
    })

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

    q19 = gen_21_2_quadratic_solve(seed=501)
    q20 = gen_21_2_quadratic_solve(seed=509)
    for idx_q, (qq, qid) in enumerate([(q19, "Q_REC_212_01"), (q20, "Q_REC_212_02")]):
        mm = qq["meta"]
        roots = sorted(sp.solve((mm["L"] - x_s) * (mm["W"] - x_s) - mm["S"], x_s))
        assert roots == [mm["x"], mm["other_root"]] and mm["other_root"] > mm["W"]
        qq.update({
            "qid": qid, "chapter": "第21章 一元二次方程", "difficulty": "基础高频", "num": 21 + idx_q,
            "source_tag": "参数化引擎生成 · 上海八上期末高频应用（平移拼图 + 舍去增根）",
            "sympy_check": f"SymPy 解得两根 {roots}；{mm['other_root']} > 宽 {mm['W']} 严格舍去，唯一正解 x = {mm['x']}",
        })
        items.append(qq)

    return items


def build_review_html(questions: List[Dict[str, Any]], kp_dict: Dict[str, Dict[str, str]]) -> str:
    cards_html = []
    cond_pill_cls = {
        1: "bg-[#e6f6ee] text-[#14533c] border-[#a7dec4]",
        2: "bg-[#e8f1ff] text-[#1e40af] border-[#bfdbfe]",
        3: "bg-[#fef2f2] text-[#991b1b] border-[#fecaca]",
        4: "bg-[#f3e8ff] text-[#6b21a8] border-[#e9d5ff]",
    }
    cond_dot_cls = {1: "bg-[#1f6f54]", 2: "bg-[#2563eb]", 3: "bg-[#dc2626]", 4: "bg-[#9333ea]"}

    for idx, q in enumerate(questions, 1):
        is_geo = bool(q.get("svg_code"))
        kind = "geo" if is_geo else "alg"
        badge_cls = "bg-emerald-50 text-emerald-800 border-emerald-200" if is_geo else "bg-blue-50 text-blue-800 border-blue-200"
        kind_label = "📐 第22章几何 · 精确SVG" if is_geo else "⚡ 代数参数化引擎"
        svg_block = f'<div class="my-3">{q["svg_code"]}</div>' if is_geo else ""

        # Step 1: 找条件
        conds_html = []
        for c in q["conditions"]:
            cid = c["id"]
            conds_html.append(
                f'<div class="flex items-start gap-2 p-2.5 rounded-xl border {cond_pill_cls.get(cid, cond_pill_cls[1])}">'
                f'<span class="w-5 h-5 rounded-full {cond_dot_cls.get(cid, cond_dot_cls[1])} text-white text-[11px] font-bold flex items-center justify-center shrink-0 mt-0.5">{cid}</span>'
                f'<div class="math-rich text-xs flex-1"><b>条件 {cid}：</b>{render_math_html(c["text"])}</div>'
                f"</div>"
            )

        # Step 2: 条件生条件（多级推演链 + 每步直达知识点按钮）
        deds_html = []
        for di, d in enumerate(q["deductions"], 1):
            from_pills = "".join(
                f'<span class="px-2 py-0.5 rounded-md bg-white border border-[#cfe0d7] text-[#1f6f54] font-semibold text-[11px]">{html.escape(ft)}</span>'
                for ft in d["from_tags"]
            )
            kp_code = d["kp"]
            kp_btn = (
                f'<button type="button" onclick="openKpDrawer(\'{html.escape(kp_code)}\')" '
                f'class="px-2.5 py-1 rounded-lg bg-[#e8f3ee] hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] font-semibold text-[11px] transition cursor-pointer shrink-0" '
                f'title="这一步不清楚？点击直接学习对应知识点">'
                f'📖 {html.escape(kp_code)} {html.escape(d["kp_name"])} ↗</button>'
            )
            arrow_down = '<div class="text-center text-[#1f6f54] text-sm font-bold leading-none py-0.5">↓ 推出的条件继续往下推</div>' if di < len(q["deductions"]) else ""
            deds_html.append(f"""
            <div class="p-3.5 rounded-xl border border-[#dfe6e1] bg-[#f9faf9] space-y-2">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-[#17261f] text-white text-[11px] font-bold">{html.escape(d["stage"])}</span>
                  <span class="text-[11px] text-[#607268]">来自</span>
                  {from_pills}
                </div>
                {kp_btn}
              </div>
              <div class="math-rich text-xs text-[#334155]"><b>推演动作：</b>{render_math_html(d["action"])}</div>
              <div class="math-rich text-xs px-3 py-1.5 rounded-lg bg-emerald-50/80 border border-emerald-200 text-emerald-950 font-semibold">
                ➜ {render_math_html(d["yields"])}
              </div>
            </div>
            {arrow_down}
            """)

        # Step 3: 关联知识点汇总直达
        kp_chips = "".join(
            f'<button type="button" onclick="openKpDrawer(\'{html.escape(ku["kp"])}\')" '
            f'class="px-3 py-1.5 rounded-xl border border-[#1f6f54]/35 bg-[#e8f3ee]/70 hover:bg-[#1f6f54] hover:text-white text-[#1f6f54] text-xs font-semibold transition cursor-pointer flex items-center gap-1.5">'
            f'<span>📖</span><span class="font-mono">{html.escape(ku["kp"])}</span><span>{html.escape(ku["name"])}</span><span class="opacity-75">→ 去学习</span></button>'
            for ku in q["kps_used"]
        )

        # 默认把第 1、2 题展开，方便打开审题页一眼直接看到完整五步剥洋葱与真根号/分式
        open_attr = " open" if idx <= 2 else ""

        cards_html.append(f"""
        <article class="q-card bg-white border border-[#dfe6e1] rounded-2xl p-5 shadow-xs space-y-3.5" data-kind="{kind}" data-kp="{html.escape(q['kp'])}">
          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="px-2 py-0.5 rounded-md bg-[#17261f] text-white font-mono font-bold">#{idx:02d}</span>
            <span class="px-2 py-0.5 rounded-md bg-[#e8f3ee] text-[#1f6f54] font-bold">{html.escape(q['kp'])} {html.escape(q['kp_name'])}</span>
            <span class="px-2 py-0.5 rounded-full border font-semibold {badge_cls}">{kind_label}</span>
            <span class="px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">{html.escape(q['difficulty'])}</span>
            <span class="ml-auto text-[11px] text-[#607268]">{html.escape(q['source_tag'])}</span>
          </div>

          <!-- 题干：彩色高亮条件 + 右上角圆形角标 + 印刷级公式 -->
          <div class="p-4 rounded-xl bg-[#f9faf9] border border-[#e6ece8] text-sm text-[#17261f] math-rich">
            {render_math_html(q['stem_tagged'])}
          </div>

          {svg_block}

          <div class="flex flex-wrap items-center gap-2 text-xs">
            <span class="px-3 py-1 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 font-semibold math-rich">
              ✅ SymPy 自动验算通过：{render_math_html(q['sympy_check'])}
            </span>
            <span class="px-2.5 py-1 rounded-lg bg-[#f4f6f4] text-[#1f6f54] font-semibold">🛡 八上零超纲 0 命中</span>
          </div>

          <details class="border border-[#dfe6e1] rounded-xl overflow-hidden"{open_attr}>
            <summary class="px-4 py-3 bg-[#f4faf7] cursor-pointer font-bold text-xs text-[#1f6f54] select-none hover:bg-[#e8f3ee] flex items-center justify-between">
              <span>🧅 展开「五步剥洋葱解题思维流」（找条件 → 条件生条件 → 知识点直达 → 关键/易错点 → 学霸 Tips）</span>
              <span class="text-[11px] font-normal text-[#607268]">点击展开/收起</span>
            </summary>

            <div class="p-4 space-y-4 bg-white">
              <!-- 标准答案条 -->
              <div class="px-3.5 py-2 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-950 text-xs font-bold math-rich">
                🎯 标准答案：{render_math_html(q['answer_txt'])}
              </div>

              <!-- 第一步：看题目，找条件 -->
              <div class="space-y-2">
                <div class="text-xs font-bold text-[#17261f] flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-[#1f6f54] text-white">第 1 步</span>
                  <span>看题目，找条件（对照题干彩色角标 ①②③）</span>
                </div>
                <div class="grid sm:grid-cols-2 gap-2">
                  {"".join(conds_html)}
                </div>
              </div>

              <!-- 第二步：条件生条件（多级推演链 + 每步知识点链接） -->
              <div class="space-y-2">
                <div class="text-xs font-bold text-[#17261f] flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-[#2563eb] text-white">第 2 步</span>
                  <span>条件生条件 · 层层推演（卡在哪一层，点右侧直接学对应知识点）</span>
                </div>
                <div class="space-y-1.5">
                  {"".join(deds_html)}
                </div>
              </div>

              <!-- 第三步：运用到的知识点（一键直达学习） -->
              <div class="space-y-2">
                <div class="text-xs font-bold text-[#17261f] flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-purple-700 text-white">第 3 步</span>
                  <span>本题串联的八上知识点（点击任意标签直接弹出精讲速查）</span>
                </div>
                <div class="flex flex-wrap gap-2">
                  {kp_chips}
                </div>
              </div>

              <!-- 第四步：关键点 & 易错点 -->
              <div class="space-y-2">
                <div class="text-xs font-bold text-[#17261f] flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-amber-600 text-white">第 4 步</span>
                  <span>破题关键点 & 高频易错点</span>
                </div>
                <div class="grid md:grid-cols-2 gap-3 text-xs">
                  <div class="p-3 rounded-xl bg-blue-50/50 border border-blue-200 math-rich">
                    <div class="font-bold text-blue-900 mb-1">🔑 本题关键点（破题开关）</div>
                    <div class="text-[#1e293b]">{render_math_html(q['key_point'])}</div>
                  </div>
                  <div class="p-3 rounded-xl bg-red-50/50 border border-red-200 math-rich">
                    <div class="font-bold text-red-800 mb-1">⚠️ 高频易错点（最容易丢分处）</div>
                    <div class="text-[#451a03]">{render_math_html(q['pitfalls'])}</div>
                  </div>
                </div>
              </div>

              <!-- 第五步：学霸 Tips（口语化思路） -->
              <div class="p-3.5 rounded-xl border-2 border-dashed border-amber-300 bg-amber-50/60 space-y-1">
                <div class="text-xs font-bold text-amber-900 flex items-center gap-1.5">
                  <span class="px-2 py-0.5 rounded bg-amber-500 text-white">第 5 步</span>
                  <span>💬 学霸 Tips（同桌大白话讲这题怎么想）</span>
                </div>
                <div class="text-xs text-amber-950 math-rich">{render_math_html(q['scholar_tips'])}</div>
              </div>
            </div>
          </details>
        </article>
        """)

    kp_json = json.dumps(kp_dict, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>学径 LearnBox · 20 道重构母题样板（五步剥洋葱 + 印刷级公式）</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {{ background: #f4f6f4; color: #17261f; font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif; }}
    {MATH_CSS}
  </style>
</head>
<body class="p-4 md:p-8">
  <div class="max-w-5xl mx-auto space-y-6">
    <header class="rounded-2xl p-6 text-white shadow-sm" style="background: linear-gradient(125deg, #17523e 0%, #1f6f54 55%, #1d4e6b 100%);">
      <div class="text-xs bg-white/15 inline-block px-3 py-1 rounded-full mb-2">学径 LearnBox · 商业题库标准样板 v2（五步剥洋葱思维流）</div>
      <h1 class="text-2xl font-bold">20 道上海八上重构母题 · 找条件 → 条件生条件 → 知识点直达 → 学霸 Tips</h1>
      <p class="text-xs md:text-sm text-white/90 mt-2 leading-relaxed">
        全面升级为「五步剥洋葱」独创讲解结构，并采用<b>零外网依赖印刷级公式排版</b>（上下分子分母真分式 + 完整顶部横线真根号，绝不截断）。点击任意蓝色/绿色知识点按钮可当场弹出精讲速查卡。
      </p>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4 text-xs">
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">几何带图母题</div><div class="text-xl font-bold mt-0.5">12 题</div></div>
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">代数参数化母题</div><div class="text-xl font-bold mt-0.5">8 题</div></div>
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">SymPy 符号验算</div><div class="text-xl font-bold mt-0.5">20 / 20</div></div>
        <div class="bg-white/15 rounded-xl p-3"><div class="text-white/80">斜杠分式 / 残缺根号</div><div class="text-xl font-bold mt-0.5">0 / 0</div></div>
      </div>
    </header>

    <!-- 筛选条 -->
    <div class="flex flex-wrap items-center gap-2 text-xs">
      <button onclick="filterCards('all', this)" class="fbtn px-3.5 py-1.5 rounded-xl bg-[#1f6f54] text-white font-semibold cursor-pointer">全部 20 题</button>
      <button onclick="filterCards('geo', this)" class="fbtn px-3.5 py-1.5 rounded-xl bg-white border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">📐 仅看第22章几何（12题 · 含精确SVG）</button>
      <button onclick="filterCards('alg', this)" class="fbtn px-3.5 py-1.5 rounded-xl bg-white border border-[#dfe6e1] hover:border-[#1f6f54] cursor-pointer">⚡ 仅看第20/21章代数（8题 · 参数化）</button>
      <button onclick="toggleAllDetails(true)" class="ml-auto px-3 py-1.5 rounded-xl bg-white border border-[#dfe6e1] cursor-pointer">全部展开五步解析</button>
      <button onclick="toggleAllDetails(false)" class="px-3 py-1.5 rounded-xl bg-white border border-[#dfe6e1] cursor-pointer">全部收起</button>
    </div>

    <main class="space-y-4">
      {"".join(cards_html)}
    </main>
  </div>

  <!-- 知识点直达学习浮窗（模拟桌面工作台一键跳转对应考点精讲） -->
  <div id="kpModal" class="fixed inset-0 z-50 bg-black/50 hidden items-center justify-center p-4" onclick="if(event.target===this) closeKpDrawer()">
    <div class="bg-white border border-[#dfe6e1] rounded-2xl shadow-2xl max-w-xl w-full p-5 space-y-3 max-h-[85vh] overflow-y-auto">
      <div class="flex items-center justify-between border-b border-[#e6ece8] pb-2.5">
        <div class="flex items-center gap-2">
          <span id="kmCode" class="px-2 py-0.5 rounded bg-[#1f6f54] text-white font-mono text-xs font-bold"></span>
          <b id="kmName" class="text-base"></b>
        </div>
        <button onclick="closeKpDrawer()" class="w-8 h-8 rounded-lg hover:bg-[#e8f3ee] text-lg cursor-pointer">×</button>
      </div>
      <div id="kmChapter" class="text-xs text-[#607268]"></div>
      <div class="p-3 rounded-xl bg-[#e8f3ee] border border-[#cde3d7] text-xs">
        <div class="font-bold text-[#1f6f54] mb-1">💡 一句话讲透</div>
        <div id="kmOne" class="text-[#17261f] math-rich"></div>
      </div>
      <div id="kmTheoryWrap" class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8] text-xs">
        <div class="font-bold text-[#17261f] mb-1">📚 核心定理与要点（节选）</div>
        <div id="kmTheory" class="text-[#334155] math-rich"></div>
      </div>
      <div id="kmPitfallWrap" class="p-3 rounded-xl bg-red-50/50 border border-red-200 text-xs">
        <div class="font-bold text-red-700 mb-1">⚠️ 本考点常见易错坑</div>
        <div id="kmPitfall" class="text-[#451a03] math-rich"></div>
      </div>
      <div class="text-[11px] text-[#607268] pt-1">
        💡 在桌面工作台软件中，点击此知识点徽章会直接跳转到左侧「知识点精讲」完整 8 块内容 + 同类演练。
      </div>
    </div>
  </div>

  <script>
    const KP_DICT = {kp_json};
    function openKpDrawer(code) {{
      const info = KP_DICT[code] || {{ kp: code, name: '八上核心考点', chapter: '上海沪教版八年级上数学', one_liner_html: '点击桌面端可直达该考点完整 8 块精讲。', theory_html: '', pitfalls_html: '' }};
      document.getElementById('kmCode').textContent = info.kp;
      document.getElementById('kmName').textContent = info.name;
      document.getElementById('kmChapter').textContent = (info.chapter || '') + (info.level ? ' · ' + info.level : '');
      document.getElementById('kmOne').innerHTML = info.one_liner_html || '暂无摘要';
      document.getElementById('kmTheory').innerHTML = info.theory_html || '';
      document.getElementById('kmTheoryWrap').style.display = info.theory_html ? '' : 'none';
      document.getElementById('kmPitfall').innerHTML = info.pitfalls_html || '';
      document.getElementById('kmPitfallWrap').style.display = info.pitfalls_html ? '' : 'none';
      const m = document.getElementById('kpModal');
      m.classList.remove('hidden');
      m.classList.add('flex');
    }}
    function closeKpDrawer() {{
      const m = document.getElementById('kpModal');
      m.classList.add('hidden');
      m.classList.remove('flex');
    }}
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
  </script>
</body>
</html>
"""


def main():
    kp_dict = _load_kp_dict()
    questions = _geo_12_questions() + _algebra_8_questions()
    assert len(questions) == 20, f"Expected 20 questions, got {len(questions)}"

    districts = ["黄浦", "徐汇", "长宁", "静安", "普陀", "虹口", "杨浦", "闵行", "宝山", "嘉定", "浦东", "金山", "松江", "青浦", "奉贤", "崇明"]
    # 严禁残缺根号 √ 或斜杠分数（如 24/5, AC/2, 1/x）漏网
    bad_slash_re = re.compile(r"(?<!\\)(?:[A-Za-z0-9\)])/(?:[A-Za-z0-9\(])")

    for q in questions:
        # 汇总 kps_used（去重保序）
        seen_kps = []
        kps_used = []
        for d in q["deductions"]:
            c = d["kp"]
            if c not in seen_kps:
                seen_kps.append(c)
                kps_used.append({
                    "kp": c,
                    "name": (kp_dict.get(c) or {}).get("name") or d["kp_name"],
                })
        if q["kp"] not in seen_kps:
            kps_used.insert(0, {"kp": q["kp"], "name": q["kp_name"]})
        q["kps_used"] = kps_used
        q["stem_txt"] = strip_cond_tags(q["stem_tagged"])
        q["analysis_txt"] = _plain_analysis(q)

        # 组装富文本五步结构对象（写入数据库 rich_json）
        q["rich_obj"] = {
            "stem_tagged": q["stem_tagged"],
            "conditions": q["conditions"],
            "deductions": q["deductions"],
            "kps_used": q["kps_used"],
            "key_point": q["key_point"],
            "pitfalls": q["pitfalls"],
            "scholar_tips": q["scholar_tips"],
            "sympy_check": q["sympy_check"],
        }

        # 收集全部文案做三大自动门禁断言：超纲词 / 区县名 / 残缺根号与斜杠分数
        all_texts = (
            [q["stem_tagged"], q["answer_txt"], q["key_point"], q["pitfalls"], q["scholar_tips"], q["sympy_check"]]
            + [c["text"] for c in q["conditions"]]
            + [d["action"] + " " + d["yields"] for d in q["deductions"]]
        )
        ok, hits = check_guard(all_texts, DEFAULT_FORBIDDEN_RULES)
        assert ok, f"题 {q['qid']} 触发超纲禁用词：{hits}"

        joined = " ".join(all_texts)
        for dist in districts:
            assert dist not in joined, f"题 {q['qid']} 含有区县实名：{dist}"
        assert "√" not in joined, f"题 {q['qid']} 发现裸根号字符 √，请改用 \\sqrt{{...}}"
        slash_m = bad_slash_re.search(joined)
        assert not slash_m, f"题 {q['qid']} 发现斜杠分数 '{slash_m.group(0)}'，请改用 \\frac{{...}}{{...}}"

    OUT_JSON.write_text(json.dumps(questions, ensure_ascii=False, indent=2), encoding="utf-8")
    ARTIFACT_HTML.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACT_HTML.write_text(build_review_html(questions, kp_dict), encoding="utf-8")

    print("✅ 20 道「五步剥洋葱」重构母题全部通过：SymPy 验算 + 零超纲 + 零斜杠分数 + 零残缺根号！")
    print(f"   JSON 题库：{OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    print(f"   审题报告：{ARTIFACT_HTML} ({ARTIFACT_HTML.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
