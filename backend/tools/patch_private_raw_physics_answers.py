# -*- coding: utf-8 -*-
"""原地无损升级本机物理私人原卷库（private_raw_sh_8a_physics.db）的答案与分步解析：
去掉 analysis_txt 中重复的原题题干，补齐干净的【答案】与【解析】，不重切任何原卷图片！
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from jingpin_sol_parser import extract_qnums_from_stem, format_group_solution, parse_solution_pdf

DB_PATH = Path(r"D:\LearnBox-Web\dist_desktop\LearnBox\user_data\private_raw_sh_8a_physics.db")
RAW_DIR = Path(r"D:\BaiduNetdiskDownload\8上历年期末真题")


def _clean_exam_key(s: str) -> str:
    s = re.sub(r"上海市?", "", s)
    s = re.sub(r"(20\d{2}[-－—]20\d{2}|20\d{2}|八年级|初二|上学期|第一学期|期末|物理|试题|试卷|练习题|质量调研|学科|1月|原卷版|解析版|精品解析)", "", s)
    return re.sub(r"[\s_\-－—（）()：:]+", "", s)


def main() -> None:
    sol_pdfs = [p for p in RAW_DIR.rglob("*.pdf") if "物理" in p.name and ("解析版" in p.name or "答案" in p.name)]
    parsed_by_key = {}
    for p in sol_pdfs:
        k = _clean_exam_key(p.stem)
        if k and k not in parsed_by_key:
            parsed_by_key[k] = (p.name, parse_solution_pdf(p))

    conn = sqlite3.connect(str(DB_PATH))
    rows = conn.execute("SELECT qid, exam, num, stem_txt, answer_txt, analysis_txt FROM raw_questions").fetchall()
    updated = 0
    cleaned_inline = 0

    for qid, exam, num, stem_txt, old_ans, old_ana in rows:
        ek = _clean_exam_key(exam or "")
        sol_data = None
        if ek in parsed_by_key:
            sol_data = parsed_by_key[ek][1]
        else:
            # 模糊子串匹配区县/校名
            for pk, (_, sd) in parsed_by_key.items():
                if ek and pk and (ek in pk or pk in ek):
                    sol_data = sd
                    break

        new_ans, new_ana = old_ans or "", old_ana or ""
        if sol_data:
            qnums = [num] if num else extract_qnums_from_stem(stem_txt or "")
            a, e = format_group_solution(qnums, sol_data, is_writing=False)
            if a or e:
                new_ans = a or new_ans
                new_ana = e or new_ana
                updated += 1

        # 如果依然带有【答案】/【解析】混合着前置重复题干，直接剥离前置题干！
        if "【答案】" in new_ana:
            m = re.search(r"【答案】([\s\S]*?)(?:【解析】([\s\S]*))?$", new_ana)
            if m:
                a2 = re.sub(r"\s+", " ", m.group(1)).strip()
                e2 = (m.group(2) or "").strip()
                if a2 and not new_ans:
                    new_ans = a2[:500]
                if e2:
                    new_ana = e2[:1800]
                    cleaned_inline += 1

        conn.execute(
            "UPDATE raw_questions SET answer_txt=?, analysis_txt=? WHERE qid=?",
            (new_ans, new_ana, qid),
        )

    conn.commit()
    tot = len(rows)
    has_ans = conn.execute("SELECT COUNT(*) FROM raw_questions WHERE answer_txt != '' OR analysis_txt LIKE '%解析%' OR analysis_txt LIKE '%详解%'").fetchone()[0]
    conn.close()
    print(f"[OK] 物理私人原卷库答案升级完成：{tot} 题中匹配解析版更新 {updated} 题、剥离重复题干 {cleaned_inline} 题，总有效答案解析 {has_ans}/{tot} ({has_ans*100//max(1,tot)}%)")


if __name__ == "__main__":
    main()
