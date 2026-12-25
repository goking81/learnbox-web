# -*- coding: utf-8 -*-
"""构建本机私人原卷加练索引库（private_raw_sh_8a.db）。

严格隔离原则：
1. 仅写入本机 user_data/private_raw_sh_8a.db，不入 Git、不入公发 packs/*.db、不打进对外安装包；
2. 仅保留属于沪教版新八上 35 个核心考点的真题（1,325 道），自动剔除旧教材八下超纲题（X1~X6）与未分类散题；
3. 图片仍指向本机硬盘只读原卷目录（按需自动切掉【答案】并缓存到 user_data/qimg_cache），零重复拷贝 200 MB 磁盘空间。
"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEV_DB = ROOT / "data" / "learnbox.db"
CLEAN_PACK_DB = ROOT / "packs" / "pack_sh_8a_math.db"
OUT_DB = ROOT / "dist_desktop" / "LearnBox" / "user_data" / "private_raw_sh_8a.db"
WORKBUDDY_MATH_DIR = Path(r"D:\Workbuddy\2026-11-30-16-49-46\八上数学考点分析")


def build() -> None:
    if not DEV_DB.is_file():
        raise FileNotFoundError(f"未找到原开发真题库：{DEV_DB}")
    if not CLEAN_PACK_DB.is_file():
        raise FileNotFoundError(f"未找到新版 35 考点资料包：{CLEAN_PACK_DB}")

    pconn = sqlite3.connect(str(CLEAN_PACK_DB))
    kp_names = {
        r[0]: r[1]
        for r in pconn.execute("SELECT kp, name FROM knowledge_points WHERE subject='数学'").fetchall()
    }
    pconn.close()

    sconn = sqlite3.connect(str(DEV_DB))
    sconn.row_factory = sqlite3.Row
    rows = sconn.execute("SELECT * FROM questions WHERE subject='数学'").fetchall()
    sconn.close()

    kept = []
    skipped_old = 0
    skipped_missing_img = 0
    for r in rows:
        kp = (r["kp"] or "").strip()
        if kp not in kp_names:
            skipped_old += 1
            continue
        raws = json.loads(r["raw_images_json"] or "[]")
        if not raws or not (WORKBUDDY_MATH_DIR / raws[0]).is_file():
            skipped_missing_img += 1
            continue
        kept.append(dict(r))

    OUT_DB.parent.mkdir(parents=True, exist_ok=True)
    if OUT_DB.exists():
        OUT_DB.unlink()

    oconn = sqlite3.connect(str(OUT_DB))
    oconn.executescript(
        """
        CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE raw_questions (
            qid TEXT PRIMARY KEY,
            curriculum_key TEXT NOT NULL,
            subject TEXT NOT NULL,
            kp TEXT NOT NULL,
            kp_name TEXT NOT NULL,
            year TEXT,
            exam TEXT,
            section TEXT,
            pos TEXT,
            num INTEGER,
            stem_txt TEXT,
            analysis_txt TEXT,
            answer_txt TEXT,
            q_images_json TEXT,
            sol_images_json TEXT,
            raw_images_json TEXT
        );
        CREATE INDEX idx_raw_q_kp ON raw_questions(kp, year);
        CREATE INDEX idx_raw_q_sec ON raw_questions(section);
        """
    )

    for r in kept:
        kp = r["kp"].strip()
        oconn.execute(
            """INSERT INTO raw_questions
               (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
                stem_txt, analysis_txt, answer_txt, q_images_json, sol_images_json, raw_images_json)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                r["qid"],
                "sh-hujiao-8a",
                "数学",
                kp,
                kp_names[kp],
                r.get("year") or "",
                r.get("exam") or "",
                r.get("section") or "",
                r.get("pos") or "",
                int(r.get("num") or 0),
                r.get("stem_txt") or "",
                r.get("analysis_txt") or "",
                r.get("answer_txt") or "",
                r.get("q_images_json") or "[]",
                r.get("sol_images_json") or "[]",
                r.get("raw_images_json") or "[]",
            ),
        )

    oconn.executemany(
        "INSERT INTO meta (k, v) VALUES (?, ?)",
        [
            ("built_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("total", str(len(kept))),
            ("kp_count", str(len({r["kp"].strip() for r in kept}))),
            ("source_dir", str(WORKBUDDY_MATH_DIR)),
        ],
    )
    oconn.commit()
    oconn.close()

    print(
        f"[OK] Private raw exam DB built: {OUT_DB}\n"
        f"     kept={len(kept)} (35 new-8A KPs), skipped_old_or_unclassified={skipped_old}, "
        f"skipped_missing_img={skipped_missing_img}, size={OUT_DB.stat().st_size:,} bytes"
    )


if __name__ == "__main__":
    build()
