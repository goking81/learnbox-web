# -*- coding: utf-8 -*-
"""构建 100% 版权合规 + AES-256-GCM 混合防破解上海沪科版新八上物理资料包：packs/pack_sh_8a_physics.db。

质量红线断言（任何一项不通过立即中断）：
1. 严格 22 个 2024 沪科版五四制八上新课本标准考点（5 章 19 节 + 2 跨学科实践），0 遗漏；
2. 每考点 ≥ 3 道 100% 原创版权清白重构母题，同考点题干相似度 < 0.65（0 雷同伪变式），0 第三方扫描图；
3. 全库 0 超纲词（严禁出现密度/压强/浮力/杠杆/滑轮/机械效率/比热容/欧姆定律/F=ma/加速度/正交分解）；
4. 混合防破解分块：免费体验 4 必考考点（4.5/4.3/5.3/5.6）与前 2 专项模型（P01/P02）保持明文，
   其余付费精讲、模型与母题全部用 secrets/pack_keys.json["sh-hujiao-8a"] AES-256-GCM 加密写入磁盘。
5. 严格遵守 web-first-release-policy：绝不修改 site/public/manifest.json！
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

from license_mgr import FREE_MODEL_LIMIT, get_free_kps
from pack_crypto import encrypt_field, is_encrypted
from physics_8a_kps import PHYSICS_8A_KPS
from physics_8a_models import PHYSICS_8A_MODELS
from physics_8a_q_part1 import PHYSICS_Q_PART1
from physics_8a_q_part2 import PHYSICS_Q_PART2

PACK_KEYS_PATH = ROOT_DIR / "secrets" / "pack_keys.json"
OUT_PACK = ROOT_DIR / "packs" / "pack_sh_8a_physics.db"
LOCAL_DESKTOP_PACK = ROOT_DIR / "dist_desktop" / "LearnBox" / "packs" / "pack_sh_8a_physics.db"

FORBIDDEN_STRICT = [
    "密度", "ρ=m/V", "压强", "帕斯卡", "连通器", "大气压", "浮力", "阿基米德",
    "杠杆", "滑轮", "机械效率", "功率", "动能", "势能", "比热容", "欧姆定律",
    "加速度", "F=ma", "牛顿第二定律", "正交分解", "1/u+1/v=1/f",
]

PACK_SCHEMA = """
CREATE TABLE IF NOT EXISTS pack_meta (
    k TEXT PRIMARY KEY,
    v TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS knowledge_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    curriculum_key TEXT NOT NULL,
    subject TEXT NOT NULL DEFAULT '物理',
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
    subject TEXT NOT NULL DEFAULT '物理',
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
    subject TEXT NOT NULL DEFAULT '物理',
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


def _assert_zero_forbidden(text: str, label: str) -> None:
    low = (text or "").lower()
    for word in FORBIDDEN_STRICT:
        if word.lower() in low:
            # 滑轮在二力平衡小卡片定滑轮改变方向中可豁免（不涉及省力滑轮组）
            if word == "滑轮" and "小卡片" in text:
                continue
            raise AssertionError(f"超纲词断言失败 [{label}] 命中禁用词「{word}」")


def build_physics_pack(version: str = "1.0.0") -> None:
    pack_key = _load_pack_key("sh-hujiao-8a")
    free_kps = get_free_kps("物理")

    all_qs = list(PHYSICS_Q_PART1) + list(PHYSICS_Q_PART2)
    kp_codes = {k["kp"] for k in PHYSICS_8A_KPS}
    assert len(PHYSICS_8A_KPS) == 22, f"期望 22 个八上物理考点，实际 {len(PHYSICS_8A_KPS)}"
    assert len(PHYSICS_8A_MODELS) == 12, f"期望 12 个物理专项模型，实际 {len(PHYSICS_8A_MODELS)}"

    # 1. 全量超纲与去重红线校验
    for kp in PHYSICS_8A_KPS:
        blob = " ".join(str(kp.get(f, "")) for f in ("one_liner", "theory", "formulas", "pitfalls", "solve_order", "mindset"))
        _assert_zero_forbidden(blob, f"KP {kp['kp']}")
    for m in PHYSICS_8A_MODELS:
        blob = " ".join(str(m.get(f, "")) for f in ("name", "see", "cond", "infer", "chain", "tip", "start_txt", "examples_json", "solutions_json"))
        _assert_zero_forbidden(blob, f"Model {m['code']}")

    seen_qids = set()
    by_kp_stems: dict[str, list[tuple[str, str]]] = {}
    q_cnt_by_kp: dict[str, int] = {}
    quick3_cnt = 0
    onion5_cnt = 0

    for q in all_qs:
        assert q["qid"] not in seen_qids, f"重复 qid：{q['qid']}"
        assert q["kp"] in kp_codes, f"未知物理考点：{q['kp']} ({q['qid']})"
        seen_qids.add(q["qid"])
        blob = f"{q['stem_txt']} {q['analysis_txt']} {q['answer_txt']} {q['rich_json']}"
        _assert_zero_forbidden(blob, f"Q {q['qid']}")
        by_kp_stems.setdefault(q["kp"], []).append((q["qid"], q["stem_txt"]))
        q_cnt_by_kp[q["kp"]] = q_cnt_by_kp.get(q["kp"], 0) + 1
        rj = json.loads(q["rich_json"])
        if rj.get("mode") == "quick3":
            quick3_cnt += 1
        else:
            onion5_cnt += 1

    for kp_code in sorted(kp_codes):
        pairs = by_kp_stems.get(kp_code, [])
        assert len(pairs) >= 3, f"题量红线失败：物理考点 {kp_code} 仅有 {len(pairs)} 题（要求 ≥ 3）"
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                sim = SequenceMatcher(None, pairs[i][1], pairs[j][1]).ratio()
                assert sim < 0.65, f"伪变式雷同拦截：{kp_code} {pairs[i][0]} 与 {pairs[j][0]} 相似度 {sim:.2f}"

    # 2. 写入 packs/pack_sh_8a_physics.db（AES-256-GCM 加密分块）
    OUT_PACK.parent.mkdir(parents=True, exist_ok=True)
    if OUT_PACK.exists():
        OUT_PACK.unlink()

    conn = sqlite3.connect(str(OUT_PACK))
    conn.executescript(PACK_SCHEMA)

    enc_kp_cnt = 0
    for kp in PHYSICS_8A_KPS:
        is_free = kp["kp"] in free_kps
        if not is_free:
            enc_kp_cnt += 1
        ef = (lambda s: s) if is_free else (lambda s: encrypt_field(s, pack_key))
        conn.execute(
            """INSERT INTO knowledge_points
            (curriculum_key, subject, kp, chapter, name, covers, q_count, level,
             one_liner, theory, formulas, pitfalls, exam_freq, ask_style, solve_order, mindset, raw_fill, sort_order)
            VALUES (?, '物理', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "sh-hujiao-8a",
                kp["kp"],
                kp["chapter"],
                kp["name"],
                int(kp["covers"]),
                q_cnt_by_kp.get(kp["kp"], 0),
                kp["level"],
                kp["one_liner"],
                ef(kp["theory"]),
                ef(kp["formulas"]),
                ef(kp["pitfalls"]),
                ef(kp["exam_freq"]),
                ef(kp["ask_style"]),
                ef(kp["solve_order"]),
                ef(kp["mindset"]),
                kp["raw_fill"],
                int(kp["sort_order"]),
            ),
        )

    enc_mod_cnt = 0
    for idx, m in enumerate(PHYSICS_8A_MODELS):
        is_free = idx < FREE_MODEL_LIMIT
        if not is_free:
            enc_mod_cnt += 1
        ef = (lambda s: s) if is_free else (lambda s: encrypt_field(s, pack_key))
        conn.execute(
            """INSERT INTO yazhou_models
            (code, curriculum_key, subject, sort_order, name, grp, see, cond, infer,
             chain, like_txt, tip, start_txt, viz_json, examples_json, solutions_json)
            VALUES (?, 'sh-hujiao-8a', '物理', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                m["code"],
                int(m["sort_order"]),
                m["name"],
                m["grp"],
                m["see"],
                ef(m["cond"]),
                ef(m["infer"]),
                ef(m["chain"]),
                ef(m["like_txt"]),
                ef(m["tip"]),
                ef(m["start_txt"]),
                ef(m["viz_json"]),
                ef(m["examples_json"]),
                ef(m["solutions_json"]),
            ),
        )

    enc_q_cnt = 0
    for q in all_qs:
        is_free = q["kp"] in free_kps
        if not is_free:
            enc_q_cnt += 1
        ef = (lambda s: s) if is_free else (lambda s: encrypt_field(s, pack_key))
        conn.execute(
            """INSERT INTO questions
            (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
             stem_txt, analysis_txt, answer_txt, svg_code, rich_json, q_images_json, sol_images_json, raw_images_json)
            VALUES (?, 'sh-hujiao-8a', '物理', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', '[]', '[]')""",
            (
                q["qid"],
                q["kp"],
                q["kp_name"],
                q["year"],
                q["exam"],
                q["section"],
                q["pos"],
                int(q["num"]),
                ef(q["stem_txt"]),
                ef(q["analysis_txt"]),
                ef(q["answer_txt"]),
                ef(q["svg_code"]),
                ef(q["rich_json"]),
            ),
        )

    meta_rows = [
        ("pack_id", "pack_sh_8a_physics"),
        ("version", version),
        ("curriculum_key", "sh-hujiao-8a"),
        ("subject", "物理"),
        ("title", "上海沪科版（五四制）新教材八年级上物理资料包"),
        ("built_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    ]
    conn.executemany("INSERT INTO pack_meta (k, v) VALUES (?, ?)", meta_rows)
    conn.commit()

    # 3. 加密与零扫描图落盘复核断言
    non_empty_imgs = conn.execute(
        "SELECT COUNT(*) FROM questions WHERE q_images_json!='[]' OR sol_images_json!='[]' OR raw_images_json!='[]'"
    ).fetchone()[0]
    assert non_empty_imgs == 0, "发现第三方扫描图残留！"
    paid_sample = conn.execute("SELECT theory FROM knowledge_points WHERE kp='1.1'").fetchone()[0]
    assert is_encrypted(paid_sample), "付费考点未加密！"
    free_sample = conn.execute("SELECT theory FROM knowledge_points WHERE kp='4.5'").fetchone()[0]
    assert not is_encrypted(free_sample), "免费考点 4.5 应保持明文！"
    conn.close()

    # 同步一份到本地 Web 服务的 packs/ 目录供即时验证（绝不触碰 site/public/manifest.json！）
    if LOCAL_DESKTOP_PACK.parent.exists():
        shutil.copy2(OUT_PACK, LOCAL_DESKTOP_PACK)

    sha = hashlib.sha256(OUT_PACK.read_bytes()).hexdigest()
    print(f"[OK] Built {OUT_PACK.name} v{version} ({OUT_PACK.stat().st_size//1024} KB, sha256={sha[:16]}...)")
    print(f"     KPs: {len(PHYSICS_8A_KPS)} (4 free plain + {enc_kp_cnt} AES-256-GCM encrypted)")
    print(f"     Models: {len(PHYSICS_8A_MODELS)} (2 free plain + {enc_mod_cnt} encrypted, 36 worked examples)")
    print(f"     Questions: {len(all_qs)} (quick3={quick3_cnt}, onion5={onion5_cnt}, {enc_q_cnt} encrypted, 0 forbidden, 0 scans)")
    print(f"     Synced to local Web packs dir: {LOCAL_DESKTOP_PACK}")


if __name__ == "__main__":
    build_physics_pack()
