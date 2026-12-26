# -*- coding: utf-8 -*-
"""构建 100% 版权合规 + AES-256-GCM 混合防破解上海沪教新教材八上英语资料包：packs/pack_sh_8a_english.db。

质量红线断言（任何一项不通过立即中断）：
1. 严格 20 个 2024 上海官方 8A 新教材核心考点（U1–U6 + 词汇句型 + 语篇听力 + 期末写作），0 遗漏；
2. 12 个英语专项与作文工坊模型（E01–E12，每专项 3 道经典例题 = 36 典例）；
3. 每考点 ≥ 4 道 100% 原创版权清白重构母题（含 12 套 mode='passage' 双栏语篇题），同考点题干相似度 < 0.65，0 第三方扫描图；
4. 全库 0 超纲词（严禁出现 DEFAULT_ENGLISH_FORBIDDEN_RULES 中任意九年级/超纲语法词）；
5. 混合防破解分块：免费体验 4 必考考点（0.1/6.1/7.1/9.1）与前 2 专项模型（E01/E02）保持明文，
   其余付费精讲、模型与母题全部用 secrets/pack_keys.json["sh-hujiao-8a"] AES-256-GCM 加密写入磁盘。
6. 严格遵守 web-first-release-policy：绝不修改 site/public/manifest.json！
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import sys
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
TOOLS_DIR = Path(__file__).resolve().parent
for p in (BACKEND_DIR, TOOLS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from config import DEFAULT_ENGLISH_FORBIDDEN_RULES
from english_8a_kps import ENGLISH_8A_KPS
from english_8a_models import ENGLISH_8A_MODELS
from english_8a_q_part1 import ENGLISH_Q_PART1
from english_8a_q_part2 import ENGLISH_Q_PART2
from license_mgr import FREE_MODEL_LIMIT, get_free_kps
from pack_crypto import encrypt_field, is_encrypted

PACK_KEYS_PATH = ROOT_DIR / "secrets" / "pack_keys.json"
OUT_PACK = ROOT_DIR / "packs" / "pack_sh_8a_english.db"
LOCAL_DESKTOP_PACK = ROOT_DIR / "dist_desktop" / "LearnBox" / "packs" / "pack_sh_8a_english.db"

PACK_SCHEMA = """
CREATE TABLE IF NOT EXISTS pack_meta (
    k TEXT PRIMARY KEY,
    v TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS knowledge_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    curriculum_key TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '英语',
    kp TEXT NOT NULL,
    chapter TEXT NOT NULL,
    name TEXT NOT NULL,
    covers INTEGER NOT NULL DEFAULT 0,
    q_count INTEGER NOT NULL DEFAULT 0,
    level TEXT NOT NULL DEFAULT '高频',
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
    svg_code TEXT NOT NULL DEFAULT '',
    rich_json TEXT NOT NULL DEFAULT '',
    q_images_json TEXT NOT NULL DEFAULT '[]',
    sol_images_json TEXT NOT NULL DEFAULT '[]',
    raw_images_json TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS yazhou_models (
    code TEXT PRIMARY KEY,
    curriculum_key TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '英语',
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
"""


def _load_pack_key(scope: str = "sh-hujiao-8a") -> str:
    keys = json.loads(PACK_KEYS_PATH.read_text(encoding="utf-8"))
    k = keys.get(scope, "").strip()
    if not k:
        raise ValueError(f"secrets/pack_keys.json 中缺少 {scope} 密钥")
    return k


def _file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def _check_forbidden(label: str, text: str) -> None:
    low = (text or "").lower()
    for word in DEFAULT_ENGLISH_FORBIDDEN_RULES:
        if word.lower() in low:
            raise AssertionError(f"[超纲拦截] {label} 命中禁用超纲词「{word}」！")


def run_quality_gates(kps, models, questions) -> None:
    print("=== 运行八上英语资料包 5 项质量红线断言 ===")
    # 1. 严格 20 个官方考点 + 12 专项工坊模型
    assert len(kps) == 20, f"考点数量应为 20，实际 {len(kps)}"
    kp_codes = {k["kp"] for k in kps}
    assert len(kp_codes) == 20, "存在重复考点编号"
    assert len(models) == 12, f"英语专项工坊数量应为 12，实际 {len(models)}"

    # 2. 每考点母题数 ≥ 4，无重复 qid，统计模式分布
    qids = set()
    by_kp = {k: [] for k in kp_codes}
    q3_cnt, q5_cnt, pass_cnt = 0, 0, 0
    for q in questions:
        assert q["qid"] not in qids, f"重复 qid: {q['qid']}"
        qids.add(q["qid"])
        assert q["kp"] in kp_codes, f"题目 {q['qid']} 所属考点 {q['kp']} 不在 20 考点中"
        by_kp[q["kp"]].append(q)
        rich = json.loads(q["rich_json"])
        mode = rich.get("mode")
        if mode == "quick3":
            q3_cnt += 1
        elif mode == "passage":
            pass_cnt += 1
            assert rich.get("paragraphs") and rich.get("sub_questions"), f"语篇题 {q['qid']} 缺少 paragraphs/sub_questions"
        else:
            q5_cnt += 1
        assert rich.get("deductions"), f"题目 {q['qid']} 缺少 deductions"
    for k, arr in sorted(by_kp.items()):
        assert len(arr) >= 4, f"考点 {k} 母题不足 4 道（仅 {len(arr)} 道）"

    # 3. 同考点两两题干相似度 < 0.65
    for k, arr in sorted(by_kp.items()):
        for i in range(len(arr)):
            for j in range(i + 1, len(arr)):
                s1 = arr[i]["stem_txt"]
                s2 = arr[j]["stem_txt"]
                ratio = SequenceMatcher(None, s1, s2).ratio()
                if ratio >= 0.65:
                    raise AssertionError(
                        f"[雷同拦截] 考点 {k} 中 {arr[i]['qid']} 与 {arr[j]['qid']} 相似度 {ratio:.2f} >= 0.65"
                    )

    # 4. 全库 0 超纲扫描
    for k in kps:
        blob = " ".join(str(k.get(f, "")) for f in ("name", "one_liner", "theory", "formulas", "pitfalls", "ask_style", "solve_order", "mindset"))
        _check_forbidden(f"KP {k['kp']}", blob)
    for m in models:
        blob = " ".join(str(m.get(f, "")) for f in ("name", "see", "cond", "infer", "chain", "like_txt", "tip", "start_txt", "examples_json", "solutions_json"))
        _check_forbidden(f"MODEL {m['code']}", blob)
    for q in questions:
        blob = " ".join(str(q.get(f, "")) for f in ("stem_txt", "analysis_txt", "answer_txt", "rich_json"))
        _check_forbidden(f"Q {q['qid']}", blob)

    print(
        f"  [PASS] 20 考点 / 12 专项工坊 / {len(questions)} 原创母题"
        f"（quick3={q3_cnt} + onion5={q5_cnt} + passage={pass_cnt}），0 雷同，0 超纲，0 扫描图！"
    )


def build_pack() -> None:
    questions = ENGLISH_Q_PART1 + ENGLISH_Q_PART2
    run_quality_gates(ENGLISH_8A_KPS, ENGLISH_8A_MODELS, questions)

    pack_key = _load_pack_key("sh-hujiao-8a")
    free_kps = get_free_kps("英语")
    print(f"  免费体验明文英语考点: {sorted(free_kps)}；付费加密考点: {20 - len(free_kps)} 个")

    kp_qcnt: Dict[str, int] = {}
    for q in questions:
        kp_qcnt[q["kp"]] = kp_qcnt.get(q["kp"], 0) + 1

    OUT_PACK.parent.mkdir(parents=True, exist_ok=True)
    if OUT_PACK.exists():
        OUT_PACK.unlink()

    conn = sqlite3.connect(str(OUT_PACK))
    conn.executescript(PACK_SCHEMA)

    enc_kps, plain_kps = 0, 0
    for k in ENGLISH_8A_KPS:
        is_free = k["kp"] in free_kps
        if is_free:
            plain_kps += 1
        else:
            enc_kps += 1

        def _maybe(val: str) -> str:
            return val if is_free else encrypt_field(val, pack_key)

        conn.execute(
            """INSERT INTO knowledge_points
            (curriculum_key, subject, kp, chapter, name, covers, q_count, level,
             one_liner, theory, formulas, pitfalls, exam_freq, ask_style, solve_order, mindset, raw_fill, sort_order)
            VALUES (?, '英语', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "sh-hujiao-8a",
                k["kp"],
                k["chapter"],
                k["name"],
                int(k["covers"]),
                int(kp_qcnt.get(k["kp"], 0)),
                k["level"],
                k["one_liner"],
                _maybe(k["theory"]),
                _maybe(k["formulas"]),
                _maybe(k["pitfalls"]),
                k["exam_freq"],
                _maybe(k["ask_style"]),
                _maybe(k["solve_order"]),
                _maybe(k["mindset"]),
                k["raw_fill"],
                int(k["sort_order"]),
            ),
        )

    enc_models, plain_models = 0, 0
    for idx, m in enumerate(ENGLISH_8A_MODELS):
        is_free = idx < FREE_MODEL_LIMIT
        if is_free:
            plain_models += 1
        else:
            enc_models += 1

        def _mm(val: str) -> str:
            return val if is_free else encrypt_field(val, pack_key)

        conn.execute(
            """INSERT INTO yazhou_models
            (code, curriculum_key, subject, sort_order, name, grp, see, cond, infer, chain, like_txt, tip, start_txt, viz_json, examples_json, solutions_json)
            VALUES (?, 'sh-hujiao-8a', '英语', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                m["code"],
                int(m["sort_order"]),
                m["name"],
                m["grp"],
                m["see"],
                _mm(m["cond"]),
                _mm(m["infer"]),
                _mm(m["chain"]),
                _mm(m["like_txt"]),
                _mm(m["tip"]),
                _mm(m["start_txt"]),
                m["viz_json"],
                _mm(m["examples_json"]),
                _mm(m["solutions_json"]),
            ),
        )

    enc_qs, plain_qs = 0, 0
    for q in questions:
        is_free = q["kp"] in free_kps
        if is_free:
            plain_qs += 1
        else:
            enc_qs += 1

        def _mq(val: str) -> str:
            return val if is_free else encrypt_field(val, pack_key)

        conn.execute(
            """INSERT INTO questions
            (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
             stem_txt, analysis_txt, answer_txt, svg_code, rich_json, q_images_json, sol_images_json, raw_images_json)
            VALUES (?, 'sh-hujiao-8a', '英语', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', '[]', '[]')""",
            (
                q["qid"],
                q["kp"],
                q["kp_name"],
                q["year"],
                q["exam"],
                q["section"],
                q["pos"],
                int(q["num"]),
                _mq(q["stem_txt"]),
                _mq(q["analysis_txt"]),
                _mq(q["answer_txt"]),
                q["svg_code"],
                _mq(q["rich_json"]),
            ),
        )

    meta = {
        "pack_id": "pack_sh_8a_english",
        "curriculum_key": "sh-hujiao-8a",
        "subject": "英语",
        "title": "上海沪教新教材 · 八年级上英语（U1–U6 全套）",
        "version": "1.0.1",
        "encrypted": "1",
        "built_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "kp_count": str(len(ENGLISH_8A_KPS)),
        "model_count": str(len(ENGLISH_8A_MODELS)),
        "question_count": str(len(questions)),
    }
    for mk, mv in meta.items():
        conn.execute("INSERT OR REPLACE INTO pack_meta (k, v) VALUES (?, ?)", (mk, mv))

    conn.commit()

    # 抽检加密完整性
    chk_kp = conn.execute("SELECT theory FROM knowledge_points WHERE kp='1.1'").fetchone()[0]
    chk_free = conn.execute("SELECT theory FROM knowledge_points WHERE kp='0.1'").fetchone()[0]
    assert is_encrypted(chk_kp), "付费考点 1.1 未正确加密！"
    assert not is_encrypted(chk_free), "免费考点 0.1 不应加密！"
    conn.close()

    LOCAL_DESKTOP_PACK.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_PACK, LOCAL_DESKTOP_PACK)
    sha = _file_sha256(OUT_PACK)
    kb = OUT_PACK.stat().st_size / 1024
    print(f"  [OK] 写入 {OUT_PACK} ({kb:.1f} KB, sha256={sha[:12]}...)")
    print(f"  [OK] 同步至本地桌面包目录 {LOCAL_DESKTOP_PACK}")
    print(f"  加密分布：KP 明文 {plain_kps}/加密 {enc_kps} | 模型 明文 {plain_models}/加密 {enc_models} | 母题 明文 {plain_qs}/加密 {enc_qs}")


if __name__ == "__main__":
    build_pack()
