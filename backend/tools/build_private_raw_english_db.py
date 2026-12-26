# -*- coding: utf-8 -*-
"""构建本机私人历年上海八上英语原卷加练索引库（user_data/private_raw_sh_8a_english.db）。

严格隔离原则（与数学 1,325 题、物理 409 题、化学私人池完全一致）：
1. 仅写入本机 user_data/private_raw_sh_8a_english.db 及 user_data/private_raw_eng_imgs/，
   严禁入 Git、严禁入公发 packs/*.db、严禁打进对外安装包；
2. 覆盖用户硬盘上的全部 2025–2026 上海新教材八上英语期末真题（21 套，其中 20 套配完整解析版），
   智能分模式裁切 + 跨页整篇合并 + 完整答案与分步解析配对：
   - 跳过纯听力页（含无题干纯选项听力题）；
   - 独立单题（词性转换、句型转换、中译英、单句语法选择）按题号逐题裁切并配对纯答案+纯解析；
   - 语篇大题（语篇语法、选词填空、情景对话、阅读理解、信息匹配、阅读回答问题、写作）整篇完整裁切；
     若同一语篇跨两页（如延安初级中学信息匹配 #21–#23 与 #24–#25），自动合并为同一张题卡并附两张连续原卷图，
     同时完整配齐全部题号（如 21–25）的标准答案与逐题详解！
3. 自动过滤明确考查九年级超纲语法的校本超前题。
"""
from __future__ import annotations

import collections
import json
import os
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from english_8a_kps import ENGLISH_8A_KPS
from jingpin_sol_parser import extract_qnums_from_stem, format_group_solution, parse_solution_pdf

RAW_DIRS = [
    Path(r"D:\BaiduNetdiskDownload\8上历年期末真题"),
]
USER_DATA_DIR = ROOT / "dist_desktop" / "LearnBox" / "user_data"
OUT_DB = USER_DATA_DIR / "private_raw_sh_8a_english.db"
OUT_IMG_DIR = USER_DATA_DIR / "private_raw_eng_imgs"

BAN_WORDS = [
    "现在完成时", "宾语从句", "被动语态", "过去完成时", "过去将来时",
    "现在完成进行时", "虚拟语气", "定语从句", "倒装句", "独立主格",
]

PASSAGE_SECTION_KWS = [
    ("阅读回答问题", "8.3", ["answer the questions", "回答问题", "根据短文内容回答"]),
    ("信息匹配", "8.2", ["match", "配对", "信息匹配", "choose the proper sentences", "补全短文", "还原句子", "六选五", "五选五"]),
    ("选词填空", "8.1", ["words or phrases in the box", "words in the box", "选词填空", "方框内", "选择最恰当的单词", "complete the following passage with the words"]),
    ("情景对话", "7.3", ["complete the dialogue", "complete the conversation", "补全对话", "情景对话", "对话"]),
    ("阅读理解", "8.2", ["reading comprehension", "read the passage", "阅读理解", "choose the best answer and complete the passage", "完形填空", "cloze"]),
    ("语篇语法", "8.1", ["complete the passage", "语法选择", "语篇语法", "passage", "read the following"]),
    ("期末写作", "9.1", ["writing", "写作", "write at least", "书面表达"]),
]

SINGLE_SECTION_KWS = [
    ("词性转换", "7.5", ["proper forms", "词形", "适当形式", "词性转换"]),
    ("句型转换", "7.1", ["rewrite", "改写句子", "句型转换", "按要求"]),
    ("中译英", "7.4", ["translate", "翻译", "中译英"]),
    ("语法选择", "0.1", ["choose the best answer", "选择最恰当的答案", "单项选择"]),
]


def _norm_key(fn: str) -> str:
    s = os.path.splitext(fn)[0]
    s = re.sub(r"^精品解析[：:]", "", s)
    s = re.sub(r"[（(]\s*(原卷版?|解析版?|答案版?|学生版|教师版|五四制)\s*[）)]", "", s)
    s = re.sub(r"(原卷版?|解析版?|答案版?|学生版|教师版|五四制)", "", s)
    return re.sub(r"[\s_\-－—（）()]+", "", s)


