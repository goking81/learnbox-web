# -*- coding: utf-8 -*-
"""SQLite 数据库模型与连接管理（结构已按多家庭/多孩/全学段/BYOK 设计，可平滑迁移 PostgreSQL）。"""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional

from config import (
    DEFAULT_CHEMISTRY_FORBIDDEN_RULES,
    DEFAULT_CHINESE_FORBIDDEN_RULES,
    DEFAULT_ENGLISH_FORBIDDEN_RULES,
    DEFAULT_FORBIDDEN_RULES,
    DEFAULT_PHYSICS_FORBIDDEN_RULES,
)
from tenant_ctx import current_space, get_db_path, is_cloud_mode


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_conn() -> sqlite3.Connection:
    dbp = get_db_path()
    dbp.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(dbp), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextmanager
def db_session():
    conn = get_conn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS families (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    family_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    avatar TEXT NOT NULL DEFAULT '👧',
    region TEXT NOT NULL DEFAULT '上海',
    textbook TEXT NOT NULL DEFAULT '沪教版',
    stage TEXT NOT NULL DEFAULT '初中',
    grade_term TEXT NOT NULL DEFAULT '八年级上',
    curriculum_key TEXT NOT NULL DEFAULT 'sh-hujiao-8a',
    forbidden_rules_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    FOREIGN KEY (family_id) REFERENCES families(id)
);

CREATE TABLE IF NOT EXISTS ai_configs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    family_id INTEGER NOT NULL UNIQUE,
    provider TEXT NOT NULL DEFAULT 'openai_compat',
    base_url TEXT NOT NULL DEFAULT '',
    api_key_enc TEXT NOT NULL DEFAULT '',
    vision_model TEXT NOT NULL DEFAULT '',
    text_model TEXT NOT NULL DEFAULT '',
    guard_enabled INTEGER NOT NULL DEFAULT 1,
    last_tested_at TEXT,
    last_test_ok INTEGER DEFAULT 0,
    last_test_msg TEXT DEFAULT '',
    updated_at TEXT NOT NULL,
    FOREIGN KEY (family_id) REFERENCES families(id)
);

CREATE TABLE IF NOT EXISTS knowledge_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    curriculum_key TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '数学',
    kp TEXT NOT NULL,
    chapter TEXT NOT NULL,
    name TEXT NOT NULL,
    covers INTEGER NOT NULL DEFAULT 0,
    q_count INTEGER NOT NULL DEFAULT 0,
    level TEXT NOT NULL DEFAULT '中频',
    one_liner TEXT NOT NULL DEFAULT '',
    theory TEXT NOT NULL DEFAULT '',
    formulas TEXT NOT NULL DEFAULT '',
    pitfalls TEXT NOT NULL DEFAULT '',
    exam_freq TEXT NOT NULL DEFAULT '',
    ask_style TEXT NOT NULL DEFAULT '',
    solve_order TEXT NOT NULL DEFAULT '',
    mindset TEXT NOT NULL DEFAULT '',
    raw_fill TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    UNIQUE(curriculum_key, subject, kp)
);

CREATE TABLE IF NOT EXISTS questions (
    qid TEXT PRIMARY KEY,
    curriculum_key TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '数学',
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
    svg_code TEXT NOT NULL DEFAULT '',
    rich_json TEXT NOT NULL DEFAULT '',
    q_images_json TEXT NOT NULL DEFAULT '[]',
    sol_images_json TEXT NOT NULL DEFAULT '[]',
    raw_images_json TEXT NOT NULL DEFAULT '[]'
);
CREATE INDEX IF NOT EXISTS idx_questions_kp ON questions(curriculum_key, subject, kp);
CREATE INDEX IF NOT EXISTS idx_questions_pos ON questions(curriculum_key, subject, section, pos);
CREATE INDEX IF NOT EXISTS idx_questions_year ON questions(year);

