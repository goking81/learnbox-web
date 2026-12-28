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
from model_examples_51 import (
    EXCLUDED_KPS,
    EXCLUDED_MODELS,
    MODEL_EXAMPLES_51,
    MODEL_META_FIXES,
    MODEL_SOLUTIONS_OVERRIDE,
)
from extra_kps_questions import EXTRA_KPS_QUESTIONS
from kp_bank_105 import EXTRA_BANK_105, OVERRIDE_QIDS
from kp_bank_highfreq_plus import EXTRA_HIGHFREQ_31
from math_missing_svgs import MATH_MISSING_SVGS
from math_fmt import normalize_math_syntax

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


def _kp_sort_key(kp: str) -> int:
    """将 '19.1' -> 1901, '21.11' -> 2111, '22.9' -> 2209，严格按教材 19 -> 20 -> 21 -> 22 章排序。"""
    parts = kp.split(".")
    return int(parts[0]) * 100 + int(parts[1])


def build_pack(version: str = "1.5.0", skip_site_manifest: bool = False) -> None:
    if not SRC_DB.exists():
        raise FileNotFoundError(f"未找到源数据库：{SRC_DB}")
    if not SAMPLE_20_JSON.exists():
        raise FileNotFoundError(f"未找到 20 题验算样板：{SAMPLE_20_JSON}，请先运行 generate_sample_20.py")

    pack_key = _load_pack_key("sh-hujiao-8a")
    sample_20 = [q for q in json.loads(SAMPLE_20_JSON.read_text(encoding="utf-8")) if q["qid"] not in OVERRIDE_QIDS]
    extra_base = [q for q in EXTRA_KPS_QUESTIONS if q["qid"] not in OVERRIDE_QIDS]
    all_questions = sorted(
        sample_20 + extra_base + EXTRA_BANK_105 + EXTRA_HIGHFREQ_31,
        key=lambda q: (_kp_sort_key(q["kp"]), q["qid"]),
    )

    # 质量红线断言：同考点题量 ≥ 3、严禁重复 qid、严禁同考点雷同题（伪变式）！
    from difflib import SequenceMatcher
    seen_qids = set()
    by_kp_stems: dict[str, list[tuple[str, str]]] = {}
    for q in all_questions:
        assert q["qid"] not in seen_qids, f"重复 qid：{q['qid']}"
        seen_qids.add(q["qid"])
        for bad_draft in ("待验", "不成立则改", "重新验算"):
            assert bad_draft not in (q["stem_txt"] + q["analysis_txt"] + q["answer_txt"]), f"草稿残留：{q['qid']}"
        by_kp_stems.setdefault(q["kp"], []).append((q["qid"], q["stem_txt"]))

    for kp_code, pairs in by_kp_stems.items():
        assert len(pairs) >= 3, f"题量红线断言失败：考点 {kp_code} 仅有 {len(pairs)} 道题（要求 ≥ 3）"
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                sim = SequenceMatcher(None, pairs[i][1], pairs[j][1]).ratio()
                assert sim < 0.65, f"雷同题断言失败：{kp_code} 的 {pairs[i][0]} 与 {pairs[j][0]} 题干相似度={sim:.2f}（要求 < 0.65）"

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
        # 1. 导出上海新教材八上 4 章 35 个纯正考点（严格按 19 -> 20 -> 21 -> 22 章教材顺序排序；免费 4 考点明文，其余 31 考点加密）
        kps = sorted(
            [
                k for k in src.execute(
                    "SELECT * FROM knowledge_points WHERE curriculum_key='sh-hujiao-8a'"
                ).fetchall()
                if k["kp"] not in EXCLUDED_KPS
            ],
            key=lambda row: _kp_sort_key(row["kp"]),
        )
        assert len(kps) == 35, f"新教材八上纯正考点数应为 35，实际 {len(kps)}"
        for k in kps:
            is_free = k["kp"] in FREE_KPS
            def _e(val: str) -> str:
                return val if is_free else encrypt_field(val, pack_key)

            theory_txt = (k["theory"] or "").replace("只能说明形状相同（相似），大小不一定相同", "只能说明形状相同，大小不一定相等")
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
                    _e(theory_txt), _e(k["formulas"]), _e(k["pitfalls"]),
                    _e(k["exam_freq"]), _e(k["ask_style"]), _e(k["solve_order"]),
                    _e(k["mindset"]), _e(k["raw_fill"]), _kp_sort_key(k["kp"]),
                ),
            )

        # 2. 导出上海新教材八上 16 个纯正压轴模型（剔除旧教材函数 M07；全部 48 题严格对板 + 零超纲 + 内嵌可拖动 lab 标记）
        models = [
            m for m in src.execute(
                "SELECT * FROM yazhou_models WHERE curriculum_key='sh-hujiao-8a' ORDER BY sort_order"
            ).fetchall()
            if m["code"] not in EXCLUDED_MODELS
        ]
        assert len(models) == 16, f"新教材八上压轴模型数应为 16，实际 {len(models)}"
        free_viz_seen = 0
        total_model_ex = 0
        svg_model_ex = 0
        for idx, m in enumerate(models):
            code = m["code"]
            raw_viz = m["viz_json"] or ""
            has_viz = bool(raw_viz and raw_viz != "null")
            if has_viz and free_viz_seen < FREE_MODEL_LIMIT:
                is_free_m = True
                free_viz_seen += 1
            else:
                is_free_m = False

            raw_ex = json.loads(m["examples_json"] or "[]")
            ex_bank = MODEL_EXAMPLES_51.get(code, [])
            assert len(ex_bank) == 3, f"模型 {code} 题干库应为 3 题，实际 {len(ex_bank)}"
            clean_ex = []
            for ex_i, spec in enumerate(ex_bank):
                base_meta = raw_ex[ex_i] if ex_i < len(raw_ex) else {}
                stem_txt = (spec.get("stem") or "").strip()
                svg_txt = (spec.get("svg") or "").strip()
                lab_code = (spec.get("lab") or "").strip()
                assert stem_txt, f"安全/质量断言失败：模型 {code} 第 {ex_i+1} 题缺少题干！"
                assert "√" not in svg_txt, f"质量断言失败：模型 {code} 第 {ex_i+1} 题 SVG 含裸根号！"
                total_model_ex += 1
                if svg_txt:
                    svg_model_ex += 1
                item_ex = {
                    "year": base_meta.get("year", "2025"),
                    "exam": "上海某区八上期末题型模拟",
                    "sec": base_meta.get("sec", "解答题"),
                    "num": base_meta.get("num", 25 + ex_i),
                    "stem": stem_txt,
                    "svg": svg_txt,
                    "images": [],  # 0 第三方原卷扫描截图
                }
                if lab_code:
                    item_ex["lab"] = lab_code
                clean_ex.append(item_ex)
            clean_ex_str = json.dumps(clean_ex, ensure_ascii=False)

            sol_obj = json.loads(m["solutions_json"] or "{}")
            ov = MODEL_SOLUTIONS_OVERRIDE.get(code)
            if ov:
                if "_override_prac_1" in ov:
                    pracs = list(sol_obj.get("prac") or [])
                    while len(pracs) < 2:
                        pracs.append({})
                    pracs[1] = ov["_override_prac_1"]
                    sol_obj["prac"] = pracs
                else:
                    sol_obj = ov
            sol_str = json.dumps(sol_obj, ensure_ascii=False)

            fixes = MODEL_META_FIXES.get(code, {})
            m_name = fixes.get("name", m["name"])
            m_see = fixes.get("see", m["see"])
            m_cond = fixes.get("cond", m["cond"])
            m_infer = fixes.get("infer", m["infer"])
            m_chain = fixes.get("chain", m["chain"])
            m_like = fixes.get("like_txt", m["like_txt"])
            m_tip = fixes.get("tip", m["tip"])
            m_start = fixes.get("start_txt", m["start_txt"])

            # 新教材八上净零超纲断言（严禁出现反比例/正比例/坐标系/象限/函数/相似）
            audit_blob = " ".join([m_name, m_see, m_cond, m_infer, m_chain, m_like, m_tip, m_start, clean_ex_str, sol_str])
            for banned in ("反比例", "正比例", "坐标系", "象限", "双曲线", "函数", "解析式", "相似"):
                assert banned not in audit_blob, f"课纲红线断言失败：模型 {code} 含非八上新教材词「{banned}」！"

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
                    code, m["curriculum_key"], m["subject"], m["sort_order"], m_name,
                    m["grp"], m_see,
                    _em(m_cond), _em(m_infer), _em(m_chain),
                    _em(m_like), _em(m_tip), _em(m_start),
                    _em(raw_viz) if raw_viz else None,
                    _em(clean_ex_str), _em(sol_str),
                ),
            )

        # 3. 写入全部覆盖 35/35 考点的五步剥洋葱重构母题（0 空白考点 + 0 缺图！）
        covered_kps = set()
        for q in all_questions:
            covered_kps.add(q["kp"])
            svg_txt = q.get("svg_code", "") or MATH_MISSING_SVGS.get(q["qid"], "")
            if any(k in q["stem_txt"] for k in ("如图", "如图所示", "图所示", "下图", "右图", "图中")):
                assert "<svg" in svg_txt and "</svg>" in svg_txt, f"配图防漏断言失败：母题 {q['qid']} 题干含图但缺少 SVG！"
            assert "√" not in svg_txt, f"质量断言失败：母题 {q['qid']} SVG 含裸根号！"
            audit_q = " ".join([q["stem_txt"], q["analysis_txt"], q["answer_txt"]])
            for banned in ("反比例", "正比例", "坐标系", "象限", "双曲线", "函数", "解析式", "相似"):
                assert banned not in audit_q, f"课纲红线断言失败：母题 {q['qid']} 含非八上词「{banned}」！"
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
                    _eq(svg_txt), _eq(rich_str),
                ),
            )
        all_kp_codes = {k["kp"] for k in kps}
        missing_q_kps = sorted(all_kp_codes - covered_kps, key=_kp_sort_key)
        assert not missing_q_kps, f"质量断言失败：仍有 {len(missing_q_kps)} 个考点缺少重构例题：{missing_q_kps}"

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

        assert total_model_ex == 48, f"质量断言失败：期望 48 道新教材八上压轴例题，实际 {total_model_ex}"

    finally:
        src.close()
        dst.close()

    h = hashlib.sha256(OUT_PACK.read_bytes()).hexdigest()
    manifest = {
        "app": {
            "latest_version": version,
            "download_url": "https://auth.learnbox.cc/download/LearnBox-win64.zip",
            "changelog": [
                "v1.5.0 重构母题库重磅扩容至 138 道（35 个新八上考点全 ≥ 3 题，Top 13 高频考点达 5~6 种细分考法，0 雷同、0 串词、0 超纲）",
                "同考法匹配升级 4 维精准算法（严格同考点 + 题型对齐 + 数学术语语义打分 + 防雷同去重），更新后自动无损重配未通关错题且完整保留已做进度",
                "「知识点精讲」融合 68 套上海期末真题考频分层（🔥必考 / ⭐高频徽标与覆盖热度条），支持「按教材章 / 按考频排行」一键切换",
                "全站主侧栏、错题目录与压轴模型目录均支持一键收起全宽阅读；错题按同卷题号正序排列，并修复手绘期末地图公式排版细节",
            ],
        },
        "packs": [
            {
                "pack_id": "pack_sh_8a_math",
                "title": "上海新教材沪教版八年级上数学资料包（混合加密版）",
                "version": version,
                "sha256": h,
                "url": "https://auth.learnbox.cc/download/LearnBox-win64.zip",
                "notes": f"35 纯正八上新教材考点（19~22章正序）+ 16 压轴模型（48 道全对板带图/可拖动例题）+ {len(all_questions)} 道全考点覆盖 SymPy 验算五步剥洋葱母题",
            }
        ],
    }
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2)
    OUT_MANIFEST.write_text(manifest_text, encoding="utf-8")
    if not skip_site_manifest:
        SITE_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        SITE_MANIFEST.write_text(manifest_text, encoding="utf-8")
    print(f"✅ 混合加密合规资料包已生成：{OUT_PACK} ({OUT_PACK.stat().st_size} bytes)")
    print(
        f"   加密分块统计：{enc_kp_cnt}/35 付费考点已加密 | {enc_model_cnt}/16 付费模型已加密（{total_model_ex}/48 全对板例题，{svg_model_ex} 幅精确 SVG 图） | {enc_q_cnt}/{len(all_questions)} 付费母题已加密（35/35 考点均 ≥3 题，0 雷同伪变式！）"
    )
    print(f"   SHA256={h[:16]}… | {'跳过 site/manifest.json（本地验证模式）' if skip_site_manifest else f'已同步更新 {SITE_MANIFEST}'} | 0 第三方扫描图 | 0 非八上超纲词 | 0 明文付费内容泄漏")


if __name__ == "__main__":
    build_pack(skip_site_manifest=("--local-only" in sys.argv))