def _clean_exam_name(fn: str) -> Tuple[str, str]:
    s = os.path.splitext(fn)[0]
    s = re.sub(r"^精品解析[：:]", "", s)
    s = re.sub(r"[（(]\s*(原卷版?|解析版?|学生版|教师版|五四制)\s*[）)]", "", s)
    m_yr = re.search(r"(20\d{2})\s*[-－—]\s*(20\d{2})", s)
    yr = m_yr.group(2) if m_yr else "2025"
    s = re.sub(r"20\d{2}[-－—]20\d{2}学年(第一学期|八年级上学期|八年级上)?", "", s)
    s = re.sub(r"20\d{2}学年度?(第一学期)?", "", s)
    s = re.sub(r"(八年级|初二)(上学期|第一学期|上)?(1月)?(英语)?(学科)?(期末|模拟|调研|测试|质量|学习反馈).*", "", s)
    s = s.replace("上海市", "上海").strip(" -_：:")
    return yr, (s[:24] or "上海区校期末")


def _classify_writing_kp(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ["2050", "2055", "2100", "future", "digital", "robot", "smart", "ai", "未来", "数字", "科技"]):
        return "9.1"
    if any(k in low for k in ["team", "teamwork", "unforgettable", "experience", "together", "friend", "合作", "团队", "难忘", "经历"]):
        return "9.2"
    return "9.3"


def _classify_single_kp(sec_type: str, default_kp: str, text: str) -> str:
    low = text.lower()
    if sec_type == "词性转换":
        return "7.5"
    if sec_type == "中译英":
        return "7.4"
    if sec_type == "句型转换":
        if any(k in low for k in ["保持句意", "same meaning", "合并", "combine", "unless", "because of", "so that", "too ... to", "enough"]):
            return "7.2"
        return "7.1"
    if any(k in low for k in ["thank you", "would you mind", "sound like", "take it easy", "my pleasure", "never mind", "why not", "— "]):
        return "7.3"
    if any(k in low for k in ["unless", "if you", "if it", "if he", "if she", "if we", "条件状语"]):
        return "6.1"
    if any(k in low for k in ["because of", "because ", "since ", "原因状语"]):
        return "5.1"
    if any(k in low for k in ["although", "though", "even though", "让步状语"]):
        return "4.1"
    if any(k in low for k in ["to do", "how to", "what to", "let ", "make ", "remind ", "encourage ", "decide ", "不定式", "stop to", "remember to"]):
        return "3.1"
    if any(k in low for k in ["something", "anything", "nothing", "everything", "someone", "anyone", "nobody", "the other", "another", "neither", "不定代词"]):
        return "2.1"
    if any(k in low for k in ["as soon as", "not ... until", "until ", "till "]):
        return "1.2"
    if any(k in low for k in ["while ", "when ", "before ", "after ", "时间状语"]):
        return "1.1"
    return default_kp or "0.1"


def _looks_like_listening_item(txt: str) -> bool:
    """识别无题干的纯选项听力小题（如 '6. A. 120 yuan. B. 230 yuan. C. 350 yuan.'）。"""
    t = txt.strip()
    if re.match(r"^\d{1,2}\s*[\.．]\s*A\s*[\.．]", t):
        return True
    if any(k in t.lower() for k in ["listen to the", "listen and choose", "根据你听到的", "听对话", "听短文"]):
        return True
    return False


def _detect_section(line: str) -> Tuple[str, str, bool] | None:
    s = line.strip()
    if len(s) > 130 or len(s) < 4:
        return None
    low = s.lower()
    looks_like_hdr = bool(
        re.match(r"^(Part\s*[1-4]|[IVX]{1,4}\s*[\.、]|[A-F]\s*[\.、]|[一二三四五六七八九十]+[、\.])", s, re.I)
        or any(k in low for k in ["reading comprehension", "writing", "rewrite the following", "translate the", "complete the sentences with the given words", "complete the dialogue", "answer the questions"])
    )
    if not looks_like_hdr:
        return None
    if any(k in low for k in ["listening", "听力"]):
        return ("LISTENING", "", True)
    if any(k in low for k in ["参考答案", "答案及解析", "writing（示例）"]):
        return ("ANSWER_SHEET", "", True)
    for label, kp, kws in SINGLE_SECTION_KWS:
        if any(k in low for k in kws):
            if label == "语法选择" and any(pk in low for pk in ["passage", "短文", "完形", "reading", "article", "text"]):
                continue
            return (label, kp, False)
    for label, kp, kws in PASSAGE_SECTION_KWS:
        if any(k in low for k in kws):
            return (label, kp, True)
    return None


def _render_crop(page: fitz.Page, y0: float, y1: float, out_path: Path) -> bool:
    pw = page.rect.width
    ph = page.rect.height
    y0 = max(24.0, min(ph - 40.0, y0))
    y1 = max(y0 + 36.0, min(ph - 24.0, y1))
    if y1 - y0 < 36.0:
        return False
    clip = fitz.Rect(24.0, y0, pw - 24.0, y1)
    pix = page.get_pixmap(clip=clip, dpi=155, alpha=False)
    if pix.width < 120 or pix.height < 32:
        return False
    pix.save(str(out_path))
    return True