CREATE TABLE IF NOT EXISTS yazhou_models (
    code TEXT PRIMARY KEY,
    curriculum_key TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '数学',
    sort_order INTEGER NOT NULL DEFAULT 0,
    name TEXT NOT NULL,
    grp TEXT NOT NULL DEFAULT '',
    see TEXT NOT NULL DEFAULT '',
    cond TEXT NOT NULL DEFAULT '',
    infer TEXT NOT NULL DEFAULT '',
    chain TEXT NOT NULL DEFAULT '',
    like_txt TEXT NOT NULL DEFAULT '',
    tip TEXT NOT NULL DEFAULT '',
    start_txt TEXT NOT NULL DEFAULT '',
    viz_json TEXT,
    examples_json TEXT NOT NULL DEFAULT '[]',
    solutions_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS exams (
    id TEXT PRIMARY KEY,
    student_id INTEGER NOT NULL,
    subject TEXT NOT NULL DEFAULT '数学',
    date TEXT NOT NULL,
    title TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT '拍照上传',
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS uploads (
    id TEXT PRIMARY KEY,
    student_id INTEGER NOT NULL,
    subject TEXT NOT NULL DEFAULT '数学',
    exam_title TEXT NOT NULL DEFAULT '',
    exam_date TEXT NOT NULL DEFAULT '',
    files_json TEXT NOT NULL DEFAULT '[]',
    detected_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'uploaded',
    error_msg TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS mistakes (
    id TEXT PRIMARY KEY,
    student_id INTEGER NOT NULL,
    exam_id TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '数学',
    qno TEXT NOT NULL DEFAULT '',
    kp TEXT NOT NULL DEFAULT '',
    kaofa TEXT NOT NULL DEFAULT '',
    kaofa_kw_json TEXT NOT NULL DEFAULT '[]',
    img_url TEXT NOT NULL DEFAULT '',
    source_page_path TEXT NOT NULL DEFAULT '',
    crop_box_json TEXT NOT NULL DEFAULT '',
    has_figure INTEGER NOT NULL DEFAULT 0,
    source_qid TEXT NOT NULL DEFAULT '',
    stem_txt TEXT NOT NULL DEFAULT '',
    svg_code TEXT NOT NULL DEFAULT '',
    rich_json TEXT NOT NULL DEFAULT '',
    same_method_json TEXT NOT NULL DEFAULT '[]',
    student_ans TEXT NOT NULL DEFAULT '',
    correct_ans TEXT NOT NULL DEFAULT '',
    wrong_txt TEXT NOT NULL DEFAULT '',
    why_txt TEXT NOT NULL DEFAULT '',
    fix_txt TEXT NOT NULL DEFAULT '',
    steps_json TEXT NOT NULL DEFAULT '[]',
    teach INTEGER NOT NULL DEFAULT 0,
    guard_passed INTEGER NOT NULL DEFAULT 1,
    guard_hits_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (exam_id) REFERENCES exams(id)
);

CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    target_type TEXT NOT NULL,   -- 'mistake_check' | 'question' | 'kp_read'
    target_id TEXT NOT NULL,     -- qid or kp
    mistake_id TEXT NOT NULL DEFAULT '',
    result TEXT NOT NULL,        -- 'ok' | 'no' | 'read'
    updated_at TEXT NOT NULL,
    UNIQUE(student_id, target_type, target_id, mistake_id),
    FOREIGN KEY (student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS daily_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    plan_date TEXT NOT NULL,
    items_json TEXT NOT NULL DEFAULT '[]',
    completed_json TEXT NOT NULL DEFAULT '[]',
    updated_at TEXT NOT NULL,
    UNIQUE(student_id, plan_date),
    FOREIGN KEY (student_id) REFERENCES students(id)
);
"""


def init_db():
    with db_session() as conn:
        conn.executescript(SCHEMA_SQL)
        # 兼容平滑迁移：旧库补齐 students / questions / mistakes 新增列
        s_cols = {r["name"] for r in conn.execute("PRAGMA table_info(students)").fetchall()}
        if "exam_date" not in s_cols:
            conn.execute("ALTER TABLE students ADD COLUMN exam_date TEXT NOT NULL DEFAULT ''")
        if "physics_forbidden_rules_json" not in s_cols:
            conn.execute("ALTER TABLE students ADD COLUMN physics_forbidden_rules_json TEXT NOT NULL DEFAULT ''")
            phy_json = json.dumps(DEFAULT_PHYSICS_FORBIDDEN_RULES, ensure_ascii=False)
            conn.execute(
                "UPDATE students SET physics_forbidden_rules_json=? WHERE physics_forbidden_rules_json=''",
                (phy_json,),
            )
        if "chemistry_forbidden_rules_json" not in s_cols:
            conn.execute("ALTER TABLE students ADD COLUMN chemistry_forbidden_rules_json TEXT NOT NULL DEFAULT ''")
            chem_json = json.dumps(DEFAULT_CHEMISTRY_FORBIDDEN_RULES, ensure_ascii=False)
            conn.execute(
                "UPDATE students SET chemistry_forbidden_rules_json=? WHERE chemistry_forbidden_rules_json=''",
                (chem_json,),
            )
        if "english_forbidden_rules_json" not in s_cols:
            conn.execute("ALTER TABLE students ADD COLUMN english_forbidden_rules_json TEXT NOT NULL DEFAULT ''")
            eng_json = json.dumps(DEFAULT_ENGLISH_FORBIDDEN_RULES, ensure_ascii=False)
            conn.execute(
                "UPDATE students SET english_forbidden_rules_json=? WHERE english_forbidden_rules_json=''",
                (eng_json,),
            )
        if "chinese_forbidden_rules_json" not in s_cols:
            conn.execute("ALTER TABLE students ADD COLUMN chinese_forbidden_rules_json TEXT NOT NULL DEFAULT ''")
            cn_json = json.dumps(DEFAULT_CHINESE_FORBIDDEN_RULES, ensure_ascii=False)
            conn.execute(
                "UPDATE students SET chinese_forbidden_rules_json=? WHERE chinese_forbidden_rules_json=''",
                (cn_json,),
            )
        q_cols = {r["name"] for r in conn.execute("PRAGMA table_info(questions)").fetchall()}
        if "svg_code" not in q_cols:
            conn.execute("ALTER TABLE questions ADD COLUMN svg_code TEXT NOT NULL DEFAULT ''")
        if "rich_json" not in q_cols:
            conn.execute("ALTER TABLE questions ADD COLUMN rich_json TEXT NOT NULL DEFAULT ''")
        m_cols = {r["name"] for r in conn.execute("PRAGMA table_info(mistakes)").fetchall()}
        for col in ("source_qid", "stem_txt", "svg_code", "rich_json", "source_page_path", "crop_box_json"):
            if col not in m_cols:
                conn.execute(f"ALTER TABLE mistakes ADD COLUMN {col} TEXT NOT NULL DEFAULT ''")
        if "has_figure" not in m_cols:
            conn.execute("ALTER TABLE mistakes ADD COLUMN has_figure INTEGER NOT NULL DEFAULT 0")
        # 初始化默认家庭与学生档案（专注八年级上 8A）
        fam = conn.execute("SELECT id FROM families LIMIT 1").fetchone()
        if not fam:
            sp_meta = current_space() if is_cloud_mode() else None
            fam_label = (sp_meta.get("label") if sp_meta else "") or "我的家庭学习空间"
            stu_name = (sp_meta.get("student_name") if sp_meta else "") or ("孩子" if is_cloud_mode() else "大宝")
            cur = conn.execute(
                "INSERT INTO families (name, created_at) VALUES (?, ?)",
                (fam_label, now_iso()),
            )
            fam_id = cur.lastrowid
            rules_json = json.dumps(DEFAULT_FORBIDDEN_RULES, ensure_ascii=False)
            phy_json = json.dumps(DEFAULT_PHYSICS_FORBIDDEN_RULES, ensure_ascii=False)
            chem_json = json.dumps(DEFAULT_CHEMISTRY_FORBIDDEN_RULES, ensure_ascii=False)
            eng_json = json.dumps(DEFAULT_ENGLISH_FORBIDDEN_RULES, ensure_ascii=False)
            cn_json = json.dumps(DEFAULT_CHINESE_FORBIDDEN_RULES, ensure_ascii=False)
            conn.execute(
                """INSERT INTO students
                (family_id, name, avatar, region, textbook, stage, grade_term, curriculum_key,
                 forbidden_rules_json, physics_forbidden_rules_json, chemistry_forbidden_rules_json, english_forbidden_rules_json, chinese_forbidden_rules_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (fam_id, stu_name, "👧", "上海", "沪教版", "初中", "八年级上", "sh-hujiao-8a",
                 rules_json, phy_json, chem_json, eng_json, cn_json, now_iso()),
            )
            conn.execute(
                """INSERT INTO ai_configs
                (family_id, provider, base_url, api_key_enc, vision_model, text_model, guard_enabled, updated_at)
                VALUES (?, 'official_promo', '', '', '', '', 1, ?)""",
                (fam_id, now_iso()),
            )
        else:
            # 清理旧版预留的空「二宝 · 三年级上」占位档案（仅当其无错题与上传记录时安全移除）
            placeholder_rows = conn.execute(
                "SELECT id FROM students WHERE curriculum_key='sh-hujiao-3a'"
            ).fetchall()
            for pr in placeholder_rows:
                pid = pr["id"]
                has_m = conn.execute("SELECT 1 FROM mistakes WHERE student_id=? LIMIT 1", (pid,)).fetchone()
                has_u = conn.execute("SELECT 1 FROM uploads WHERE student_id=? LIMIT 1", (pid,)).fetchone()
                if not has_m and not has_u:
                    conn.execute("DELETE FROM attempts WHERE student_id=?", (pid,))
                    conn.execute("DELETE FROM daily_plans WHERE student_id=?", (pid,))
                    conn.execute("DELETE FROM exams WHERE student_id=?", (pid,))
                    conn.execute("DELETE FROM students WHERE id=?", (pid,))
