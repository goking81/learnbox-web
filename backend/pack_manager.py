# -*- coding: utf-8 -*-
"""三层架构 · 学科资料包热更新与自动备份模块。

设计原则：
1. 资料包（packs/*.db）只含只读学科内容：knowledge_points、yazhou_models、questions、pack_meta。
2. 用户数据（user_data/learnbox.db）保存：families、students、ai_configs、exams、uploads、mistakes、attempts。
3. 每次应用新资料包或热更新前，自动在 user_data/backups/ 生成时间戳 .bak 备份；
   合并时严格只更新学科内容表，绝不覆盖或清空任何用户错题与打卡记录！
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from config import APP_VERSION, IS_FROZEN, PACKS_DIR, UPDATE_MANIFEST_URL
from db import db_session, init_db
from tenant_ctx import get_backups_dir, get_db_path, get_pack_state_file


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def backup_user_db(reason: str = "pre_pack_update") -> Optional[Path]:
    """升级或热更前自动备份用户数据库到 user_data/backups/*.bak。"""
    dbp = get_db_path()
    if not dbp.exists():
        return None
    bdir = get_backups_dir()
    bdir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = bdir / f"learnbox_{ts}_{reason}.db.bak"
    shutil.copy2(dbp, dst)
    # 仅保留最近 10 份备份防止磁盘膨胀
    baks = sorted(bdir.glob("*.db.bak"), key=lambda p: p.stat().st_mtime, reverse=True)
    for old in baks[10:]:
        old.unlink(missing_ok=True)
    return dst


def _load_pack_state() -> Dict[str, Any]:
    psf = get_pack_state_file()
    if psf.exists():
        try:
            return json.loads(psf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"packs": {}}


def _save_pack_state(state: Dict[str, Any]) -> None:
    psf = get_pack_state_file()
    psf.parent.mkdir(parents=True, exist_ok=True)
    psf.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def read_pack_meta(pack_db_path: Path) -> Dict[str, Any]:
    conn = sqlite3.connect(str(pack_db_path))
    conn.row_factory = sqlite3.Row
    try:
        meta = {}
        try:
            for r in conn.execute("SELECT k, v FROM pack_meta").fetchall():
                meta[r["k"]] = r["v"]
        except sqlite3.OperationalError:
            pass
        kp_cnt = conn.execute("SELECT COUNT(*) FROM knowledge_points").fetchone()[0]
        m_cnt = conn.execute("SELECT COUNT(*) FROM yazhou_models").fetchone()[0]
        q_cnt = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        sub = meta.get("subject", "")
        if not sub:
            row_sub = conn.execute("SELECT DISTINCT subject FROM knowledge_points LIMIT 1").fetchone()
            sub = row_sub[0] if row_sub else "数学"
        return {
            "pack_id": meta.get("pack_id", pack_db_path.stem),
            "version": meta.get("version", "1.0.0"),
            "curriculum_key": meta.get("curriculum_key", "sh-hujiao-8a"),
            "subject": sub,
            "title": meta.get("title", f"上海新教材八年级上{sub}资料包"),
            "built_at": meta.get("built_at", ""),
            "kp_count": kp_cnt,
            "model_count": m_cnt,
            "question_count": q_cnt,
            "sha256": file_sha256(pack_db_path),
        }
    finally:
        conn.close()


def apply_pack_file(pack_db_path: Path, expected_sha256: str = "") -> Dict[str, Any]:
    """将合规资料包合并写入本机工作库（自动备份 .bak，绝不动用户错题/打卡/API Key）。"""
    if not pack_db_path.is_file():
        raise FileNotFoundError(f"资料包不存在：{pack_db_path}")

    actual_sha = file_sha256(pack_db_path)
    if expected_sha256 and actual_sha.lower() != expected_sha256.lower():
        raise ValueError("资料包 SHA-256 校验不一致，已拒绝加载以保护数据安全。")

    init_db()
    meta = read_pack_meta(pack_db_path)
    bak_path = backup_user_db(f"pack_{meta['version']}")

    src = sqlite3.connect(str(pack_db_path))
    src.row_factory = sqlite3.Row
    try:
        kps = [dict(r) for r in src.execute("SELECT * FROM knowledge_points").fetchall()]
        models = [dict(r) for r in src.execute("SELECT * FROM yazhou_models").fetchall()]
        questions = [dict(r) for r in src.execute("SELECT * FROM questions").fetchall()]
    finally:
        src.close()

    with db_session() as conn:
        # 清理当前学段+当前学科中已从新版资料包淘汰的旧考点/旧模型/旧题（绝不动其他学科，也绝不动用户错题/打卡/档案！）
        cur_ck = meta.get("curriculum_key", "sh-hujiao-8a")
        cur_sub = meta.get("subject") or (kps[0]["subject"] if kps else "数学")
        valid_kps = [k["kp"] for k in kps]
        valid_models = [m["code"] for m in models]
        valid_qids = [q["qid"] for q in questions]
        if valid_kps:
            ph = ",".join("?" for _ in valid_kps)
            conn.execute(
                f"DELETE FROM knowledge_points WHERE curriculum_key=? AND subject=? AND kp NOT IN ({ph})",
                [cur_ck, cur_sub, *valid_kps],
            )
        if valid_models:
            ph = ",".join("?" for _ in valid_models)
            conn.execute(
                f"DELETE FROM yazhou_models WHERE curriculum_key=? AND subject=? AND code NOT IN ({ph})",
                [cur_ck, cur_sub, *valid_models],
            )
        if valid_qids:
            ph = ",".join("?" for _ in valid_qids)
            conn.execute(
                f"DELETE FROM questions WHERE curriculum_key=? AND subject=? AND qid NOT IN ({ph})",
                [cur_ck, cur_sub, *valid_qids],
            )

        for k in kps:
            conn.execute(
                """INSERT INTO knowledge_points
                (curriculum_key, subject, kp, chapter, name, covers, q_count, level,
                 one_liner, theory, formulas, pitfalls, exam_freq, ask_style, solve_order, mindset, raw_fill, sort_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(curriculum_key, subject, kp) DO UPDATE SET
                  chapter=excluded.chapter, name=excluded.name, covers=excluded.covers,
                  q_count=excluded.q_count, level=excluded.level, one_liner=excluded.one_liner,
                  theory=excluded.theory, formulas=excluded.formulas, pitfalls=excluded.pitfalls,
                  exam_freq=excluded.exam_freq, ask_style=excluded.ask_style, solve_order=excluded.solve_order,
                  mindset=excluded.mindset, raw_fill=excluded.raw_fill, sort_order=excluded.sort_order""",
                (
                    k["curriculum_key"], k["subject"], k["kp"], k["chapter"], k["name"],
                    k["covers"], k["q_count"], k["level"], k["one_liner"], k["theory"],
                    k["formulas"], k["pitfalls"], k["exam_freq"], k["ask_style"],
                    k["solve_order"], k["mindset"], k["raw_fill"], k["sort_order"],
                ),
            )
        for m in models:
            conn.execute(
                """INSERT INTO yazhou_models
                (code, curriculum_key, subject, sort_order, name, grp, see, cond, infer,
                 chain, like_txt, tip, start_txt, viz_json, examples_json, solutions_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                  curriculum_key=excluded.curriculum_key, sort_order=excluded.sort_order,
                  name=excluded.name, grp=excluded.grp, see=excluded.see, cond=excluded.cond,
                  infer=excluded.infer, chain=excluded.chain, like_txt=excluded.like_txt,
                  tip=excluded.tip, start_txt=excluded.start_txt, viz_json=excluded.viz_json,
                  examples_json=excluded.examples_json, solutions_json=excluded.solutions_json""",
                (
                    m["code"], m["curriculum_key"], m["subject"], m["sort_order"], m["name"],
                    m["grp"], m["see"], m["cond"], m["infer"], m["chain"], m["like_txt"],
                    m["tip"], m["start_txt"], m["viz_json"], m["examples_json"], m["solutions_json"],
                ),
            )
        for q in questions:
            conn.execute(
                """INSERT INTO questions
                (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
                 stem_txt, analysis_txt, answer_txt, svg_code, rich_json, q_images_json, sol_images_json, raw_images_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(qid) DO UPDATE SET
                  kp=excluded.kp, kp_name=excluded.kp_name, year=excluded.year, exam=excluded.exam,
                  section=excluded.section, pos=excluded.pos, num=excluded.num,
                  stem_txt=excluded.stem_txt, analysis_txt=excluded.analysis_txt,
                  answer_txt=excluded.answer_txt, svg_code=excluded.svg_code,
                  rich_json=excluded.rich_json,
                  q_images_json=excluded.q_images_json,
                  sol_images_json=excluded.sol_images_json, raw_images_json=excluded.raw_images_json""",
                (
                    q["qid"], q["curriculum_key"], q["subject"], q["kp"], q["kp_name"],
                    q["year"], q["exam"], q["section"], q["pos"], q["num"],
                    q["stem_txt"], q["analysis_txt"], q["answer_txt"], q.get("svg_code", ""),
                    q.get("rich_json", ""),
                    q["q_images_json"], q["sol_images_json"], q["raw_images_json"],
                ),
            )

    state = _load_pack_state()
    state["packs"][meta["pack_id"]] = {
        "version": meta["version"],
        "sha256": actual_sha,
        "subject": meta.get("subject", "数学"),
        "title": meta["title"],
        "applied_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "kp_count": len(kps),
        "model_count": len(models),
        "question_count": len(questions),
    }
    _save_pack_state(state)
    return {
        "ok": True,
        "meta": meta,
        "backup": str(bak_path) if bak_path else "",
    }


def sync_local_packs_on_startup() -> List[Dict[str, Any]]:
    """启动时自动扫描 packs/*.db：首次启动或发现新版 SHA-256 时自动热合并（多学科隔离，不覆写用户数据）。"""
    if not PACKS_DIR.exists():
        return []
    state = _load_pack_state()
    applied = []
    for p in sorted(PACKS_DIR.glob("*.db")):
        try:
            meta = read_pack_meta(p)
            sha = meta["sha256"]
            pid = meta["pack_id"]
            sub = meta.get("subject", "数学")
            prev = state.get("packs", {}).get(pid)
            # 若本学科尚未导入任何考点，或资料包哈希已更新，则执行安全合并
            with db_session() as conn:
                kp_cnt = conn.execute(
                    "SELECT COUNT(*) FROM knowledge_points WHERE subject=?", (sub,)
                ).fetchone()[0]
            if kp_cnt == 0 or (prev is None) or (prev.get("sha256") != sha):
                res = apply_pack_file(p)
                applied.append(res["meta"])
        except Exception as exc:
            applied.append({"pack": p.name, "error": str(exc)})
    return applied


def get_installed_packs() -> Dict[str, Any]:
    return _load_pack_state().get("packs", {})


def _ver_tuple(v: str) -> tuple:
    nums = []
    for part in (v or "0.0.0").split("."):
        try:
            nums.append(int(part))
        except ValueError:
            nums.append(0)
    return tuple(nums)


async def check_remote_updates() -> Dict[str, Any]:
    """联网检查新版桌面程序与学科资料包热更新（12 秒超时 + 自动重试 1 次，离线静默降级不报错）。"""
    installed = get_installed_packs()
    result: Dict[str, Any] = {
        "online": False,
        "is_desktop": IS_FROZEN,
        "app_version": APP_VERSION,
        "app_update_available": False,
        "latest_app_version": APP_VERSION,
        "app_download_url": "",
        "app_sha256": "",
        "app_size_bytes": 0,
        "app_changelog": [],
        "installed_packs": installed,
        "pack_updates": [],
        "message": "当前处于离线状态，本地资料包可正常离线使用。",
    }
    if not UPDATE_MANIFEST_URL:
        result["message"] = "更新清单地址未配置，本地离线版可正常使用。"
        return result

    last_err: Optional[Exception] = None
    resp = None
    timeout = httpx.Timeout(12.0, connect=8.0)
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
                resp = await client.get(
                    UPDATE_MANIFEST_URL,
                    headers={"Cache-Control": "no-cache", "User-Agent": f"LearnBox/{APP_VERSION}"},
                )
            last_err = None
            break
        except Exception as exc:
            last_err = exc
            if attempt == 0:
                continue

    if last_err is not None or resp is None:
        if isinstance(last_err, httpx.TimeoutException):
            result["message"] = "连接更新服务超时，请稍后重试（本地离线资料包完全不受影响）。"
        elif isinstance(last_err, (httpx.ConnectError, httpx.NetworkError)):
            result["message"] = "当前处于离线状态或暂无法连接更新服务器，本地资料包可正常离线使用。"
        else:
            err_name = type(last_err).__name__ if last_err else "UnknownError"
            result["message"] = f"暂未能完成在线检测（{err_name}），请稍后重试，本地离线功能不受影响。"
        return result

    try:
        if resp.status_code != 200:
            result["message"] = f"更新服务暂时响应异常（HTTP {resp.status_code}），请稍后重试，本地离线版运行正常。"
            return result
        manifest = resp.json()
        result["online"] = True
        latest_app = manifest.get("app", {}).get("latest_version", APP_VERSION)
        result["latest_app_version"] = latest_app
        result["app_download_url"] = manifest.get("app", {}).get("download_url", "")
        result["app_sha256"] = manifest.get("app", {}).get("sha256", "")
        result["app_size_bytes"] = int(manifest.get("app", {}).get("size_bytes") or 0)
        result["app_changelog"] = manifest.get("app", {}).get("changelog", [])
        result["app_update_available"] = _ver_tuple(latest_app) > _ver_tuple(APP_VERSION)

        for pk in manifest.get("packs", []):
            pid = pk.get("pack_id", "")
            cur_v = installed.get(pid, {}).get("version", "0.0.0")
            if _ver_tuple(pk.get("version", "0.0.0")) > _ver_tuple(cur_v):
                result["pack_updates"].append(
                    {
                        "pack_id": pid,
                        "title": pk.get("title", pid),
                        "current_version": cur_v,
                        "latest_version": pk.get("version"),
                        "url": pk.get("url", ""),
                        "sha256": pk.get("sha256", ""),
                        "notes": pk.get("notes", ""),
                    }
                )
        result["message"] = (
            "发现可用更新！"
            if (result["app_update_available"] or result["pack_updates"])
            else "当前客户端与学科资料包均为最新版本。"
        )
    except Exception:
        result["message"] = "更新清单解析失败，请稍后重试，本地离线版运行正常。"
    return result
