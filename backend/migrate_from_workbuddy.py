# -*- coding: utf-8 -*-
r"""一次性只读迁移脚本：从 D:\Workbuddy\2026-11-30-16-49-46 读取八上数学资产写入 D:\LearnBox-Web\data\learnbox.db。

严格只读原目录，不写入、不删除原目录任何文件！
用法：D:\LearnBox-Web\.venv\Scripts\python.exe D:\LearnBox-Web\backend\migrate_from_workbuddy.py
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from config import SOURCE_WORKBUDDY_DIR
from db import db_session, init_db, now_iso

_PUA_MAP = {
    "\uf02b": "+", "\uf02d": "−", "\uf03d": "=", "\uf028": "(", "\uf029": ")",
    "\uf0a3": "≤", "\uf0b3": "≥", "\uf0b7": "·", "\uf0b4": "×", "\uf0b1": "±",
    "\uf0b0": "°", "\uf0d6": "√", "\uf0b9": "≠", "\uf0ba": "≡", "\uf0d0": "∠",
    "\uf0c6": "△", "\uf0de": "⇒", "\uf0db": "⇔", "\uf0ce": "∈",
}


def clean_pua(s: str) -> str:
    out = []
    for ch in str(s or ""):
        o = ord(ch)
        if 0xE000 <= o <= 0xF8FF:
            out.append(_PUA_MAP.get(ch, ""))
        else:
            out.append(ch)
    return "".join(out)


def qid_of(exam: str, num) -> str:
    return "q" + hashlib.md5(f"{exam}|{num}".encode("utf-8")).hexdigest()[:8]


def parse_fill_blocks(raw: str) -> dict:
    """将 kp_fill_math 中的【一句话】【理论与公式】【公式速记】【易错点】等拆成结构化字段。"""
    text = clean_pua(raw or "")
    mapping = {
        "一句话": "one_liner",
        "理论与公式": "theory",
        "公式速记": "formulas",
        "易错点": "pitfalls",
        "考几次": "exam_freq",
        "出题人怎么出": "ask_style",
    }
    res = {v: "" for v in mapping.values()}
    pattern = re.compile(r"【([^】]+)】")
    matches = list(pattern.finditer(text))
    for idx, m in enumerate(matches):
        head = m.group(1).strip()
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        for k, field in mapping.items():
            if k in head:
                res[field] = body
                break
    return res


def migrate():
    if not SOURCE_WORKBUDDY_DIR.exists():
        raise FileNotFoundError(f"找不到原 WorkBuddy 目录：{SOURCE_WORKBUDDY_DIR}")

    init_db()
    math_dir = SOURCE_WORKBUDDY_DIR / "八上数学考点分析"
    mis_dir = SOURCE_WORKBUDDY_DIR / "错题本"
    cache_dir = mis_dir / "题图缓存"

    # 只读导入原项目 Python 模块中的结构化文案与 SVG 图解
    sys.path.insert(0, str(math_dir))
    import kp_fill_math as kf  # type: ignore
    import kp_strategy_math as ks  # type: ignore
    import kp_taxonomy as kt  # type: ignore
    import yazhou_models as ym  # type: ignore
    import yazhou_solutions as ys  # type: ignore
    import viz_data as vd  # type: ignore

    hf_list = json.loads((math_dir / "highfreq_math.json").read_text(encoding="utf-8"))
    hf_by_kp = {r["kp"]: r for r in hf_list}

    # 章节名称兜底表（针对 FILL 里有但 highfreq 统计不到的少量考点）
    chap_default = {
        "19": "第19章 实数",
        "20": "第20章 二次根式",
        "21": "第21章 一元二次方程",
        "22": "第22章 直角三角形与几何证明",
    }

    with db_session() as conn:
        # 1. 迁移知识点（合并 highfreq_math + kp_fill_math 41 个完整精讲 + kp_strategy_math）
        all_kps = []
        seen = set()
        for r in hf_list:
            all_kps.append(r["kp"])
            seen.add(r["kp"])
        for kp in sorted(kf.FILL.keys()):
            if kp not in seen:
                all_kps.append(kp)
                seen.add(kp)

        kp_count = 0
        for idx, kp in enumerate(all_kps):
            hf = hf_by_kp.get(kp) or {}
            covers = int(hf.get("covers") or 0)
            q_cnt = int(hf.get("n") or 0)
            level = "必考" if covers >= 35 else ("高频" if covers >= 20 else ("中频" if covers >= 10 else "基础"))
            prefix = kp.split(".")[0]
            tax = kt.KP_BY_ID.get(kp)
            tax_chap = tax[0] if isinstance(tax, (tuple, list)) and len(tax) >= 2 else (tax.get("chapter") if isinstance(tax, dict) else "")
            tax_name = tax[1] if isinstance(tax, (tuple, list)) and len(tax) >= 2 else (tax.get("name") if isinstance(tax, dict) else "")
            chapter = hf.get("chapter") or tax_chap or chap_default.get(prefix, "跨册/综合")
            name = hf.get("name") or tax_name or kp
            raw_fill = kf.FILL.get(kp) or ""
            blocks = parse_fill_blocks(raw_fill)
            strat = ks.STRATEGY.get(kp)
            solve_order = clean_pua(strat[0]) if isinstance(strat, (tuple, list)) and len(strat) > 0 else ""
            mindset = clean_pua(strat[1]) if isinstance(strat, (tuple, list)) and len(strat) > 1 else ""

            conn.execute(
                """INSERT INTO knowledge_points
                (curriculum_key, subject, kp, chapter, name, covers, q_count, level,
                 one_liner, theory, formulas, pitfalls, exam_freq, ask_style, solve_order, mindset, raw_fill, sort_order)
                VALUES ('sh-hujiao-8a', '数学', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(curriculum_key, subject, kp) DO UPDATE SET
                  chapter=excluded.chapter, name=excluded.name, covers=excluded.covers, q_count=excluded.q_count,
                  level=excluded.level, one_liner=excluded.one_liner, theory=excluded.theory,
                  formulas=excluded.formulas, pitfalls=excluded.pitfalls, exam_freq=excluded.exam_freq,
                  ask_style=excluded.ask_style, solve_order=excluded.solve_order, mindset=excluded.mindset,
                  raw_fill=excluded.raw_fill, sort_order=excluded.sort_order""",
                (
                    kp, chapter, name, covers, q_cnt, level,
                    blocks["one_liner"], blocks["theory"], blocks["formulas"], blocks["pitfalls"],
                    blocks["exam_freq"], blocks["ask_style"], solve_order, mindset, clean_pua(raw_fill), idx,
                ),
            )
            kp_count += 1

        # 2. 迁移 1752 道历年真题
        pos_data = json.loads((math_dir / "position_questions.json").read_text(encoding="utf-8"))
        q_ans = {}
        qfile = math_dir / "questions.json"
        if qfile.exists():
            for ex in json.loads(qfile.read_text(encoding="utf-8")):
                for q in ex.get("questions") or []:
                    if q.get("answer"):
                        q_ans[(ex["key"], q["num"])] = clean_pua(q["answer"])

        q_total = 0
        for items in pos_data.values():
            for x in items:
                qid = qid_of(x["exam"], x["num"])
                raw_imgs = x.get("images") or []
                q_imgs = []
                sol_imgs = []
                # 优先复用已有切好的纯题图与解析图（题图缓存）
                q_cache_file = cache_dir / f"{qid}.jpg"
                sol_cache_file = cache_dir / f"{qid}_sol.jpg"
                sol_b_file = cache_dir / f"{qid}_b_sol.jpg"
                if q_cache_file.exists():
                    q_imgs.append(f"/api/media/source/错题本/题图缓存/{qid}.jpg")
                    # 多图后缀 _2
                    q_cache_2 = cache_dir / f"{qid}_2.jpg"
                    if q_cache_2.exists():
                        q_imgs.append(f"/api/media/source/错题本/题图缓存/{qid}_2.jpg")
                else:
                    for im in raw_imgs:
                        if not re.search(r"_b\.[a-z]+$", im):
                            q_imgs.append(f"/api/media/source/八上数学考点分析/{im}")
                    if not q_imgs and raw_imgs:
                        q_imgs.append(f"/api/media/source/八上数学考点分析/{raw_imgs[0]}")

                if sol_cache_file.exists():
                    sol_imgs.append(f"/api/media/source/错题本/题图缓存/{qid}_sol.jpg")
                if sol_b_file.exists():
                    sol_imgs.append(f"/api/media/source/错题本/题图缓存/{qid}_b_sol.jpg")
                if not sol_imgs:
                    for im in raw_imgs:
                        if re.search(r"_b\.[a-z]+$", im):
                            sol_imgs.append(f"/api/media/source/八上数学考点分析/{im}")

                conn.execute(
                    """INSERT INTO questions
                    (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
                     stem_txt, analysis_txt, answer_txt, q_images_json, sol_images_json, raw_images_json)
                    VALUES (?, 'sh-hujiao-8a', '数学', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(qid) DO UPDATE SET
                      kp=excluded.kp, kp_name=excluded.kp_name, year=excluded.year,
                      q_images_json=excluded.q_images_json, sol_images_json=excluded.sol_images_json,
                      raw_images_json=excluded.raw_images_json""",
                    (
                        qid,
                        str(x.get("kp") or ""),
                        clean_pua(x.get("kp_name") or ""),
                        str(x.get("year") or ""),
                        clean_pua(x.get("exam") or ""),
                        clean_pua(x.get("section") or ""),
                        str(x.get("pos") or ""),
                        int(x.get("num") or 0),
                        clean_pua(x.get("stem_txt") or ""),
                        clean_pua(x.get("analysis") or ""),
                        q_ans.get((x["exam"], x["num"]), ""),
                        json.dumps(q_imgs, ensure_ascii=False),
                        json.dumps(sol_imgs, ensure_ascii=False),
                        json.dumps(raw_imgs, ensure_ascii=False),
                    ),
                )
                q_total += 1

        # 3. 迁移 17 个压轴模型 + 51 道零超纲真题详解 + 7 个 SVG 分步图解
        ex4 = json.loads((math_dir / "yazhou_examples4.json").read_text(encoding="utf-8"))
        m_total = 0
        for idx, code in enumerate(ym.ORDER):
            md = ym.MODELS.get(code) or {}
            viz = vd.VIZ.get(code)
            raw_exs = ex4.get(code) or []
            clean_exs = []
            for e in raw_exs:
                imgs = [f"/api/media/source/八上数学考点分析/{im}" for im in (e.get("images") or [])]
                if e.get("img") and not imgs:
                    imgs = [f"/api/media/source/八上数学考点分析/{e['img']}"]
                clean_exs.append({
                    "exam": clean_pua(e.get("exam") or ""),
                    "year": str(e.get("year") or ""),
                    "num": e.get("num") or "",
                    "sec": clean_pua(e.get("sec") or ""),
                    "images": imgs,
                })
            sol_raw = ys.SOL.get(code) or {}
            conn.execute(
                """INSERT INTO yazhou_models
                (code, curriculum_key, subject, sort_order, name, grp, see, cond, infer, chain,
                 like_txt, tip, start_txt, viz_json, examples_json, solutions_json)
                VALUES (?, 'sh-hujiao-8a', '数学', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                  sort_order=excluded.sort_order, name=excluded.name, grp=excluded.grp,
                  see=excluded.see, cond=excluded.cond, infer=excluded.infer, chain=excluded.chain,
                  like_txt=excluded.like_txt, tip=excluded.tip, start_txt=excluded.start_txt,
                  viz_json=excluded.viz_json, examples_json=excluded.examples_json,
                  solutions_json=excluded.solutions_json""",
                (
                    code, idx, clean_pua(md.get("name")), clean_pua(md.get("group")),
                    clean_pua(md.get("see")), clean_pua(md.get("cond")), clean_pua(md.get("infer")),
                    clean_pua(md.get("chain")), clean_pua(md.get("like")), clean_pua(md.get("tip")),
                    clean_pua(md.get("start")),
                    json.dumps(viz, ensure_ascii=False) if viz else None,
                    json.dumps(clean_exs, ensure_ascii=False),
                    json.dumps(sol_raw, ensure_ascii=False),
                ),
            )
            m_total += 1

        # 4. 迁移 11 张真实错题卡与 2 场考试（绑定到大宝八上学生 id）
        stu = conn.execute("SELECT id FROM students WHERE curriculum_key='sh-hujiao-8a' LIMIT 1").fetchone()
        stu_id = stu["id"]
        m_data = json.loads((mis_dir / "mistakes.json").read_text(encoding="utf-8"))
        for ex in m_data.get("exams") or []:
            conn.execute(
                """INSERT INTO exams (id, student_id, subject, date, title, source, note, created_at)
                VALUES (?, ?, '数学', ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET title=excluded.title, note=excluded.note""",
                (
                    ex["id"], stu_id, ex.get("date") or "", ex.get("title") or ex["id"],
                    ex.get("source") or "迁移导入", ex.get("note") or "", now_iso(),
                ),
            )

        mis_total = 0
        for m in m_data.get("mistakes") or []:
            img_rel = m.get("img") or ""
            img_url = f"/api/media/source/错题本/{img_rel}" if img_rel else ""
            conn.execute(
                """INSERT INTO mistakes
                (id, student_id, exam_id, subject, qno, kp, kaofa, kaofa_kw_json, img_url,
                 same_method_json, student_ans, correct_ans, wrong_txt, why_txt, fix_txt,
                 steps_json, teach, guard_passed, guard_hits_json, created_at)
                VALUES (?, ?, ?, '数学', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, '[]', ?)
                ON CONFLICT(id) DO UPDATE SET
                  qno=excluded.qno, kp=excluded.kp, kaofa=excluded.kaofa, img_url=excluded.img_url,
                  same_method_json=excluded.same_method_json, wrong_txt=excluded.wrong_txt,
                  why_txt=excluded.why_txt, fix_txt=excluded.fix_txt, steps_json=excluded.steps_json,
                  teach=excluded.teach""",
                (
                    m["id"], stu_id, m.get("exam") or "", m.get("qno") or "", m.get("kp") or "",
                    m.get("kaofa") or "", json.dumps(m.get("kaofa_kw") or [], ensure_ascii=False),
                    img_url, json.dumps(m.get("same_method") or [], ensure_ascii=False),
                    m.get("student") or "", m.get("correct") or "", m.get("wrong") or "",
                    m.get("why") or "", m.get("fix") or "",
                    json.dumps(m.get("steps") or [], ensure_ascii=False),
                    1 if m.get("teach") else 0,
                    m.get("created") or now_iso()[:10],
                ),
            )
            mis_total += 1

    print(
        f"MIGRATE OK: knowledge_points={kp_count}, questions={q_total}, "
        f"yazhou_models={m_total}, mistakes={mis_total}"
    )


if __name__ == "__main__":
    migrate()