def _extract_exam(
    orig_pdf: Path,
    sol_pdf: Path | None,
    exam_tag: str,
    yr: str,
    exam_label: str,
    kp_name_map: Dict[str, str],
) -> List[Dict]:
    # 若无独立解析版（如徐汇中学自带末尾答案页），自动回退解析原卷末尾参考答案
    sol_data = parse_solution_pdf(sol_pdf if (sol_pdf and sol_pdf.is_file()) else orig_pdf)

    doc = fitz.open(str(orig_pdf))
    results: List[Dict] = []

    in_listening = True
    stop_exam = False
    cur_sec = ""
    cur_kp = ""
    cur_is_passage = True
    seq_id = 0
    last_passage_row: Dict | None = None

    try:
        for pno, page in enumerate(doc):
            if stop_exam:
                break
            ph = page.rect.height
            blocks = page.get_text("blocks")
            blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))

            segments: List[Dict] = []
            cur_seg = None

            for b in blocks:
                x0, y0, x1, y1, txt, *_ = b
                if y0 < 22 or y1 > ph - 22:
                    continue
                t = (txt or "").strip()
                if not t or re.fullmatch(r"第\s*\d+\s*页.*", t) or re.fullmatch(r"Page\s*\d+.*", t, re.I):
                    continue
                if "试题卷" in t and len(t) < 20:
                    continue

                first_line = t.splitlines()[0].strip()
                det = _detect_section(first_line)
                if det is None and len(t.splitlines()) > 1:
                    det = _detect_section(t.splitlines()[1].strip())

                if det:
                    sec_lbl, sec_kp, is_pass = det
                    if sec_lbl == "ANSWER_SHEET":
                        stop_exam = True
                        break
                    if sec_lbl == "LISTENING":
                        in_listening = True
                        cur_seg = None
                        last_passage_row = None
                        continue
                    in_listening = False
                    cur_sec, cur_kp, cur_is_passage = sec_lbl, sec_kp, is_pass
                    cur_seg = {
                        "sec": cur_sec, "kp": cur_kp, "is_passage": cur_is_passage,
                        "is_continuation": False,
                        "y0": y0, "y1": y1, "blocks": [b],
                    }
                    segments.append(cur_seg)
                    continue

                if in_listening:
                    if re.search(r"Part\s*2|Grammar\s+and\s+Vocabulary|第二部分", t, re.I):
                        in_listening = False
                        cur_sec, cur_kp, cur_is_passage = "语法选择", "0.1", False
                    else:
                        continue

                if cur_seg is None:
                    # 本页顶部没有新大题标题 → 属于上一页同一语篇/大题的跨页续段！
                    cur_seg = {
                        "sec": cur_sec or "语篇阅读",
                        "kp": cur_kp or "8.2",
                        "is_passage": cur_is_passage,
                        "is_continuation": True,
                        "y0": y0,
                        "y1": y1,
                        "blocks": [b],
                    }
                    segments.append(cur_seg)
                else:
                    cur_seg["y1"] = max(cur_seg["y1"], y1)
                    cur_seg["blocks"].append(b)

            for seg in segments:
                seg_text = "\n".join((b[4] or "").strip() for b in seg["blocks"]).strip()
                if len(seg_text) < 25:
                    continue

                if not seg["is_passage"]:
                    last_passage_row = None
                    q_starts: List[Tuple[int, float, int]] = []
                    for bi, b in enumerate(seg["blocks"]):
                        bt = (b[4] or "").strip()
                        m = re.match(r"^(\d{1,2})\s*[\.．、)]\s*\S", bt)
                        if m:
                            qn = int(m.group(1))
                            if 1 <= qn <= 95:
                                q_starts.append((qn, b[1], bi))
                    if len(q_starts) >= 2:
                        for idx, (qn, qy0, bi) in enumerate(q_starts):
                            next_bi = q_starts[idx + 1][2] if idx + 1 < len(q_starts) else len(seg["blocks"])
                            qy1 = max(b[3] for b in seg["blocks"][bi:next_bi]) + 5.0
                            qtxt = "\n".join((b[4] or "").strip() for b in seg["blocks"][bi:next_bi]).strip()
                            if len(qtxt) < 16 or _looks_like_listening_item(qtxt):
                                continue
                            ans_txt, exp_txt = format_group_solution([qn], sol_data, is_writing=False)
                            if any(w in (qtxt + "\n" + exp_txt) for w in BAN_WORDS):
                                continue
                            kp = _classify_single_kp(seg["sec"], seg["kp"], qtxt + "\n" + exp_txt)
                            seq_id += 1
                            qid = f"RAW_ENG_{exam_tag}_P{pno+1}_Q{qn}_{seq_id}"
                            img_name = f"{qid}.png"
                            if not _render_crop(page, qy0 - 4.0, qy1, OUT_IMG_DIR / img_name):
                                continue
                            results.append({
                                "qid": qid,
                                "subject": "英语",
                                "kp": kp,
                                "kp_name": kp_name_map.get(kp, kp),
                                "year": yr,
                                "exam": exam_label,
                                "section": seg["sec"],
                                "num": qn,
                                "stem_txt": qtxt[:1500],
                                "analysis_txt": exp_txt,
                                "answer_txt": ans_txt,
                                "q_images_json": json.dumps([f"/api/media/data/private_raw_eng_imgs/{img_name}"], ensure_ascii=False),
                                "sol_images_json": "[]",
                            })
                        continue

                # ---- 语篇整块模式 ----
                if _looks_like_listening_item(seg_text[:200]):
                    last_passage_row = None
                    continue

                qnums = extract_qnums_from_stem(seg_text)
                is_writing = seg["sec"] == "期末写作"

                # 若是跨页续段且与上一张语篇卡属于同一题型：直接合并到同一张题卡（两张图 + 合并全部题号答案）！
                if seg.get("is_continuation") and last_passage_row is not None and last_passage_row["_sec_raw"] == seg["sec"]:
                    seq_id += 1
                    cont_img = f"{last_passage_row['qid']}_C{seq_id}.png"
                    if _render_crop(page, seg["y0"] - 6.0, seg["y1"] + 8.0, OUT_IMG_DIR / cont_img):
                        imgs = json.loads(last_passage_row["q_images_json"])
                        imgs.append(f"/api/media/data/private_raw_eng_imgs/{cont_img}")
                        last_passage_row["q_images_json"] = json.dumps(imgs, ensure_ascii=False)
                        merged_stem = (last_passage_row["stem_txt"] + "\n" + seg_text)[:2400]
                        last_passage_row["stem_txt"] = merged_stem
                        all_qnums = extract_qnums_from_stem(merged_stem)
                        ans_txt, exp_txt = format_group_solution(all_qnums, sol_data, is_writing=is_writing)
                        if ans_txt:
                            last_passage_row["answer_txt"] = ans_txt
                        if exp_txt:
                            last_passage_row["analysis_txt"] = exp_txt
                    continue

                ans_txt, exp_txt = format_group_solution(qnums, sol_data, is_writing=is_writing)
                if any(w in (seg_text + "\n" + exp_txt) for w in BAN_WORDS) and seg["sec"] not in ("期末写作", "阅读理解", "阅读回答问题", "信息匹配"):
                    last_passage_row = None
                    continue

                kp = seg["kp"]
                if is_writing:
                    kp = _classify_writing_kp(seg_text)
                elif kp == "8.2" and any(k in seg_text.lower() for k in ["answer the questions", "回答问题"]):
                    kp = "8.3"
                elif kp == "8.1" and any(k in seg_text.lower() for k in ["complete the dialogue", "补全对话"]):
                    kp = "7.3"

                first_num = qnums[0] if qnums else (seq_id + 1)
                seq_id += 1
                qid = f"RAW_ENG_{exam_tag}_P{pno+1}_B{seq_id}"
                img_name = f"{qid}.png"
                if not _render_crop(page, seg["y0"] - 6.0, seg["y1"] + 8.0, OUT_IMG_DIR / img_name):
                    continue
                row = {
                    "qid": qid,
                    "subject": "英语",
                    "kp": kp,
                    "kp_name": kp_name_map.get(kp, kp),
                    "year": yr,
                    "exam": exam_label,
                    "section": f"{seg['sec']}（整篇原卷）",
                    "num": first_num,
                    "stem_txt": seg_text[:1800],
                    "analysis_txt": exp_txt,
                    "answer_txt": ans_txt,
                    "q_images_json": json.dumps([f"/api/media/data/private_raw_eng_imgs/{img_name}"], ensure_ascii=False),
                    "sol_images_json": "[]",
                    "_sec_raw": seg["sec"],
                }
                results.append(row)
                last_passage_row = row
    finally:
        doc.close()

    return results


