# -*- coding: utf-8 -*-
"""生成 100% 版权合规 + 混合防破解（AES-256-GCM 加密分块）学科资料包：packs/pack_sh_8a_math.db。

安全与合规红线（自动断言校验，任何违规直接报错中断）：
1. 0 张第三方教辅扫描原图（q_images_json / sol_images_json / raw_images_json 严格为 '[]'）。
2. 混合防破解加密分块（AES-256-GCM）：
   - 免费体验额度（FREE_KPS = 21.5/22.1/20.7/22.8、前 2 个互动压轴模型、免费考点样板题）保持明文，下载即用；
   - 付费全册内容（其余 37 考点 8 块精讲、15 模型解析与 SVG、全部付费重构母题）使用本地 secrets/pack_keys.json 的
     256-bit 密钥加密为 ENC1:... 写入磁盘；没有合法激活码下发的解密密钥，用 SQLite 工具或 AI 也无法读出明文！
3. 优先加载经过 SymPy 逐题自动验算的 20 道重构母题样板（含 12 道精确坐标 SVG 几何图 + 8 道代数参数化母题）。
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from license_mgr import FREE_KPS, FREE_MODEL_LIMIT
from pack_crypto import encrypt_field, is_encrypted
from model_examples_51 import MODEL_EXAMPLES_51

SRC_DB = ROOT_DIR / "data" / "learnbox.db"
SAMPLE_20_JSON = Path(__file__).resolve().parent / "sample_20_verified.json"
PACK_KEYS_PATH = ROOT_DIR / "secrets" / "pack_keys.json"
OUT_PACK = ROOT_DIR / "packs" / "pack_sh_8a_math.db"
OUT_MANIFEST = ROOT_DIR / "packs" / "pack_manifest.json"
SITE_MANIFEST = ROOT_DIR / "site" / "public" / "manifest.json"

PACK_SCHEMA = """
CREATE TABLE IF NOT EXISTS pack_meta (
    k TEXT PRIMARY KEY,
    v TEXT NOT NULL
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
"""


def _load_pack_key(scope: str = "sh-hujiao-8a") -> str:
    if not PACK_KEYS_PATH.exists():
        raise FileNotFoundError(
            f"未找到内容密钥文件 {PACK_KEYS_PATH}，请先执行 python backend/tools/license_admin.py packkey"
        )
    keys = json.loads(PACK_KEYS_PATH.read_text(encoding="utf-8"))
    k = keys.get(scope, "").strip()
    if not k:
        raise ValueError(f"secrets/pack_keys.json 中缺少 {scope} 密钥")
    return k


def build_pack(version: str = "1.1.3") -> None:
    if not SRC_DB.exists():
        raise FileNotFoundError(f"未找到源数据库：{SRC_DB}")
    if not SAMPLE_20_JSON.exists():
        raise FileNotFoundError(f"未找到 20 题验算样板：{SAMPLE_20_JSON}，请先运行 generate_sample_20.py")

    pack_key = _load_pack_key("sh-hujiao-8a")
    sample_20 = json.loads(SAMPLE_20_JSON.read_text(encoding="utf-8"))

    OUT_PACK.parent.mkdir(parents=True, exist_ok=True)
    if OUT_PACK.exists():
        OUT_PACK.unlink()

    src = sqlite3.connect(str(SRC_DB))
    src.row_factory = sqlite3.Row
    dst = sqlite3.connect(str(OUT_PACK))
    dst.executescript(PACK_SCHEMA)

    enc_kp_cnt = 0
    enc_model_cnt = 0
    enc_q_cnt = 0

    try:
        # 1. 导出 41 个完整考点（免费 4 考点明文；其余 37 考点正文 AES-256-GCM 加密，仅保留目录与一句话预览）
        kps = src.execute(
            "SELECT * FROM knowledge_points WHERE curriculum_key='sh-hujiao-8a' ORDER BY sort_order"
        ).fetchall()
        for k in kps:
            is_free = k["kp"] in FREE_KPS
            def _e(val: str) -> str:
                return val if is_free else encrypt_field(val, pack_key)

            if not is_free:
                enc_kp_cnt += 1
            dst.execute(
                """INSERT INTO knowledge_points
                (curriculum_key, subject, kp, chapter, name, covers, q_count, level,
                 one_liner, theory, formulas, pitfalls, exam_freq, ask_style, solve_order, mindset, raw_fill, sort_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    k["curriculum_key"], k["subject"], k["kp"], k["chapter"], k["name"],
                    k["covers"], k["q_count"], k["level"], k["one_liner"],
                    _e(k["theory"]), _e(k["formulas"]), _e(k["pitfalls"]),
                    _e(k["exam_freq"]), _e(k["ask_style"]), _e(k["solve_order"]),
                    _e(k["mindset"]), _e(k["raw_fill"]), k["sort_order"],
                ),
            )

        # 2. 导出 17 个压轴模型（前 2 个带互动 SVG 模型明文开放体验；其余 15 个模型正文+SVG+51题题干/配图/解析 AES-256-GCM 加密）
        models = src.execute(
            "SELECT * FROM yazhou_models WHERE curriculum_key='sh-hujiao-8a' ORDER BY sort_order"
        ).fetchall()
        free_viz_seen = 0
        total_model_ex = 0
        svg_model_ex = 0
        for idx, m in enumerate(models):
            raw_viz = m["viz_json"] or ""
            has_viz = bool(raw_viz and raw_viz != "null")
            if has_viz and free_viz_seen < FREE_MODEL_LIMIT:
                is_free_m = True
                free_viz_seen += 1
            else:
                is_free_m = False

            raw_ex = json.loads(m["examples_json"] or "[]")
            ex_bank = MODEL_EXAMPLES_51.get(m["code"], [])
            assert len(ex_bank) == len(raw_ex), (
                f"模型 {m['code']} 例题数不匹配：题干库 {len(ex_bank)} 条，源库 {len(raw_ex)} 条"
            )
            clean_ex = []
            for ex_i, ex in enumerate(raw_ex):
                spec = ex_bank[ex_i]
                stem_txt = (spec.get("stem") or "").strip()
                svg_txt = (spec.get("svg") or "").strip()
                assert stem_txt, f"安全/质量断言失败：模型 {m['code']} 第 {ex_i+1} 题缺少题干！"
                total_model_ex += 1
                if svg_txt:
                    svg_model_ex += 1
                clean_ex.append(
                    {
                        "year": ex.get("year", "2025"),
                        "exam": "上海某区八上期末题型模拟",
                        "sec": ex.get("sec", "解答题"),
                        "num": ex.get("num", ""),
                        "stem": stem_txt,
                        "svg": svg_txt,
                        "images": [],  # 0 第三方原卷扫描截图
                    }
                )
            clean_ex_str = json.dumps(clean_ex, ensure_ascii=False)
            sol_str = m["solutions_json"] or "{}"

            def _em(val: str) -> str:
                return val if is_free_m else encrypt_field(val, pack_key)

            if not is_free_m:
                enc_model_cnt += 1

            dst.execute(
                """INSERT INTO yazhou_models
                (code, curriculum_key, subject, sort_order, name, grp, see, cond, infer,
                 chain, like_txt, tip, start_txt, viz_json, examples_json, solutions_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    m["code"], m["curriculum_key"], m["subject"], m["sort_order"], m["name"],
                    m["grp"], m["see"],
                    _em(m["cond"]), _em(m["infer"]), _em(m["chain"]),
                    _em(m["like_txt"]), _em(m["tip"]), _em(m["start_txt"]),
                    _em(raw_viz) if raw_viz else None,
                    _em(clean_ex_str), _em(sol_str),
                ),
            )

        # 3. 写入 20 道 SymPy 验算通过的重构母题（免费 4 考点明文体验，其余考点母题 AES-256-GCM 加密）
        for q in sample_20:
            is_free_q = q["kp"] in FREE_KPS
            def _eq(val: str) -> str:
                return val if is_free_q else encrypt_field(val, pack_key)

            if not is_free_q:
                enc_q_cnt += 1
            rich_str = json.dumps(q.get("rich_obj") or {}, ensure_ascii=False)
            dst.execute(
                """INSERT INTO questions
                (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
                 stem_txt, analysis_txt, answer_txt, svg_code, rich_json, q_images_json, sol_images_json, raw_images_json)
                VALUES (?, 'sh-hujiao-8a', '数学', ?, ?, '2025', ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', '[]', '[]')""",
                (
                    q["qid"], q["kp"], q["kp_name"], q.get("source_tag", "上海八上期末题型重构母题"),
                    q["section"], q["pos"], q["num"],
                    _eq(q["stem_txt"]), _eq(q["analysis_txt"]), _eq(q["answer_txt"]),
                    _eq(q.get("svg_code", "")), _eq(rich_str),
                ),
            )

        built_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        meta = [
            ("pack_id", "pack_sh_8a_math"),
            ("version", version),
            ("curriculum_key", "sh-hujiao-8a"),
            ("title", "上海沪教版八年级上数学资料包（混合加密版）"),
            ("encryption", "AES-256-GCM-hybrid"),
            ("built_at", built_at),
        ]
        dst.executemany("INSERT INTO pack_meta (k, v) VALUES (?, ?)", meta)
        dst.commit()

        # 4. 自动安全与合规双重断言校验
        bad_q = dst.execute(
            "SELECT COUNT(*) FROM questions WHERE q_images_json != '[]' OR sol_images_json != '[]' OR raw_images_json != '[]'"
        ).fetchone()[0]
        assert bad_q == 0, f"合规校验失败：发现 {bad_q} 条带图记录"

        # 确认所有非免费考点的 theory 字段在磁盘上是密文 ENC1:
        paid_kps = dst.execute("SELECT kp, theory FROM knowledge_points").fetchall()
        for kp_code, th in paid_kps:
            if kp_code not in FREE_KPS and th:
                assert is_encrypted(th), f"安全断言失败：付费考点 {kp_code} 未加密！"

        # 确认所有非免费题目的 stem_txt 在磁盘上是密文 ENC1:
        paid_qs = dst.execute("SELECT qid, kp, stem_txt FROM questions").fetchall()
        for qid, kp_code, st in paid_qs:
            if kp_code not in FREE_KPS and st:
                assert is_encrypted(st), f"安全断言失败：付费母题 {qid} 未加密！"

        assert total_model_ex == 51, f"质量断言失败：期望 51 道压轴例题，实际 {total_model_ex}"

    finally:
        src.close()
        dst.close()

    h = hashlib.sha256(OUT_PACK.read_bytes()).hexdigest()
    manifest = {
        "app": {
            "latest_version": version,
            "download_url": f"https://github.com/goking81/learnbox-web/releases/tag/v{version}",
            "changelog": [
                "v1.1.3 新增 4 大可自由拖动动点 SVG 几何与函数实验室（将军饮马、反比例面积法、三条基本轨迹、折叠与90°旋转）",
                "在线更新检测放宽至 12 秒超时并自动重试，清晰区分超时与离线提示",
                "完整保留 41 考点、17 模型 51 道完整带图例题与 20 道五步剥洋葱重构母题",
            ],
        },
        "packs": [
            {
                "pack_id": "pack_sh_8a_math",
                "title": "上海沪教版八年级上数学资料包（混合加密版）",
                "version": version,
                "sha256": h,
                "url": f"https://github.com/goking81/learnbox-web/releases/tag/v{version}",
                "notes": "41 考点 + 17 压轴模型（51 道完整带图例题）+ 20 道 SymPy 验算五步剥洋葱重构母题",
            }
        ],
    }
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2)
    OUT_MANIFEST.write_text(manifest_text, encoding="utf-8")
    SITE_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    SITE_MANIFEST.write_text(manifest_text, encoding="utf-8")
    print(f"✅ 混合加密合规资料包已生成：{OUT_PACK} ({OUT_PACK.stat().st_size} bytes)")
    print(
        f"   加密分块统计：{enc_kp_cnt}/41 付费考点已加密 | {enc_model_cnt}/17 付费模型已加密（{total_model_ex}/51 例题完整题干，{svg_model_ex} 幅精确 SVG 图） | {enc_q_cnt}/{len(sample_20)} 付费母题已加密"
    )
    print(f"   SHA256={h[:16]}… | 已同步更新 {SITE_MANIFEST} | 0 第三方扫描图 | 0 明文付费内容泄漏")


if __name__ == "__main__":
    build_pack()