def build_private_db() -> None:
    print("=== 构建本机私人 2025–2026 上海八上英语原卷加练库（含完整答案+解析+跨页整篇合并） ===")
    kp_name_map = {k["kp"]: k["name"] for k in ENGLISH_8A_KPS}

    orig_map: Dict[str, Path] = {}
    sol_map: Dict[str, Path] = {}
    for d in RAW_DIRS:
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.pdf")):
            if ("英语" not in p.name and "英文" not in p.name) or "2025" not in p.name:
                continue
            key = _norm_key(p.name)
            if "解析版" in p.name or "答案版" in p.name:
                sol_map[key] = p
            else:
                orig_map[key] = p

    print(f"  发现 2025–2026 上海八上英语真题：{len(orig_map)} 套原卷 / {len(sol_map)} 套配对解析版")
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    if OUT_IMG_DIR.exists():
        shutil.rmtree(OUT_IMG_DIR)
    OUT_IMG_DIR.mkdir(parents=True, exist_ok=True)

    all_rows: List[Dict] = []
    for idx, (k, orig_p) in enumerate(sorted(orig_map.items()), 1):
        sol_p = sol_map.get(k)
        yr, exam_lbl = _clean_exam_name(orig_p.name)
        tag = f"E{idx:02d}"
        rows = _extract_exam(orig_p, sol_p, tag, yr, exam_lbl, kp_name_map)
        all_rows.extend(rows)
        has_a = sum(1 for r in rows if r["answer_txt"] or r["analysis_txt"])
        print(f"  [{idx:02d}/{len(orig_map)}] {exam_lbl:<24} -> {len(rows):3d} 项 (有答案解析={has_a:3d}/{len(rows):3d})")

    if OUT_DB.exists():
        OUT_DB.unlink()
    conn = sqlite3.connect(str(OUT_DB))
    conn.executescript(
        """
        CREATE TABLE raw_meta (k TEXT PRIMARY KEY, v TEXT NOT NULL);
        CREATE TABLE raw_questions (
            qid TEXT PRIMARY KEY,
            curriculum_key TEXT NOT NULL DEFAULT 'sh-hujiao-8a',
            subject TEXT NOT NULL DEFAULT '英语',
            kp TEXT NOT NULL,
            kp_name TEXT NOT NULL DEFAULT '',
            year TEXT NOT NULL DEFAULT '',
            exam TEXT NOT NULL DEFAULT '',
            section TEXT NOT NULL DEFAULT '',
            pos TEXT NOT NULL DEFAULT '',
            num INTEGER NOT NULL DEFAULT 0,
            stem_txt TEXT NOT NULL DEFAULT '',
            analysis_txt TEXT NOT NULL DEFAULT '',
            answer_txt TEXT NOT NULL DEFAULT '',
            q_images_json TEXT NOT NULL DEFAULT '[]',
            sol_images_json TEXT NOT NULL DEFAULT '[]',
            raw_images_json TEXT NOT NULL DEFAULT '[]'
        );
        CREATE INDEX idx_raw_eng_kp ON raw_questions(kp);
        """
    )
    for r in all_rows:
        conn.execute(
            """INSERT OR IGNORE INTO raw_questions
            (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num, stem_txt, analysis_txt, answer_txt, q_images_json, sol_images_json, raw_images_json)
            VALUES (?, 'sh-hujiao-8a', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]')""",
            (
                r["qid"], r["subject"], r["kp"], r["kp_name"], r["year"], r["exam"],
                r["section"], r["section"], int(r["num"]), r["stem_txt"], r["analysis_txt"],
                r["answer_txt"], r["q_images_json"], r["sol_images_json"],
            ),
        )
    conn.execute("INSERT INTO raw_meta VALUES ('built_at', ?)", (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),))
    conn.execute("INSERT INTO raw_meta VALUES ('exam_count', ?)", (str(len(orig_map)),))
    conn.execute("INSERT INTO raw_meta VALUES ('question_count', ?)", (str(len(all_rows)),))
    conn.commit()
    conn.close()

    tot_ans = sum(1 for r in all_rows if r["answer_txt"] or r["analysis_txt"])
    cnt = collections.Counter(r["kp"] for r in all_rows)
    print(f"\n  [OK] 写入 {OUT_DB}（共 {len(all_rows)} 项，含答案解析 {tot_ans}/{len(all_rows)} = {tot_ans*100//max(1,len(all_rows))}%，覆盖 {len(cnt)}/20 考点）")


if __name__ == "__main__":
    build_private_db()
