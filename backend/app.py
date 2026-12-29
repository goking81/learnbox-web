# -*- coding: utf-8 -*-
"""学径（LearnBox）Web 学习工作台 · FastAPI 后端服务。"""
import asyncio
import io
import json
import os
import random
import re
import shutil
import socket
import sqlite3
import time
import uuid
import zipfile
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import (
    APP_VERSION,
    DEFAULT_CHEMISTRY_FORBIDDEN_RULES,
    DEFAULT_CHINESE_FORBIDDEN_RULES,
    DEFAULT_ENGLISH_FORBIDDEN_RULES,
    DEFAULT_FORBIDDEN_RULES,
    DEFAULT_PHYSICS_FORBIDDEN_RULES,
    FRONTEND_DIST_DIR,
    IS_FROZEN,
    LICENSE_SERVER_URL,
    PACKS_DIR,
    QIMG_CACHE_DIR,
    SOURCE_WORKBUDDY_DIR,
)
from tenant_ctx import (
    SESSION_COOKIE_NAME,
    SESSION_TTL_SECONDS,
    cloud_device_id_for_code,
    current_space,
    get_cropped_dir,
    get_data_dir,
    get_db_path,
    get_master_key_file,
    get_pack_state_file,
    get_space_init_lock,
    get_tenant_dir_for_space,
    get_upload_dir,
    is_cloud_mode,
    is_space_initialized,
    mark_space_initialized,
    normalize_code,
    reset_tenant_context,
    set_tenant_context,
    sign_qr_login_token,
    sign_session_cookie,
    upsert_license_space,
    verify_passcode,
    verify_qr_login_token,
    verify_session_cookie,
)
from crypto import decrypt_secret, encrypt_secret, mask_secret
from db import db_session, init_db, now_iso
from image_ops import (
    crop_box_normalized,
    detect_exam_orientations_batch,
    normalize_ai_box,
    normalize_uploaded_photo,
    rotate_box_cw,
    rotate_image_inplace,
    snap_and_check_box,
    split_question_and_answer,
)
from license_mgr import (
    activate_license,
    can_upload_mistake,
    deactivate_license,
    get_device_id,
    get_free_kps,
    get_license_status,
    get_pack_key,
    get_saved_license_token,
    is_kp_unlocked,
    is_model_unlocked,
    try_silent_renew,
)
from llm_client import (
    _normalize_base_url,
    analyze_exam_image,
    analyze_exam_image_via_promo,
    check_guard,
    fetch_models,
    fetch_promo_quota,
    test_connection,
)
from math_engine import SUPPORTED_ALGEBRA_KPS, generate_practice_question
from pack_crypto import decrypt_field
from pack_manager import (
    apply_pack_file,
    backup_user_db,
    check_remote_updates,
    get_installed_packs,
    sync_local_packs_on_startup,
)
from self_updater import (
    apply_staged_app_update,
    get_update_status,
    start_app_download,
    start_pack_hot_update,
)

app = FastAPI(title="LearnBox K12 学习工作台 API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _ensure_space_initialized(space_id: str) -> None:
    if is_space_initialized(space_id):
        return
    lk = get_space_init_lock(space_id)
    with lk:
        if is_space_initialized(space_id):
            return
        init_db()
        sync_local_packs_on_startup()
        mark_space_initialized(space_id)


_CLOUD_PUBLIC_API_PATHS = {
    "/api/health",
    "/api/cloud/status",
    "/api/cloud/login",
    "/api/cloud/qr-login",
    "/api/cloud/logout",
}


def _apply_api_no_store(path: str, resp: Response) -> Response:
    if path.startswith("/api/") and not path.startswith("/api/media/"):
        if "cache-control" not in resp.headers:
            resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return resp


@app.middleware("http")
async def _cloud_tenant_middleware(request: Request, call_next):
    path = request.url.path
    if not is_cloud_mode():
        resp = await call_next(request)
        return _apply_api_no_store(path, resp)

    if not path.startswith("/api/") or path in _CLOUD_PUBLIC_API_PATHS:
        resp = await call_next(request)
        return _apply_api_no_store(path, resp)

    token = request.cookies.get(SESSION_COOKIE_NAME) or request.headers.get("x-learnbox-space-token") or ""
    meta = verify_session_cookie(token)
    if not meta:
        return _apply_api_no_store(
            path,
            JSONResponse(
                status_code=401,
                content={"detail": "请先输入家庭专属空间口令登录", "cloud_auth_required": True},
            ),
        )

    tdir = get_tenant_dir_for_space(meta["space_id"])
    ctx_tokens = set_tenant_context(tdir, meta)
    try:
        _ensure_space_initialized(meta["space_id"])
        resp = await call_next(request)
        return _apply_api_no_store(path, resp)
    finally:
        reset_tenant_context(ctx_tokens)


@app.on_event("startup")
def _startup():
    if is_cloud_mode():
        print("[startup] 云端多家庭口令隔离模式（LEARNBOX_CLOUD_MODE=1）已启动，各家庭空间将在首次访问时按需初始化。")
        return
    init_db()
    applied = sync_local_packs_on_startup()
    try:
        with db_session() as conn:
            _dedup_exact_mistakes(conn)
            if applied:
                lic = get_license_status()
                pk = get_pack_key("sh-hujiao-8a") if lic.get("activated") else None
                _rematch_unpassed_mistakes_lossless(conn, pack_key=pk)
    except Exception as exc:
        print(f"[startup] post-init maintenance failed: {exc}")


class CloudLoginIn(BaseModel):
    passcode: str


class CloudQrLoginIn(BaseModel):
    token: str


@app.get("/api/cloud/status")
def cloud_status(request: Request):
    if not is_cloud_mode():
        return {"cloud_mode": False, "authenticated": True, "space": None}
    token = request.cookies.get(SESSION_COOKIE_NAME) or request.headers.get("x-learnbox-space-token") or ""
    meta = verify_session_cookie(token)
    if not meta:
        return {"cloud_mode": True, "authenticated": False, "space": None}
    return {
        "cloud_mode": True,
        "authenticated": True,
        "space": {
            "space_id": meta["space_id"],
            "label": meta.get("label", ""),
            "code_masked": meta.get("code_masked", ""),
            "full_unlock": bool(meta.get("full_unlock")),
        },
    }


@app.post("/api/cloud/login")
async def cloud_login(body: CloudLoginIn, request: Request, response: Response):
    if not is_cloud_mode():
        return {"ok": True, "cloud_mode": False}

    raw_input = (body.passcode or "").strip()
    if not raw_input:
        raise HTTPException(400, "请输入激活码或家庭专属口令")

    # 通道 1：优先匹配本地管理员手动创建的专属口令（如 LBX-HOME-...）
    # 注意：通过桌面激活码一码两用开通的空间（source == "license_code"），每次登录仍实时走 auth.learnbox.cc 复核状态与防吊销！
    meta = verify_passcode(raw_input)
    if meta and meta.get("source") == "license_code":
        meta = None

    # 通道 2：一码两用！直接支持桌面版激活码（不区分大小写，自动容错空格、全角与省略连字符）
    if not meta:
        norm_code = normalize_code(raw_input)
        # 若格式符合标准激活码（含连字符且长度>=8），向授权网关校验
        if "-" in norm_code and len(norm_code) >= 8:
            import httpx
            from license_mgr import verify_signed_token

            dev_id = cloud_device_id_for_code(norm_code)
            try:
                async with httpx.AsyncClient(timeout=12.0) as client:
                    auth_resp = await client.post(
                        f"{LICENSE_SERVER_URL}/v1/activate",
                        json={"code": norm_code, "device_id": dev_id, "app_version": f"{APP_VERSION}-cloud"},
                    )
                auth_data = auth_resp.json() if auth_resp.content else {}
            except Exception as exc:
                raise HTTPException(502, f"连接激活码校验服务失败，请稍后重试：{exc}")

            if auth_resp.status_code != 200 or not auth_data.get("token"):
                err_txt = auth_data.get("error") or auth_data.get("message") or "激活码无效、已停用或已达到设备绑定上限"
                raise HTTPException(401, err_txt)

            ok_sig, payload, sig_msg = verify_signed_token(auth_data["token"], dev_id)
            if not ok_sig:
                raise HTTPException(401, f"激活码凭证校验未通过：{sig_msg}")

            try:
                meta = upsert_license_space(
                    norm_code=norm_code,
                    token=auth_data["token"],
                    offline_until=str(auth_data.get("offline_until") or payload.get("offline_until") or ""),
                    devices_used=int(auth_data.get("devices_used") or 1),
                    max_devices=int(auth_data.get("max_devices") or 2),
                )
            except PermissionError as exc:
                raise HTTPException(403, str(exc))

    if not meta:
        raise HTTPException(401, "激活码或口令无效/已停用，请核对字母与数字是否输入有误（不区分大小写，已自动忽略空格与横杠差异）")

    tdir = get_tenant_dir_for_space(meta["space_id"])
    ctx_tokens = set_tenant_context(tdir, meta)
    try:
        _ensure_space_initialized(meta["space_id"])
    finally:
        reset_tenant_context(ctx_tokens)

    session_tok = sign_session_cookie(meta["space_id"], meta["code_hash"])
    is_https = (
        request.url.scheme == "https"
        or request.headers.get("x-forwarded-proto", "").lower() == "https"
    )
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_tok,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        samesite="lax",
        secure=is_https,
        path="/",
    )
    return {
        "ok": True,
        "space": {
            "space_id": meta["space_id"],
            "label": meta.get("label", ""),
            "code_masked": meta.get("code_masked", ""),
            "full_unlock": bool(meta.get("full_unlock")),
        },
    }


@app.post("/api/cloud/qr-login")
async def cloud_qr_login(body: CloudQrLoginIn, request: Request, response: Response):
    """云端同家庭扫码免重登：校验 10 分钟有效的短期签名令牌并直接种下 30 天家庭空间 Cookie。"""
    if not is_cloud_mode():
        return {"ok": True, "cloud_mode": False}
    meta = verify_qr_login_token(body.token or "")
    if not meta:
        raise HTTPException(401, "扫码免登链接已过期（超过 10 分钟）或空间已停用，请刷新电脑端二维码后重扫")

    tdir = get_tenant_dir_for_space(meta["space_id"])
    ctx_tokens = set_tenant_context(tdir, meta)
    try:
        _ensure_space_initialized(meta["space_id"])
    finally:
        reset_tenant_context(ctx_tokens)

    session_tok = sign_session_cookie(meta["space_id"], meta["code_hash"])
    is_https = (
        request.url.scheme == "https"
        or request.headers.get("x-forwarded-proto", "").lower() == "https"
    )
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_tok,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        samesite="lax",
        secure=is_https,
        path="/",
    )
    return {
        "ok": True,
        "space": {
            "space_id": meta["space_id"],
            "label": meta.get("label", ""),
            "code_masked": meta.get("code_masked", ""),
            "full_unlock": bool(meta.get("full_unlock")),
        },
    }


@app.post("/api/cloud/logout")
def cloud_logout(response: Response):
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"ok": True}


@app.get("/api/health")
def health_check():
    return {
        "ok": True,
        "app_version": APP_VERSION,
        "is_desktop": IS_FROZEN,
        "cloud_mode": is_cloud_mode(),
        "packs": {} if is_cloud_mode() else get_installed_packs(),
    }


def _sanitize_kp_code(
    conn,
    curriculum_key: str,
    subject: str,
    raw_kp: str,
    kaofa: str = "",
    stem_txt: str = "",
    wrong_txt: str = "",
) -> str:
    """校验并自动纠偏 AI 识别的考点编号，杜绝 2.1 / 2.2 / 27.3 等非法章节号导致同考法 0 题与热力图漏红圈。"""
    sub = _norm_subject(subject)
    rows = conn.execute(
        "SELECT kp, name, one_liner FROM knowledge_points WHERE curriculum_key=? AND subject=? ORDER BY sort_order",
        (curriculum_key, sub),
    ).fetchall()
    if not rows:
        return str(raw_kp or "").strip()
    valid_map = {r["kp"]: r for r in rows}
    rk = str(raw_kp or "").strip()
    if rk in valid_map:
        return rk
    # 1) 剥离 AI 偶尔附带的中文说明（如 "21.6 韦达定理" -> "21.6"）
    m_code = re.match(r"^(\d+(?:\.\d+)+)", rk)
    if m_code and m_code.group(1) in valid_map:
        return m_code.group(1)

    # 2) 按 kaofa + raw_kp + stem_txt + wrong_txt 做语义关键词精准映射
    hay = f"{kaofa} {rk} {stem_txt} {wrong_txt}".lower()

    if sub == "数学":
        # 上海沪教新八上高准确率规则优先（覆盖全部常见 AI 误标场景）
        math_rules = [
            ("19.3", ("无理数", "实数分类", "无限不循环", "有理数与无理数")),
            ("19.2", ("立方根", "三次方根", "开立方")),
            ("19.1", ("算术平方根", "平方根", "小数点移动规律", "小数点位移")),
            ("19.5", ("精确度", "有效数字", "近似数", "科学记数法")),
            ("19.6", ("实数大小比较", "实数估算", "无理数估算")),
            ("20.4", ("分母有理化", "有理化因式", "比较二次根式大小")),
            ("20.2", ("最简二次根式",)),
            ("20.3", ("同类二次根式",)),
            ("20.7", ("混合运算", "二次根式除法", "二次根式乘法", "含根号系数", "不等式")),
            ("20.1", ("二次根式的概念", "二次根式的化简", "含字母二次根式", "二次根式有意义", "被开方数")),
            ("21.10", ("实数范围内分解因式", "实数范围内因式分解", "实数范围因式分解")),
            ("21.6", ("韦达定理", "根与系数", "倍根方程", "方根方程", "看错一次项", "看错常数项")),
            ("21.5", ("判别式", "两个不相等的实数根", "有两个实数根", "没有实数根", "δ")),
            ("21.3", ("配方法", "二次三项式的配方", "配方")),
            ("21.4", ("求根公式", "公式法", "直接开平方")),
            ("21.2", ("因式分解法", "十字相乘", "提公因式法解")),
            ("21.1", ("一元二次方程的定义", "二次项系数不为0", "方程根的定义")),
            ("21.8", ("应用题", "工程问题", "增长率", "面积问题", "利润问题", "分式方程应用")),
            ("22.1", ("斜边中线", "斜边上的中线", "30°", "含30度")),
            ("22.5", ("角平分线", "内心", "到两边距离相等")),
            ("22.6", ("直角三角形全等", "hl")),
            ("22.7", ("垂直平分线", "中垂线")),
            ("22.9", ("轨迹", "将军饮马", "最短路径", "旋转", "尺规作图")),
            ("22.8", ("等腰三角形", "等边三角形", "三线合一")),
            ("22.3", ("勾股定理", "赵爽弦图", "折叠", "翻折", "剪拼", "面积守恒", "直角三角形")),
        ]
        for target_kp, kws in math_rules:
            if target_kp in valid_map and any(kw in hay for kw in kws):
                return target_kp

    # 3) 通用多学科兜底：按合法考点名称 + 一句话速记的 2-gram 词重合度打分
    best_kp = rows[0]["kp"]
    best_score = -1
    for r in rows:
        name = str(r["name"] or "").lower()
        liner = str(r["one_liner"] or "").lower()
        score = 0
        # 拆出中文词片段与英文词
        for tok in re.findall(r"[\u4e00-\u9fff]{2,}|[a-z0-9_]{2,}", name):
            if tok in hay:
                score += 6
            else:
                for j in range(len(tok) - 1):
                    if tok[j : j + 2] in hay:
                        score += 2
        for tok in re.findall(r"[\u4e00-\u9fff]{2,}", liner):
            if tok in hay:
                score += 1
        if score > best_score:
            best_score = score
            best_kp = r["kp"]
    return best_kp


def _norm_subject(subject: Optional[str] = None) -> str:
    s = str(subject or "数学").strip()
    if "语文" in s:
        return "语文"
    if "英语" in s or "英文" in s:
        return "英语"
    if "化学" in s:
        return "化学"
    if "物理" in s:
        return "物理"
    return "数学"


def _daily_plan_key(today: str, subject: str = "数学") -> str:
    sub = _norm_subject(subject)
    return today if sub == "数学" else f"{today}::{sub}"


def _student_forbidden_rules(stu_row, subject: str = "数学") -> List[str]:
    sub = _norm_subject(subject)
    if sub == "物理":
        raw = ""
        try:
            raw = stu_row["physics_forbidden_rules_json"] or ""
        except Exception:
            raw = ""
        if raw:
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return list(DEFAULT_PHYSICS_FORBIDDEN_RULES)
    if sub == "化学":
        raw = ""
        try:
            raw = stu_row["chemistry_forbidden_rules_json"] or ""
        except Exception:
            raw = ""
        if raw:
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return list(DEFAULT_CHEMISTRY_FORBIDDEN_RULES)
    if sub == "英语":
        raw = ""
        try:
            raw = stu_row["english_forbidden_rules_json"] or ""
        except Exception:
            raw = ""
        if raw:
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return list(DEFAULT_ENGLISH_FORBIDDEN_RULES)
    if sub == "语文":
        raw = ""
        try:
            raw = stu_row["chinese_forbidden_rules_json"] or ""
        except Exception:
            raw = ""
        if raw:
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return list(DEFAULT_CHINESE_FORBIDDEN_RULES)
    try:
        return json.loads(stu_row["forbidden_rules_json"] or "[]")
    except Exception:
        return list(DEFAULT_FORBIDDEN_RULES)


def _student_grade_label(stu_row, subject: str = "数学") -> str:
    sub = _norm_subject(subject)
    if sub == "物理":
        tb = "沪科版新教材"
    elif sub == "语文":
        tb = "统编五四新教材"
    elif sub in ("化学", "英语"):
        tb = "沪教新教材"
    else:
        tb = stu_row["textbook"] or "沪教版"
    return f"{stu_row['region']}{tb}{stu_row['grade_term']}{sub}"


_UNIT = r"(cm|mm|m|km|m/s|km/h|g|kg|N|Hz|dB|s|米|厘米|千米|个|条|人|岁|元|万元|升|秒|分|小时|天|%|°|度)?"


def answer_text_safe(a: str) -> bool:
    s = (a or "").strip()
    if not s or "\n" in s or len(s) > 12:
        return False
    if re.fullmatch(r"[A-D]", s):
        return True
    return bool(re.fullmatch(r"[−\-]?\d+(\.\d+)?\s*" + _UNIT, s))


def _ensure_cropped_question_urls(q_row: dict) -> Tuple[List[str], List[str]]:
    r"""确保真题返回不含【答案】的纯题目图与解析图（未缓存时按需实时切图并存到 D:\LearnBox-Web\data\qimg_cache）。"""
    q_imgs = json.loads(q_row.get("q_images_json") or "[]")
    sol_imgs = json.loads(q_row.get("sol_images_json") or "[]")
    if q_imgs and all(("/题图缓存/" in u or "/qimg_cache/" in u or "/private_raw_phy_imgs/" in u or "/private_raw_chem_imgs/" in u or "/private_raw_eng_imgs/" in u or "/private_raw_cn_imgs/" in u) for u in q_imgs):
        return q_imgs, sol_imgs

    raw_imgs = json.loads(q_row.get("raw_images_json") or "[]")
    qid = q_row["qid"]
    out_q, out_s = [], list(sol_imgs)
    math_dir = SOURCE_WORKBUDDY_DIR / "八上数学考点分析"
    for idx, rel in enumerate(raw_imgs):
        if re.search(r"_b\.[a-z]+$", rel):
            continue
        tag = f"{qid}_{idx+1}" if idx else qid
        q_dst = QIMG_CACHE_DIR / f"{tag}.jpg"
        s_dst = QIMG_CACHE_DIR / f"{tag}_sol.jpg"
        ok_q, ok_s = split_question_and_answer(math_dir / rel, q_dst, s_dst)
        if ok_q:
            out_q.append(f"/api/media/data/qimg_cache/{q_dst.name}")
        if ok_s and f"/api/media/data/qimg_cache/{s_dst.name}" not in out_s:
            out_s.insert(0, f"/api/media/data/qimg_cache/{s_dst.name}")
    return (out_q or q_imgs), out_s


def _open_private_raw_db(subject: str = "数学") -> Optional[sqlite3.Connection]:
    """打开本机私人历年原卷只读索引库（云端托管模式严禁加载本机私人池，公发版不存在时静默返回 None）。"""
    if is_cloud_mode():
        return None
    sub = _norm_subject(subject)
    if sub == "物理":
        fname = "private_raw_sh_8a_physics.db"
    elif sub == "化学":
        fname = "private_raw_sh_8a_chemistry.db"
    elif sub == "英语":
        fname = "private_raw_sh_8a_english.db"
    elif sub == "语文":
        fname = "private_raw_sh_8a_chinese.db"
    else:
        fname = "private_raw_sh_8a.db"
    p = get_data_dir() / fname
    if not p.is_file():
        return None
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _private_raw_kp_counts(subject: str = "数学") -> Dict[str, int]:
    rconn = _open_private_raw_db(subject)
    if not rconn:
        return {}
    try:
        return {
            r[0]: int(r[1])
            for r in rconn.execute("SELECT kp, COUNT(*) FROM raw_questions GROUP BY kp").fetchall()
        }
    except Exception:
        return {}
    finally:
        rconn.close()


def _format_raw_question(row) -> Dict[str, Any]:
    """格式化本机私人原卷真题：强制走自动切题图管线（纯题目图 + 可折叠原卷解析图），屏蔽残缺 PDF OCR 文本。"""
    d = dict(row)
    q_imgs, sol_imgs = _ensure_cropped_question_urls(d)
    ans = (d.get("answer_txt") or "").strip()
    return {
        "qid": d["qid"],
        "kp": d["kp"],
        "kp_name": d["kp_name"],
        "year": d["year"] or "",
        "exam": d["exam"] or "",
        "section": d["section"] or "",
        "pos": d["pos"] or "",
        "num": int(d["num"] or 0),
        "q_images": q_imgs,
        "sol_images": sol_imgs,
        "stem_txt": "" if q_imgs else (d.get("stem_txt") or ""),
        "svg_code": "",
        "rich": None,
        "answer_safe": ans if answer_text_safe(ans) else "",
        "answer_txt": ans,
        "analysis_txt": "" if sol_imgs else (d.get("analysis_txt") or ""),
        "is_private_raw": True,
    }


def _format_question(row, pack_key: Optional[str] = None) -> Dict[str, Any]:
    d = dict(row)
    q_imgs, sol_imgs = _ensure_cropped_question_urls(d)
    stem = decrypt_field(d.get("stem_txt") or "", pack_key)
    ans = decrypt_field(d.get("answer_txt") or "", pack_key)
    analysis = decrypt_field(d.get("analysis_txt") or "", pack_key)
    svg_code = decrypt_field(d.get("svg_code") or "", pack_key)
    rich_raw = decrypt_field(d.get("rich_json") or "", pack_key)
    rich_obj = None
    if rich_raw:
        try:
            parsed = json.loads(rich_raw)
            if isinstance(parsed, dict) and parsed.get("deductions"):
                rich_obj = parsed
        except Exception:
            rich_obj = None
    return {
        "qid": d["qid"],
        "kp": d["kp"],
        "kp_name": d["kp_name"],
        "year": d["year"],
        "exam": d["exam"],
        "section": d["section"],
        "pos": d["pos"],
        "num": d["num"],
        "q_images": q_imgs,
        "sol_images": sol_imgs,
        "stem_txt": stem,
        "svg_code": svg_code,
        "rich": rich_obj,
        "answer_safe": ans if answer_text_safe(ans) else "",
        "answer_txt": ans,
        "analysis_txt": analysis,
    }


# ---------------- 1. 引导与总览 ----------------
@app.get("/api/bootstrap")
def get_bootstrap(student_id: Optional[int] = None, subject: str = "数学"):
    sub = _norm_subject(subject)
    with db_session() as conn:
        fam = conn.execute("SELECT * FROM families LIMIT 1").fetchone()
        students = [dict(r) for r in conn.execute("SELECT * FROM students ORDER BY id").fetchall()]
        for s in students:
            s["forbidden_rules"] = json.loads(s.pop("forbidden_rules_json", "[]") or "[]")
            phy_raw = s.pop("physics_forbidden_rules_json", "") or ""
            try:
                parsed_phy = json.loads(phy_raw) if phy_raw else list(DEFAULT_PHYSICS_FORBIDDEN_RULES)
                s["physics_forbidden_rules"] = parsed_phy if isinstance(parsed_phy, list) else list(DEFAULT_PHYSICS_FORBIDDEN_RULES)
            except Exception:
                s["physics_forbidden_rules"] = list(DEFAULT_PHYSICS_FORBIDDEN_RULES)
            chem_raw = s.pop("chemistry_forbidden_rules_json", "") or ""
            try:
                parsed_chem = json.loads(chem_raw) if chem_raw else list(DEFAULT_CHEMISTRY_FORBIDDEN_RULES)
                s["chemistry_forbidden_rules"] = parsed_chem if isinstance(parsed_chem, list) else list(DEFAULT_CHEMISTRY_FORBIDDEN_RULES)
            except Exception:
                s["chemistry_forbidden_rules"] = list(DEFAULT_CHEMISTRY_FORBIDDEN_RULES)
            eng_raw = s.pop("english_forbidden_rules_json", "") or ""
            try:
                parsed_eng = json.loads(eng_raw) if eng_raw else list(DEFAULT_ENGLISH_FORBIDDEN_RULES)
                s["english_forbidden_rules"] = parsed_eng if isinstance(parsed_eng, list) else list(DEFAULT_ENGLISH_FORBIDDEN_RULES)
            except Exception:
                s["english_forbidden_rules"] = list(DEFAULT_ENGLISH_FORBIDDEN_RULES)
            cn_raw = s.pop("chinese_forbidden_rules_json", "") or ""
            try:
                parsed_cn = json.loads(cn_raw) if cn_raw else list(DEFAULT_CHINESE_FORBIDDEN_RULES)
                s["chinese_forbidden_rules"] = parsed_cn if isinstance(parsed_cn, list) else list(DEFAULT_CHINESE_FORBIDDEN_RULES)
            except Exception:
                s["chinese_forbidden_rules"] = list(DEFAULT_CHINESE_FORBIDDEN_RULES)
        cur = next((s for s in students if s["id"] == student_id), students[0])
        ck = cur["curriculum_key"]

        kps = [
            dict(r)
            for r in conn.execute(
                """SELECT kp, chapter, name, covers, q_count, level, one_liner
                   FROM knowledge_points WHERE curriculum_key=? AND subject=?
                   ORDER BY sort_order""",
                (ck, sub),
            ).fetchall()
        ]
        kp_set = {k["kp"] for k in kps}
        q_total = conn.execute(
            "SELECT COUNT(*) FROM questions WHERE curriculum_key=? AND subject=?", (ck, sub)
        ).fetchone()[0]
        m_total = conn.execute(
            "SELECT COUNT(*) FROM yazhou_models WHERE curriculum_key=? AND subject=?", (ck, sub)
        ).fetchone()[0]

        # 同时返回各学科概览统计（供顶部/侧栏学科胶囊实时展示角标）
        subject_badges = {}
        for sb in ("语文", "数学", "英语", "物理", "化学"):
            sb_kp = conn.execute(
                "SELECT COUNT(*) FROM knowledge_points WHERE curriculum_key=? AND subject=?", (ck, sb)
            ).fetchone()[0]
            sb_mis = conn.execute(
                "SELECT COUNT(*) FROM mistakes WHERE student_id=? AND subject=?", (cur["id"], sb)
            ).fetchone()[0]
            subject_badges[sb] = {"kp_total": sb_kp, "mistake_total": sb_mis}

        mis_rows = conn.execute(
            "SELECT id, kp, teach, same_method_json FROM mistakes WHERE student_id=? AND subject=?",
            (cur["id"], sub),
        ).fetchall()
        sub_qids = {
            r[0]
            for r in conn.execute(
                "SELECT qid FROM questions WHERE curriculum_key=? AND subject=?", (ck, sub)
            ).fetchall()
        }
        att_rows = conn.execute(
            "SELECT target_type, target_id, mistake_id, result FROM attempts WHERE student_id=?",
            (cur["id"],),
        ).fetchall()

        check_map: Dict[Tuple[str, str], str] = {}
        manual_pass_set = set()
        kp_read = set()
        q_done: Dict[str, str] = {}
        for a in att_rows:
            if a["target_type"] == "mistake_check":
                check_map[(a["mistake_id"], a["target_id"])] = a["result"]
            elif a["target_type"] == "mistake_manual_pass" and a["result"] == "ok":
                manual_pass_set.add(a["mistake_id"] or a["target_id"])
            elif a["target_type"] == "kp_read" and a["target_id"] in kp_set:
                kp_read.add(a["target_id"])
            elif a["target_type"] == "question" and a["target_id"] in sub_qids:
                q_done[a["target_id"]] = a["result"]

        passed_mis = 0
        pending_mis = 0
        weak_kps: Dict[str, int] = {}
        for mr in mis_rows:
            sm = json.loads(mr["same_method_json"] or "[]")
            oks = sum(1 for qid in sm if check_map.get((mr["id"], qid)) == "ok")
            if (mr["id"] in manual_pass_set) or (sm and oks == len(sm)):
                passed_mis += 1
            else:
                pending_mis += 1
                weak_kps[mr["kp"]] = weak_kps.get(mr["kp"], 0) + 1

        # 按章节分组
        chapters_map: Dict[str, Dict[str, Any]] = {}
        for k in kps:
            ch = k["chapter"]
            if ch not in chapters_map:
                chapters_map[ch] = {"chapter": ch, "kps": [], "read_count": 0}
            k["is_read"] = k["kp"] in kp_read
            k["mistake_count"] = weak_kps.get(k["kp"], 0)
            if k["is_read"]:
                chapters_map[ch]["read_count"] += 1
            chapters_map[ch]["kps"].append(k)

        ai = conn.execute("SELECT provider, base_url, vision_model, text_model, last_test_ok, guard_enabled FROM ai_configs WHERE family_id=?", (fam["id"],)).fetchone()
        byok_ready = bool(ai and ai["base_url"] and (ai["vision_model"] or ai["text_model"]))
        ai_mode = "official_promo" if (not ai or ai["provider"] == "official_promo" or not byok_ready) else "byok"
        ai_ready = True  # 新用户零配置默认直走官方推广免配置通道；配好自备 API 后可随时切换

        lic = get_license_status()
        for ch_obj in chapters_map.values():
            for k in ch_obj["kps"]:
                k["locked"] = not is_kp_unlocked(k["kp"], lic, sub)

        sp_meta = current_space() if is_cloud_mode() else None
        return {
            "family": dict(fam),
            "students": students,
            "current_student": cur,
            "current_subject": sub,
            "subject_badges": subject_badges,
            "license": lic,
            "app_version": APP_VERSION,
            "is_desktop": IS_FROZEN,
            "cloud_mode": is_cloud_mode(),
            "cloud_space": (
                {
                    "space_id": sp_meta["space_id"],
                    "label": sp_meta.get("label", ""),
                    "code_masked": sp_meta.get("code_masked", ""),
                    "full_unlock": bool(sp_meta.get("full_unlock")),
                }
                if sp_meta
                else None
            ),
            "installed_packs": get_installed_packs(),
            "stats": {
                "kp_total": len(kps),
                "kp_read": len(kp_read),
                "model_total": m_total,
                "question_total": q_total,
                "question_done": len(q_done),
                "mistake_total": len(mis_rows),
                "mistake_pending": pending_mis,
                "mistake_passed": passed_mis,
            },
            "chapters": list(chapters_map.values()),
            "ai_status": {
                "configured": ai_ready,
                "mode": ai_mode,
                "byok_configured": byok_ready,
                "last_test_ok": True if ai_mode == "official_promo" else (bool(ai["last_test_ok"]) if ai else False),
                "guard_enabled": bool(ai["guard_enabled"]) if ai else True,
            },
        }


# ---------------- 2. 知识点精讲 + 同屏真题对照 ----------------
@app.get("/api/knowledge")
def list_knowledge(curriculum_key: str = "sh-hujiao-8a", student_id: int = 1, subject: str = "数学"):
    sub = _norm_subject(subject)
    with db_session() as conn:
        rows = [
            dict(r)
            for r in conn.execute(
                """SELECT kp, chapter, name, covers, q_count, level, one_liner
                   FROM knowledge_points WHERE curriculum_key=? AND subject=?
                   ORDER BY sort_order""",
                (curriculum_key, sub),
            ).fetchall()
        ]
        reads = {
            r["target_id"]
            for r in conn.execute(
                "SELECT target_id FROM attempts WHERE student_id=? AND target_type='kp_read'",
                (student_id,),
            ).fetchall()
        }
        # 顺带统计各考点真实错题数与待通关数，打通「知识点精讲 ↔ 错题攻克」联动
        m_rows = conn.execute(
            "SELECT id, kp, same_method_json FROM mistakes WHERE student_id=? AND subject=?",
            (student_id, sub),
        ).fetchall()
        att_rows = conn.execute(
            "SELECT target_type, mistake_id, target_id, result FROM attempts WHERE student_id=? AND target_type IN ('mistake_check', 'mistake_manual_pass')",
            (student_id,),
        ).fetchall()
        chk_map = {(a["mistake_id"], a["target_id"]): a["result"] for a in att_rows if a["target_type"] == "mistake_check"}
        manual_pass_set = {(a["mistake_id"] or a["target_id"]) for a in att_rows if a["target_type"] == "mistake_manual_pass" and a["result"] == "ok"}
        kp_mis_total: Dict[str, int] = {}
        kp_mis_pending: Dict[str, int] = {}
        for mr in m_rows:
            sm = json.loads(mr["same_method_json"] or "[]")
            oks = sum(1 for qid in sm if chk_map.get((mr["id"], qid)) == "ok")
            passed = (mr["id"] in manual_pass_set) or (bool(sm) and oks >= len(sm))
            kp_mis_total[mr["kp"]] = kp_mis_total.get(mr["kp"], 0) + 1
            if not passed:
                kp_mis_pending[mr["kp"]] = kp_mis_pending.get(mr["kp"], 0) + 1

        lic = get_license_status()
        for r in rows:
            r["is_read"] = r["kp"] in reads
            r["locked"] = not is_kp_unlocked(r["kp"], lic, sub)
            r["mistake_total"] = kp_mis_total.get(r["kp"], 0)
            r["mistake_pending"] = kp_mis_pending.get(r["kp"], 0)
        return {"items": rows, "subject": sub, "license": lic}


@app.get("/api/knowledge/{kp}")
def get_knowledge_detail(kp: str, curriculum_key: str = "sh-hujiao-8a", student_id: int = 1, subject: str = "数学"):
    sub = _norm_subject(subject)
    lic = get_license_status()
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM knowledge_points WHERE curriculum_key=? AND subject=? AND kp=?",
            (curriculum_key, sub, kp),
        ).fetchone()
        if not row:
            raise HTTPException(404, f"未找到考点 {kp}")
        if not is_kp_unlocked(kp, lic, sub):
            return {
                "kp": row["kp"],
                "chapter": row["chapter"],
                "name": row["name"],
                "covers": row["covers"],
                "q_count": row["q_count"],
                "level": row["level"],
                "one_liner": row["one_liner"],
                "locked": True,
                "is_read": False,
                "examples": [],
            }
        q_rows = conn.execute(
            """SELECT * FROM questions WHERE curriculum_key=? AND subject=? AND kp=?
               ORDER BY CAST(year AS INTEGER) DESC, num ASC LIMIT 6""",
            (curriculum_key, sub, kp),
        ).fetchall()
        done_map = {
            r["target_id"]: r["result"]
            for r in conn.execute(
                "SELECT target_id, result FROM attempts WHERE student_id=? AND target_type='question'",
                (student_id,),
            ).fetchall()
        }
        pack_key = get_pack_key(curriculum_key) if lic["activated"] else None
        qs = []
        for qr in q_rows:
            item = _format_question(qr, pack_key)
            item["my_result"] = done_map.get(item["qid"], "")
            qs.append(item)

        is_read = bool(
            conn.execute(
                "SELECT 1 FROM attempts WHERE student_id=? AND target_type='kp_read' AND target_id=?",
                (student_id, kp),
            ).fetchone()
        )
        d = dict(row)
        for field in ("theory", "formulas", "pitfalls", "exam_freq", "ask_style", "solve_order", "mindset", "raw_fill"):
            d[field] = decrypt_field(d.get(field) or "", pack_key)
        # 统计本考点真实错题数，供精讲页一键直达「错题攻克」对应考点
        m_rows = conn.execute(
            "SELECT id, same_method_json FROM mistakes WHERE student_id=? AND subject=? AND kp=?",
            (student_id, sub, kp),
        ).fetchall()
        att_rows = conn.execute(
            "SELECT target_type, mistake_id, target_id, result FROM attempts WHERE student_id=? AND target_type IN ('mistake_check', 'mistake_manual_pass')",
            (student_id,),
        ).fetchall()
        chk_map = {(a["mistake_id"], a["target_id"]): a["result"] for a in att_rows if a["target_type"] == "mistake_check"}
        manual_pass_set = {(a["mistake_id"] or a["target_id"]) for a in att_rows if a["target_type"] == "mistake_manual_pass" and a["result"] == "ok"}
        m_pending = 0
        for mr in m_rows:
            sm = json.loads(mr["same_method_json"] or "[]")
            oks = sum(1 for qid in sm if chk_map.get((mr["id"], qid)) == "ok")
            if not ((mr["id"] in manual_pass_set) or (sm and oks >= len(sm))):
                m_pending += 1
        d["locked"] = False
        d["is_read"] = is_read
        d["examples"] = qs
        d["mistake_total"] = len(m_rows)
        d["mistake_pending"] = m_pending
        d["can_generate_more"] = (sub == "数学") and (kp in SUPPORTED_ALGEBRA_KPS)
        return d


# ---------------- 2.5 期末真卷手绘热力地图（实时聚合孩子真实错题 + 完整精讲） ----------------
@app.get("/api/exam-map")
def get_exam_map(student_id: int = 1, subject: str = "数学"):
    """按考点实时聚合当前孩子的真实错题、通关进度与完整精讲，驱动手绘真卷热力地图与右侧原地抽屉。"""
    sub = _norm_subject(subject)
    lic = get_license_status()
    with db_session() as conn:
        stu = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        if not stu:
            raise HTTPException(404, "学生档案不存在")
        ck = stu["curriculum_key"]
        pack_key = get_pack_key(ck) if lic["activated"] else None

        read_kps = {
            r["target_id"]
            for r in conn.execute(
                "SELECT target_id FROM attempts WHERE student_id=? AND target_type='kp_read' AND result='read'",
                (student_id,),
            ).fetchall()
        }
        att_rows = conn.execute(
            "SELECT target_type, mistake_id, target_id, result FROM attempts WHERE student_id=? AND target_type IN ('mistake_check', 'mistake_manual_pass')",
            (student_id,),
        ).fetchall()
        chk_map = {(a["mistake_id"], a["target_id"]): a["result"] for a in att_rows if a["target_type"] == "mistake_check"}
        manual_pass_set = {(a["mistake_id"] or a["target_id"]) for a in att_rows if a["target_type"] == "mistake_manual_pass" and a["result"] == "ok"}

        mis_rows = conn.execute(
            """SELECT id, exam_id, qno, kp, kaofa, img_url, stem_txt,
                      student_ans, correct_ans, wrong_txt, why_txt,
                      same_method_json, created_at
               FROM mistakes WHERE student_id=? AND subject=? ORDER BY created_at DESC, id DESC""",
            (student_id, sub),
        ).fetchall()

        mis_by_kp: Dict[str, List[Dict[str, Any]]] = {}
        total_mistakes = 0
        pending_mistakes = 0
        passed_mistakes = 0
        for r in mis_rows:
            total_mistakes += 1
            sm = json.loads(r["same_method_json"] or "[]")
            done_cnt = sum(1 for qid in sm if chk_map.get((r["id"], qid)))
            ok_cnt = sum(1 for qid in sm if chk_map.get((r["id"], qid)) == "ok")
            is_manual = r["id"] in manual_pass_set
            st = "pass" if (is_manual or (sm and ok_cnt >= len(sm))) else ("doing" if done_cnt > 0 else "new")
            if st == "pass":
                passed_mistakes += 1
            else:
                pending_mistakes += 1
            mis_by_kp.setdefault(r["kp"], []).append({
                "id": r["id"],
                "exam_id": r["exam_id"],
                "qno": r["qno"],
                "kp": r["kp"],
                "kaofa": r["kaofa"] or "",
                "img_url": r["img_url"] or "",
                "stem_txt": r["stem_txt"] or "",
                "student_ans": r["student_ans"] or "",
                "correct_ans": r["correct_ans"] or "",
                "wrong_txt": r["wrong_txt"] or "",
                "why_txt": r["why_txt"] or "",
                "created_at": r["created_at"] or "",
                "status": st,
                "manual_pass": is_manual,
                "done_count": done_cnt,
                "ok_count": ok_cnt,
                "total_checks": len(sm),
            })

        kp_rows = conn.execute(
            "SELECT * FROM knowledge_points WHERE curriculum_key=? AND subject=? ORDER BY sort_order",
            (ck, sub),
        ).fetchall()
        by_kp: Dict[str, Dict[str, Any]] = {}
        for kr in kp_rows:
            kp_code = kr["kp"]
            unlocked = is_kp_unlocked(kp_code, lic, sub)
            items = mis_by_kp.get(kp_code, [])
            p_cnt = sum(1 for x in items if x["status"] != "pass")
            d_cnt = sum(1 for x in items if x["status"] == "doing")
            ok_cnt = sum(1 for x in items if x["status"] == "pass")
            kp_detail: Dict[str, Any] = {
                "kp": kp_code,
                "chapter": kr["chapter"],
                "name": kr["name"],
                "level": kr["level"],
                "covers": kr["covers"],
                "one_liner": kr["one_liner"] or "",
                "locked": not unlocked,
                "is_read": kp_code in read_kps,
            }
            if unlocked:
                for field in ("theory", "formulas", "pitfalls", "solve_order", "mindset"):
                    kp_detail[field] = decrypt_field(kr[field] or "", pack_key)
            by_kp[kp_code] = {
                "total": len(items),
                "pending": p_cnt,
                "doing": d_cnt,
                "passed": ok_cnt,
                "is_read": kp_code in read_kps,
                "locked": not unlocked,
                "mistakes": items,
                "kp_detail": kp_detail,
            }

        return {
            "ok": True,
            "curriculum_key": ck,
            "subject": sub,
            "has_mistakes": total_mistakes > 0,
            "summary": {
                "total_mistakes": total_mistakes,
                "pending_mistakes": pending_mistakes,
                "passed_mistakes": passed_mistakes,
                "weak_kp_count": sum(1 for v in by_kp.values() if v["pending"] > 0),
                "passed_kp_count": sum(1 for v in by_kp.values() if v["total"] > 0 and v["pending"] == 0),
            },
            "by_kp": by_kp,
        }


# ---------------- 3. 压轴/实验专项模型 + 详解 + 互动 SVG 图解 ----------------
@app.get("/api/models")
def list_models(curriculum_key: str = "sh-hujiao-8a", subject: str = "数学"):
    sub = _norm_subject(subject)
    lic = get_license_status()
    pack_key = get_pack_key(curriculum_key) if lic["activated"] else None
    with db_session() as conn:
        rows = conn.execute(
            "SELECT * FROM yazhou_models WHERE curriculum_key=? AND subject=? ORDER BY sort_order",
            (curriculum_key, sub),
        ).fetchall()
        items = []
        # 优先让带互动 SVG 的前 2 个模型处于免费开放额度
        viz_unlocked_seen = 0
        for idx, r in enumerate(rows):
            d = dict(r)
            raw_viz = d.pop("viz_json") or ""
            dec_viz = decrypt_field(raw_viz, pack_key) if raw_viz else ""
            viz = json.loads(dec_viz) if dec_viz else None
            if lic["activated"]:
                unlocked = True
            elif viz and viz_unlocked_seen < 2:
                unlocked = True
                viz_unlocked_seen += 1
            else:
                unlocked = is_model_unlocked(idx, lic) and viz_unlocked_seen == 0

            if unlocked:
                d["locked"] = False
                d["viz"] = viz
                for fld in ("cond", "infer", "chain", "like_txt", "tip", "start_txt"):
                    d[fld] = decrypt_field(d.get(fld) or "", pack_key)
                ex_raw = decrypt_field(d.pop("examples_json") or "[]", pack_key) or "[]"
                sol_raw = decrypt_field(d.pop("solutions_json") or "{}", pack_key) or "{}"
                d["examples"] = json.loads(ex_raw)
                d["solutions"] = json.loads(sol_raw)
            else:
                d.pop("examples_json", None)
                d.pop("solutions_json", None)
                d["locked"] = True
                d["viz"] = None
                d["examples"] = []
                d["solutions"] = {}
                d["cond"] = ""
                d["infer"] = ""
                d["chain"] = ""
                d["like_txt"] = ""
                d["start_txt"] = ""
                d["tip"] = ""
                if str(d.get("see") or "").startswith("ENC1:"):
                    d["see"] = ""
            items.append(d)
        return {"items": items, "license": lic}


# ---------------- 4. 历年真题库分页刷题（公发精编母题 + 本机私人原卷双轨） ----------------
@app.get("/api/questions")
def search_questions(
    curriculum_key: str = "sh-hujiao-8a",
    student_id: int = 1,
    subject: str = "数学",
    source: str = Query("clean"),
    kp: str = "",
    section: str = "",
    year: str = "",
    q: str = "",
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=30),
):
    sub = _norm_subject(subject)
    lic = get_license_status()
    raw_counts = _private_raw_kp_counts(sub)
    raw_total_all = sum(raw_counts.values())

    # 私人本机原卷模式（仅当对应学科 private_raw_*.db 存在时可用）
    if source == "raw" and raw_total_all > 0:
        rconn = _open_private_raw_db(sub)
        try:
            rwhere = ["curriculum_key=?", "subject=?"]
            rparams: List[Any] = [curriculum_key, sub]
            if kp:
                rwhere.append("kp=?")
                rparams.append(kp)
            if section:
                rwhere.append("section=?")
                rparams.append(section)
            if year:
                rwhere.append("year=?")
                rparams.append(year)
            if q.strip():
                like = f"%{q.strip()}%"
                rwhere.append("(exam LIKE ? OR kp_name LIKE ? OR stem_txt LIKE ?)")
                rparams.extend([like, like, like])
            rwsql = " AND ".join(rwhere)
            rtotal = rconn.execute(f"SELECT COUNT(*) FROM raw_questions WHERE {rwsql}", rparams).fetchone()[0]
            rrows = rconn.execute(
                f"""SELECT * FROM raw_questions WHERE {rwsql}
                    ORDER BY CAST(year AS INTEGER) DESC, exam ASC, num ASC
                    LIMIT ? OFFSET ?""",
                rparams + [page_size, (page - 1) * page_size],
            ).fetchall()
            sections = [
                r[0]
                for r in rconn.execute(
                    "SELECT DISTINCT section FROM raw_questions WHERE section!='' ORDER BY section"
                ).fetchall()
            ]
            years = [
                r[0]
                for r in rconn.execute(
                    "SELECT DISTINCT year FROM raw_questions WHERE year!='' ORDER BY CAST(year AS INTEGER) DESC"
                ).fetchall()
            ]
        finally:
            rconn.close()

        with db_session() as conn:
            done_map = {
                r["target_id"]: r["result"]
                for r in conn.execute(
                    "SELECT target_id, result FROM attempts WHERE student_id=? AND target_type='question'",
                    (student_id,),
                ).fetchall()
            }
        items = []
        for r in rrows:
            it = _format_raw_question(r)
            it["my_result"] = done_map.get(it["qid"], "")
            items.append(it)
        return {
            "source": "raw",
            "total": rtotal,
            "page": page,
            "page_size": page_size,
            "sections": sections,
            "years": years,
            "items": items,
            "is_free_limited": False,
            "private_raw_total": raw_total_all,
            "private_raw_kp_counts": raw_counts,
        }

    where = ["curriculum_key=?", "subject=?"]
    params: List[Any] = [curriculum_key, sub]
    if not lic["activated"]:
        fkps = get_free_kps(sub)
        ph = ",".join("?" for _ in fkps)
        where.append(f"kp IN ({ph})")
        params.extend(sorted(fkps))
    if kp:
        where.append("kp=?")
        params.append(kp)
    if section:
        where.append("section=?")
        params.append(section)
    if year:
        where.append("year=?")
        params.append(year)
    if q.strip():
        like = f"%{q.strip()}%"
        where.append("(exam LIKE ? OR kp_name LIKE ? OR analysis_txt LIKE ? OR stem_txt LIKE ?)")
        params.extend([like, like, like, like])

    wsql = " AND ".join(where)
    with db_session() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM questions WHERE {wsql}", params).fetchone()[0]
        rows = conn.execute(
            f"""SELECT * FROM questions WHERE {wsql}
                ORDER BY CAST(year AS INTEGER) DESC, exam ASC, num ASC
                LIMIT ? OFFSET ?""",
            params + [page_size, (page - 1) * page_size],
        ).fetchall()
        done_map = {
            r["target_id"]: r["result"]
            for r in conn.execute(
                "SELECT target_id, result FROM attempts WHERE student_id=? AND target_type='question'",
                (student_id,),
            ).fetchall()
        }
        pack_key = get_pack_key(curriculum_key) if lic["activated"] else None
        items = []
        for r in rows:
            it = _format_question(r, pack_key)
            it["my_result"] = done_map.get(it["qid"], "")
            items.append(it)

        sections = [
            r[0]
            for r in conn.execute(
                "SELECT DISTINCT section FROM questions WHERE curriculum_key=? AND subject=? AND section!='' ORDER BY section",
                (curriculum_key, sub),
            ).fetchall()
        ]
        years = [
            r[0]
            for r in conn.execute(
                "SELECT DISTINCT year FROM questions WHERE curriculum_key=? AND subject=? AND year!='' ORDER BY CAST(year AS INTEGER) DESC",
                (curriculum_key, sub),
            ).fetchall()
        ]
        return {
            "source": "clean",
            "total": total,
            "page": page,
            "page_size": page_size,
            "sections": sections,
            "years": years,
            "items": items,
            "is_free_limited": not lic["activated"],
            "private_raw_total": raw_total_all,
            "private_raw_kp_counts": raw_counts,
        }


def _infer_q_kind(qno: str = "", section: str = "", kaofa: str = "", stem: str = "") -> str:
    """将题目归类为 choice / fill / proof / calc / exp，用于同考法检验题精准对齐题型。"""
    head = f"{qno} {section}"
    if "选择" in head:
        return "choice"
    if "填空" in head:
        return "fill"
    if "实验" in head or "探究" in head:
        return "exp"
    if "计算" in head:
        return "calc"
    if any(w in head for w in ("证明", "作图", "几何")):
        return "proof"
    body = f"{kaofa} {stem}"
    if any(w in body for w in ("探究", "实验", "光具座", "玻璃板", "弹簧测力计", "控制变量")):
        return "exp"
    if any(w in body for w in ("求证", "画出", "作图", "全等", "三角形", "角平分线", "垂直平分线", "折叠", "光路", "示意图")):
        return "proof"
    if any(w in body for w in ("概念", "判断", "说法", "辨析", "识别")):
        return "choice"
    return "calc"


def _extract_math_terms(text: str) -> List[str]:
    """从考法描述与题干中提取细粒度学科关键词（覆盖八上数学与八上物理）。"""
    s = str(text or "")
    if not s:
        return []
    vocab = [
        # 数学高频子考法词
        "算术平方根", "平方根", "立方根", "无理数", "有理数", "实数", "数轴", "绝对值", "相反数",
        "大小比较", "估算", "整数部分", "小数部分", "科学记数法", "近似数", "精确", "有效数字",
        "有意义", "最简", "同类", "分母有理化", "有理化因式", "裂项", "非负", "完全平方", "平方差",
        "移项", "降次", "一般形式", "系数", "因式分解", "十字相乘", "提公因式", "配方法", "配方",
        "直接开平方", "公式法", "判别式", "无实", "相等", "不等", "韦达", "两根", "整体代入",
        "实际应用", "修路", "草坪", "双循环", "单循环", "握手", "增长率", "利润", "分式方程", "增根",
        "实数范围", "换元", "斜边中线", "30°", "互余", "判定", "勾股定理", "勾股数", "逆定理",
        "等面积", "梯子", "双解", "分类讨论", "角平分线", "内心", "外心", "HL", "全等", "垂直平分线",
        "不等式", "变号", "手拉手", "截长补短", "折叠", "尺规", "长方体", "周长", "折断",
        "中垂线", "等腰", "等边", "三线合一", "轨迹", "将军饮马", "最值", "概念", "判断", "定义",
        # 物理高频子考法词
        "刻度尺", "分度值", "估读", "误差", "停表", "秒表", "天平", "游码", "砝码", "平衡螺母",
        "质量", "BMI", "参照物", "相对静止", "相对运动", "匀速直线", "平均速度", "s-t", "频闪",
        "斜面", "振动", "真空", "声速", "音调", "响度", "音色", "频率", "振幅", "波形",
        "超声波", "次声波", "回声", "测距", "噪声", "分贝", "直线传播", "小孔成像", "光速",
        "反射定律", "反射角", "入射角", "法线", "镜面反射", "漫反射", "平面镜", "玻璃板", "虚像",
        "对称", "折射", "折射角", "色散", "三原色", "凸透镜", "凹透镜", "焦距", "焦点", "物距",
        "像距", "光屏", "实像", "照相机", "投影仪", "放大镜", "近视", "远视", "水透镜", "晶状体",
        "望远镜", "显微镜", "力的三要素", "相互作用", "示意图", "弹力", "弹簧测力计", "重力", "重心",
        "竖直向下", "重垂线", "合力", "二力合成", "二力平衡", "平衡力", "滑动摩擦", "静摩擦",
        "摩擦力", "粗糙程度", "压力", "控制变量", "牛顿第一定律", "惯性", "阻力",
        # 化学高频子考法词
        "物理变化", "化学变化", "物理性质", "化学性质", "元素符号", "化学式", "文字表达式",
        "化学方程式", "纯净物", "混合物", "垃圾分类", "可回收", "有害垃圾", "湿垃圾", "干垃圾",
        "试管", "烧杯", "集气瓶", "锥形瓶", "酒精灯", "量筒", "电子天平", "去皮", "胶头滴管",
        "长颈漏斗", "分液漏斗", "蒸发皿", "玻璃棒", "坩埚钳", "广口瓶", "细口瓶", "仰视", "俯视",
        "凹液面", "外焰", "预热", "气密性", "粗盐提纯", "溶解", "过滤", "蒸发", "一贴二低三靠",
        "引流", "产率", "余热蒸干", "警示标志", "护目镜", "蜡烛", "白烟", "泡腾片", "对比实验",
        "空气质量", "AQI", "PM2.5", "二氧化硫", "二氧化氮", "一氧化碳", "臭氧", "体积分数", "78%",
        "21%", "氮气", "稀有气体", "拉瓦锡", "红磷", "白磷", "五氧化二磷", "压强传感器", "止水夹",
        "铜粉", "注射器", "木炭", "铁丝", "火星四射", "四氧化三铁", "硫", "蓝紫色", "镁带",
        "缓慢氧化", "助燃性", "带火星的木条", "复燃", "二氧化碳", "澄清石灰水", "变浑浊", "碳酸钙",
        "紫色石蕊", "碳酸", "干冰", "高低蜡烛", "阶梯蜡烛", "软塑料瓶", "温室效应", "碳中和",
        "过氧化氢", "双氧水", "二氧化锰", "氯酸钾", "高锰酸钾", "催化剂", "催化作用", "分离液态空气",
        "沸点", "大理石", "石灰石", "稀盐酸", "多孔隔板", "随开随停", "液封", "燃着的木条", "验满",
        "排水法", "向上排空气法", "多功能瓶", "长进短出", "短进长出", "倒吸", "供氧器", "过碳酸钠",
        "加湿过滤仓",
        # 英语高频子考法词
        "三单", "第三人称单数", "一般现在时", "一般过去时", "一般将来时", "现在进行时", "过去进行时",
        "时间状语从句", "when", "while", "until", "as soon as", "before", "after",
        "不定代词", "something", "anything", "nothing", "everything", "both", "neither", "none", "another",
        "动词不定式", "to do", "省to", "感官动词", "使役动词",
        "让步状语从句", "although", "though", "原因状语从句", "because", "since",
        "条件状语从句", "if", "unless", "主将从现",
        "句型转换", "否定句", "一般疑问句", "划线提问", "感叹句", "同义句", "合并句子",
        "情景对话", "补全对话", "中译英", "翻译", "词性转换", "构词法",
        "语篇语法", "选词填空", "阅读理解", "回答问题", "信息匹配", "听力", "作文", "模板", "金句",
        # 语文高频子考法词
        "默写", "易错字", "古诗鉴赏", "炼字", "意象", "情感", "文言文", "实词", "通假字", "一词多义",
        "对比阅读", "翻译", "三峡", "答谢中书书", "记承天寺夜游", "与朱元思书", "富贵不能淫", "生于忧患", "得道多助", "愚公移山", "周亚夫军细柳",
        "说明方法", "列数字", "举例子", "作比较", "打比方", "语言准确性", "非连续性文本", "新闻",
        "人物描写", "人物形象", "修辞", "比喻", "拟人", "环境描写", "标题", "句段作用", "主旨",
        "红岩", "江姐", "许云峰", "成岗", "小萝卜头", "红星照耀中国", "斯诺", "综合运用", "宣传语", "采访", "记叙文", "立意",
    ]
    seen = set()
    out = []
    for w in vocab:
        if w in s and w not in seen:
            seen.add(w)
            out.append(w)
    return out


def _pick_same_method_qids(
    conn,
    kp: str,
    exclude_qid: str = "",
    kaofa_kw: Optional[List[str]] = None,
    pack_key: Optional[str] = None,
    limit: int = 3,
    qno: str = "",
    kaofa: str = "",
    stem_txt: str = "",
    subject: str = "数学",
) -> List[str]:
    """4 维精准同考法匹配引擎（严格按学科隔离）。"""
    from difflib import SequenceMatcher

    sub = _norm_subject(subject)
    cand_rows = conn.execute(
        "SELECT qid, kp, year, exam, section, stem_txt, analysis_txt, rich_json FROM questions WHERE subject=? AND kp=?",
        (sub, kp),
    ).fetchall()

    target_kind = _infer_q_kind(qno=qno, kaofa=kaofa, stem=stem_txt)
    kws = []
    seen_kw = set()
    for w in list(kaofa_kw or []) + _extract_math_terms(f"{kaofa} {stem_txt}"):
        w = str(w or "").strip()
        if w and len(w) >= 2 and w not in seen_kw:
            seen_kw.add(w)
            kws.append(w)

    def _prepare_scored(rows):
        scored = []
        for r in rows:
            if exclude_qid and r["qid"] == exclude_qid:
                continue
            stem_p = decrypt_field(r["stem_txt"] or "", pack_key)
            ana_p = decrypt_field(r["analysis_txt"] or "", pack_key)
            rich_raw = decrypt_field(r["rich_json"] or "", pack_key)
            key_pt = ""
            if rich_raw:
                try:
                    key_pt = str(json.loads(rich_raw).get("key_point") or "")
                except Exception:
                    key_pt = ""
            exam_tag = str(r["exam"] or "")
            cand_kind = _infer_q_kind(section=str(r["section"] or ""), kaofa=exam_tag, stem=stem_p)

            sc = 0.0
            # 维度 2：题型对齐加权
            if cand_kind == target_kind:
                sc += 8.0
            elif {cand_kind, target_kind} <= {"choice", "fill"}:
                sc += 4.5
            elif {cand_kind, target_kind} <= {"calc", "proof"}:
                sc += 2.5

            # 维度 3：细粒度子考法语义打分
            meta_txt = f"{exam_tag} {key_pt}"
            body_txt = f"{stem_p} {ana_p}"
            for k in kws:
                if k in meta_txt:
                    sc += 5.0
                if k in body_txt:
                    sc += 2.0

            # 若母题与原错题完全一样，略微降权让真正变式排在更前
            if stem_txt and stem_p:
                self_sim = SequenceMatcher(None, stem_txt[:120], stem_p[:120]).ratio()
                if self_sim > 0.85:
                    sc -= 6.0

            scored.append((sc, int(r["year"] or 0), r["qid"], stem_p))
        scored.sort(key=lambda t: (-t[0], -t[1], t[2]))
        return scored

    picked_ids: List[str] = []
    picked_stems: List[str] = []

    def _absorb(scored_list, min_score: float = -999.0):
        for sc, _yr, qid, st_txt in scored_list:
            if len(picked_ids) >= limit:
                break
            if sc < min_score or qid in picked_ids:
                continue
            # 维度 4：题干高相似度去重防线，彻底杜绝伪变式同时入选
            if st_txt and any(SequenceMatcher(None, st_txt, prev).ratio() >= 0.65 for prev in picked_stems):
                continue
            picked_ids.append(qid)
            picked_stems.append(st_txt)

    _absorb(_prepare_scored(cand_rows))

    # 仅在极罕见情况下（如未知/历史非标准考点，同考点不足 2 题）才启用同章语义兜底
    if len(picked_ids) < 2 and "." in kp:
        ch_prefix = kp.split(".")[0] + ".%"
        near_rows = conn.execute(
            "SELECT qid, kp, year, exam, section, stem_txt, analysis_txt, rich_json FROM questions WHERE subject=? AND kp LIKE ? AND kp!=?",
            (sub, ch_prefix, kp),
        ).fetchall()
        _absorb(_prepare_scored(near_rows))

    return picked_ids[:limit]


def _extract_steps_from_question(q_fmt: Dict[str, Any]) -> List[str]:
    rich = q_fmt.get("rich") or {}
    deds = rich.get("deductions") or []
    if deds:
        out = []
        for d in deds:
            st = d.get("stage") or ""
            act = d.get("action") or ""
            yld = d.get("yields") or ""
            out.append(f"{st}：{act} ⇒ {yld}" if st else f"{act} ⇒ {yld}")
        return out
    ana = (q_fmt.get("analysis_txt") or "").strip()
    return [ln.strip() for ln in ana.splitlines() if ln.strip()]


def _heal_legacy_mistake_from_db(conn, m: Dict[str, Any], pack_key: Optional[str]) -> None:
    """平滑自愈早期从真题库收入的残缺错题卡（无题干、答案写'见解析图'、同考法 0 题）。"""
    needs_heal = (
        not m.get("img_url")
        and (not m.get("stem_txt") or m.get("correct_ans") in ("", "见解析图"))
    )
    src_q = None
    m_sub = _norm_subject(m.get("subject"))
    if m.get("source_qid"):
        src_q = conn.execute("SELECT * FROM questions WHERE qid=?", (m["source_qid"],)).fetchone()
    elif needs_heal:
        num_m = re.search(r"第\s*(\d+)\s*题", m.get("qno") or "")
        if num_m:
            src_q = conn.execute(
                "SELECT * FROM questions WHERE subject=? AND kp=? AND num=? LIMIT 1",
                (m_sub, m["kp"], int(num_m.group(1))),
            ).fetchone()
        if not src_q:
            src_q = conn.execute(
                "SELECT * FROM questions WHERE subject=? AND kp=? LIMIT 1",
                (m_sub, m["kp"]),
            ).fetchone()
    if not src_q:
        return

    q_fmt = _format_question(src_q, pack_key)
    if not q_fmt.get("stem_txt"):
        return
    rich = q_fmt.get("rich") or {}
    steps = _extract_steps_from_question(q_fmt)
    sm_ids = json.loads(m.get("same_method_json") or "[]")
    if not sm_ids:
        sm_ids = _pick_same_method_qids(
            conn,
            m["kp"],
            exclude_qid=src_q["qid"],
            pack_key=pack_key,
            limit=3,
            qno=m.get("qno") or "",
            kaofa=m.get("kaofa") or "",
            stem_txt=q_fmt["stem_txt"],
            subject=m_sub,
        )

    new_correct = q_fmt.get("answer_txt") or m.get("correct_ans") or "见下方解题步骤"
    new_wrong = m.get("wrong_txt") or ""
    if "待复习解析" in new_wrong or not new_wrong:
        new_wrong = rich.get("pitfalls") or "从题库练习中标记做错，需重点复盘本题条件拆解与易错坑。"
    new_why = m.get("why_txt") or ""
    if "复盘解题顺序" in new_why or not new_why:
        new_why = rich.get("key_point") or "请对照下方五步剥洋葱解析，定位自己卡住的那一层推导。"
    new_fix = m.get("fix_txt") or ""
    if "解析图" in new_fix or not new_fix:
        new_fix = rich.get("scholar_tips") or "先独立复述一遍五步思路，再完成下方同考法检验题。"

    rich_str = json.dumps(rich, ensure_ascii=False) if rich else ""
    steps_str = json.dumps(steps, ensure_ascii=False)
    sm_str = json.dumps(sm_ids, ensure_ascii=False)

    conn.execute(
        """UPDATE mistakes
           SET source_qid=?, stem_txt=?, svg_code=?, rich_json=?,
               correct_ans=?, wrong_txt=?, why_txt=?, fix_txt=?,
               steps_json=?, same_method_json=?
           WHERE id=?""",
        (
            src_q["qid"], q_fmt["stem_txt"], q_fmt.get("svg_code") or "", rich_str,
            new_correct, new_wrong, new_why, new_fix, steps_str, sm_str, m["id"],
        ),
    )
    m["source_qid"] = src_q["qid"]
    m["stem_txt"] = q_fmt["stem_txt"]
    m["svg_code"] = q_fmt.get("svg_code") or ""
    m["rich_json"] = rich_str
    m["correct_ans"] = new_correct
    m["wrong_txt"] = new_wrong
    m["why_txt"] = new_why
    m["fix_txt"] = new_fix
    m["steps_json"] = steps_str
    m["same_method_json"] = sm_str


def _rematch_unpassed_mistakes_lossless(conn, pack_key: Optional[str] = None, student_id: Optional[int] = None, subject: Optional[str] = None) -> Dict[str, int]:
    """题库扩容或算法升级后，无损为未通关错题重配同考法题（支持全学科分轨，严格保留已作答与通关记录）。"""
    q_rows = conn.execute("SELECT qid, subject, kp, stem_txt FROM questions").fetchall()
    valid_qids = {r["qid"] for r in q_rows}
    stem_by_qid = {r["qid"]: decrypt_field(r["stem_txt"] or "", pack_key) for r in q_rows}

    if student_id is not None and subject:
        m_rows = conn.execute(
            "SELECT * FROM mistakes WHERE subject=? AND student_id=?", (_norm_subject(subject), student_id)
        ).fetchall()
    elif student_id is not None:
        m_rows = conn.execute(
            "SELECT * FROM mistakes WHERE student_id=?", (student_id,)
        ).fetchall()
    elif subject:
        m_rows = conn.execute(
            "SELECT * FROM mistakes WHERE subject=?", (_norm_subject(subject),)
        ).fetchall()
    else:
        m_rows = conn.execute("SELECT * FROM mistakes").fetchall()

    updated = 0
    skipped_pass = 0
    for m in m_rows:
        m_sub = _norm_subject(m["subject"])
        cur_sm = json.loads(m["same_method_json"] or "[]")
        att_rows = conn.execute(
            "SELECT target_id, result FROM attempts WHERE student_id=? AND target_type='mistake_check' AND mistake_id=?",
            (m["student_id"], m["id"]),
        ).fetchall()
        marks = {r["target_id"]: r["result"] for r in att_rows}
        if cur_sm and all(marks.get(q) == "ok" for q in cur_sm):
            skipped_pass += 1
            continue

        kept = [q for q in cur_sm if q in marks and q in valid_qids]
        kept_stems = [stem_by_qid.get(q, "") for q in kept]
        kaofa_kw = json.loads(m["kaofa_kw_json"] or "[]")
        cands = _pick_same_method_qids(
            conn,
            m["kp"],
            kaofa_kw=kaofa_kw,
            exclude_qid=m["source_qid"] or "",
            pack_key=pack_key,
            limit=6,
            qno=m["qno"] or "",
            kaofa=m["kaofa"] or "",
            stem_txt=m["stem_txt"] or "",
            subject=m_sub,
        )
        new_sm = list(kept)
        for qid in cands:
            if len(new_sm) >= 3:
                break
            if qid in new_sm:
                continue
            cand_stem = stem_by_qid.get(qid, "")
            if cand_stem and any(
                ks and SequenceMatcher(None, ks[:120], cand_stem[:120]).ratio() >= 0.65
                for ks in kept_stems
            ):
                continue
            new_sm.append(qid)
            kept_stems.append(cand_stem)

        if new_sm and new_sm != cur_sm:
            conn.execute(
                "UPDATE mistakes SET same_method_json=? WHERE id=?",
                (json.dumps(new_sm, ensure_ascii=False), m["id"]),
            )
            updated += 1
    return {"total": len(m_rows), "updated": updated, "skipped_pass": skipped_pass}


@app.post("/api/mistakes/rematch")
def rematch_mistakes_endpoint(student_id: int = 1):
    """手动触发当前学生未通关错题的无损同考法重配（严格保留已作答/已通关记录）。"""
    lic = get_license_status()
    pk = get_pack_key("sh-hujiao-8a") if lic.get("activated") else None
    with db_session() as conn:
        res = _rematch_unpassed_mistakes_lossless(conn, pack_key=pk, student_id=student_id)
    return {"ok": True, **res}


# ---------------- 5. 错题本 + 同考法检验 + 备选池分页 ----------------
def _qno_sort_key(qno: str) -> Tuple[int, int, str]:
    """从题号文本（如 '第 6 题（选择）'、'解答题第22题(2)'）提取数字顺序 (主序号, 小问序号, 原文)。"""
    s = str(qno or "").strip()
    m = re.search(r"第\s*(\d+)", s)
    if not m:
        m = re.search(r"(\d+)", s)
    main_num = int(m.group(1)) if m else 9999
    sub_num = 0
    if m:
        rest = s[m.end() :]
        ms = re.search(r"[（(]\s*(\d+)\s*[）)]|第\s*(\d+)\s*小?问", rest)
        if ms:
            sub_num = int(ms.group(1) or ms.group(2) or 0)
    return (main_num, sub_num, s)


@app.get("/api/mistakes")
def list_mistakes(student_id: int = 1, subject: str = "数学"):
    sub = _norm_subject(subject)
    with db_session() as conn:
        exams = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM exams WHERE student_id=? AND subject=? ORDER BY date DESC, id DESC",
                (student_id, sub),
            ).fetchall()
        ]
        exam_rank = {e["id"]: idx for idx, e in enumerate(exams)}
        mis_rows = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM mistakes WHERE student_id=? AND subject=? ORDER BY created_at DESC, id ASC",
                (student_id, sub),
            ).fetchall()
        ]
        # 同一份试卷内按题号数字从小到大排序（如 第6题 → 第11题 → 第16题 → … → 第24题），最新试卷排最前
        mis_rows.sort(
            key=lambda m: (
                exam_rank.get(m.get("exam_id"), 9999),
                -(int(str(m.get("created_at") or "0").replace("-", "")[:8]) if str(m.get("created_at") or "")[:4].isdigit() else 0),
                _qno_sort_key(m.get("qno") or ""),
                str(m.get("id") or ""),
            )
        )
        lic = get_license_status()
        pack_key = get_pack_key("sh-hujiao-8a") if lic["activated"] else None

        # 自动修复历史从真题库录入但缺题干/缺答案的错题卡（如 M0BB2A）
        for m in mis_rows:
            if not m.get("img_url") and (not m.get("stem_txt") or m.get("correct_ans") in ("", "见解析图")):
                _heal_legacy_mistake_from_db(conn, m, pack_key)

        att_rows = conn.execute(
            "SELECT target_type, mistake_id, target_id, result FROM attempts WHERE student_id=? AND target_type IN ('mistake_check', 'mistake_manual_pass')",
            (student_id,),
        ).fetchall()
        marks = {(r["mistake_id"], r["target_id"]): r["result"] for r in att_rows if r["target_type"] == "mistake_check"}
        manual_pass_set = {(r["mistake_id"] or r["target_id"]) for r in att_rows if r["target_type"] == "mistake_manual_pass" and r["result"] == "ok"}

        kp_names = {
            r["kp"]: r["name"]
            for r in conn.execute(
                "SELECT kp, name FROM knowledge_points WHERE subject=?", (sub,)
            ).fetchall()
        }

        # 收集同考法题详情
        all_qids = set()
        for m in mis_rows:
            all_qids.update(json.loads(m.get("same_method_json") or "[]"))
        q_map: Dict[str, Dict[str, Any]] = {}
        if all_qids:
            ph = ",".join("?" for _ in all_qids)
            for qr in conn.execute(f"SELECT * FROM questions WHERE qid IN ({ph})", list(all_qids)).fetchall():
                q_map[qr["qid"]] = _format_question(qr, pack_key)

        # 统计同考点备选题量（公发精编 + 本机私人原卷）
        kp_counts = {
            r["kp"]: r["cnt"]
            for r in conn.execute(
                "SELECT kp, COUNT(*) AS cnt FROM questions WHERE subject=? GROUP BY kp", (sub,)
            ).fetchall()
        }
        raw_kp_counts = _private_raw_kp_counts(sub)

        # 建立试卷 -> 原上传整页图索引（支持事后重裁原图，同时平滑兼容旧版已入库错题）
        upload_rows = conn.execute(
            "SELECT id, exam_date, exam_title, files_json FROM uploads WHERE student_id=? AND subject=? ORDER BY created_at DESC",
            (student_id, sub),
        ).fetchall()
        pages_by_exam_id: Dict[str, List[Dict[str, Any]]] = {}
        pages_by_date: Dict[str, List[Dict[str, Any]]] = {}
        pages_by_relpath: Dict[str, List[Dict[str, Any]]] = {}
        for ur in upload_rows:
            ufiles = []
            for uf in json.loads(ur["files_json"] or "[]"):
                rel = str(uf.get("path") or "").strip()
                if rel and (get_data_dir() / rel).exists():
                    ufiles.append({
                        "page": int(uf.get("page") or len(ufiles) + 1),
                        "path": rel,
                        "url": uf.get("url") or f"/api/media/data/{rel}",
                        "w": int(uf.get("w") or 0),
                        "h": int(uf.get("h") or 0),
                    })
            if not ufiles:
                continue
            eid_guess = f"{ur['exam_date']}_{ur['exam_title']}"
            if eid_guess not in pages_by_exam_id:
                pages_by_exam_id[eid_guess] = ufiles
            if ur["exam_date"] not in pages_by_date:
                pages_by_date[ur["exam_date"]] = ufiles
            else:
                # 合并同一天多批上传的原卷页（去重）
                seen = {x["path"] for x in pages_by_date[ur["exam_date"]]}
                for uf in ufiles:
                    if uf["path"] not in seen:
                        pages_by_date[ur["exam_date"]].append(uf)
                        seen.add(uf["path"])
            for uf in ufiles:
                pages_by_relpath[uf["path"]] = ufiles

        out_mistakes = []
        for m in mis_rows:
            sm_ids = json.loads(m.pop("same_method_json") or "[]")
            checks = []
            ok_cnt = 0
            done_cnt = 0
            same_kp_used = 0
            for qid in sm_ids:
                q_obj = q_map.get(qid)
                if not q_obj:
                    continue
                if q_obj["kp"] == m["kp"]:
                    same_kp_used += 1
                res = marks.get((m["id"], qid), "")
                if res:
                    done_cnt += 1
                    if res == "ok":
                        ok_cnt += 1
                checks.append({**q_obj, "my_result": res})
            is_manual_pass = m["id"] in manual_pass_set
            status = "pass" if (is_manual_pass or (checks and ok_cnt == len(checks))) else ("doing" if done_cnt > 0 else "new")
            m["manual_pass"] = is_manual_pass
            m["kp_name"] = kp_names.get(m["kp"], "")
            m["kaofa_kw"] = json.loads(m.pop("kaofa_kw_json") or "[]")
            m["steps"] = json.loads(m.pop("steps_json") or "[]")
            m["guard_hits"] = json.loads(m.pop("guard_hits_json") or "[]")
            raw_rich = m.pop("rich_json", "") or ""
            try:
                parsed_rich = json.loads(raw_rich) if raw_rich else None
                m["rich"] = parsed_rich if (isinstance(parsed_rich, dict) and parsed_rich.get("deductions")) else None
            except Exception:
                m["rich"] = None
            raw_box = m.pop("crop_box_json", "") or ""
            try:
                m["crop_box"] = normalize_ai_box(json.loads(raw_box)) if raw_box else {"x": 0.02, "y": 0.05, "w": 0.96, "h": 0.25}
            except Exception:
                m["crop_box"] = {"x": 0.02, "y": 0.05, "w": 0.96, "h": 0.25}
            src_rel = str(m.get("source_page_path") or "").strip()
            has_src_file = bool(src_rel and (get_data_dir() / src_rel).exists())
            m["source_page_url"] = f"/api/media/data/{src_rel}" if has_src_file else ""
            # 关联所属上传批次的全部整页原图（即使历史错题未保存 source_page_path，也可按试卷/日期找回重裁）
            if has_src_file and src_rel in pages_by_relpath:
                src_pages = pages_by_relpath[src_rel]
            elif has_src_file:
                src_pages = [{"page": 1, "path": src_rel, "url": m["source_page_url"], "w": 0, "h": 0}]
            elif not m.get("source_qid"):
                src_pages = pages_by_exam_id.get(m["exam_id"]) or pages_by_date.get(m["created_at"]) or []
            else:
                src_pages = []
            m["source_pages"] = src_pages
            m["can_recrop"] = bool(src_pages)
            m["has_figure"] = bool(m.get("has_figure", 0))
            m["teach"] = bool(m["teach"])
            m["guard_passed"] = bool(m["guard_passed"])
            m["checks"] = checks
            m["status"] = status
            m["done_count"] = done_cnt
            m["ok_count"] = ok_cnt
            self_used = 1 if (m.get("source_qid") and m.get("source_qid") not in sm_ids) else 0
            m["pool_count"] = max(0, kp_counts.get(m["kp"], 0) - same_kp_used - self_used)
            m["raw_pool_count"] = raw_kp_counts.get(m["kp"], 0)
            out_mistakes.append(m)

        return {"exams": exams, "mistakes": out_mistakes}


@app.get("/api/mistakes/{mistake_id}/pool")
def get_mistake_pool(
    mistake_id: str,
    source: str = Query("auto"),
    page: int = Query(1, ge=1),
    page_size: int = Query(6, ge=1, le=20),
):
    with db_session() as conn:
        m = conn.execute(
            "SELECT subject, kp, qno, kaofa, source_qid, same_method_json FROM mistakes WHERE id=?",
            (mistake_id,),
        ).fetchone()
        if not m:
            raise HTTPException(404, "未找到该错题")
        m_sub = _norm_subject(m["subject"])
        excl = set(json.loads(m["same_method_json"] or "[]"))
        if m["source_qid"]:
            excl.add(m["source_qid"])

        clean_rows = conn.execute(
            "SELECT * FROM questions WHERE subject=? AND kp=? ORDER BY CAST(year AS INTEGER) DESC, num ASC",
            (m_sub, m["kp"]),
        ).fetchall()
        clean_filtered = [r for r in clean_rows if r["qid"] not in excl]
        clean_same_kp = len(clean_filtered) > 0
        if not clean_filtered and "." in m["kp"]:
            ch_prefix = m["kp"].split(".")[0] + ".%"
            near_rows = conn.execute(
                "SELECT * FROM questions WHERE subject=? AND kp LIKE ? AND kp!=? ORDER BY kp ASC, num ASC",
                (m_sub, ch_prefix, m["kp"]),
            ).fetchall()
            clean_filtered = [r for r in near_rows if r["qid"] not in excl]
        clean_total = len(clean_filtered)

        # 检查本机私人历年原卷池（按学科隔离）
        raw_filtered = []
        rconn = _open_private_raw_db(m_sub)
        if rconn:
            try:
                rrows = rconn.execute(
                    "SELECT * FROM raw_questions WHERE kp=? ORDER BY CAST(year AS INTEGER) DESC, exam ASC, num ASC",
                    (m["kp"],),
                ).fetchall()
                target_kind = _infer_q_kind(qno=m["qno"] or "", kaofa=m["kaofa"] or "")
                # 同题型（选择/填空/解答）排前面，再按年份倒序，让加练更贴合错题题型
                scored_raw = []
                for rr in rrows:
                    if rr["qid"] in excl:
                        continue
                    ck = _infer_q_kind(section=rr["section"] or "")
                    rank = 0 if ck == target_kind else (1 if {ck, target_kind} <= {"choice", "fill"} else 2)
                    scored_raw.append((rank, -int(rr["year"] or 0), rr["exam"] or "", int(rr["num"] or 0), rr))
                scored_raw.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
                raw_filtered = [t[4] for t in scored_raw]
            finally:
                rconn.close()
        raw_total = len(raw_filtered)

        # source=auto：本机有同考点原卷时优先直出原卷扫描池（上方已给 3 道精编母题），用户可一键切换精编母题池
        if source == "raw" and raw_total > 0:
            active_source = "raw"
        elif source == "clean":
            active_source = "clean"
        else:
            active_source = "raw" if raw_total > 0 else "clean"

        if active_source == "raw":
            chunk = raw_filtered[(page - 1) * page_size : page * page_size]
            items = [_format_raw_question(r) for r in chunk]
            total = raw_total
        else:
            lic = get_license_status()
            pack_key = get_pack_key("sh-hujiao-8a") if lic["activated"] else None
            chunk = clean_filtered[(page - 1) * page_size : page * page_size]
            items = [_format_question(r, pack_key) for r in chunk]
            total = clean_total

        return {
            "source": active_source,
            "raw_available": raw_total > 0,
            "raw_total": raw_total,
            "clean_total": clean_total,
            "clean_same_kp": clean_same_kp,
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items,
        }


# ---------------- 6. 云端打卡与一键加错题 ----------------
class AttemptIn(BaseModel):
    student_id: int = 1
    target_type: str  # 'mistake_check' | 'question' | 'kp_read'
    target_id: str
    mistake_id: str = ""
    result: str  # 'ok' | 'no' | 'read' | '' (清空)


@app.post("/api/attempts")
def save_attempt(body: AttemptIn):
    with db_session() as conn:
        if not body.result:
            conn.execute(
                "DELETE FROM attempts WHERE student_id=? AND target_type=? AND target_id=? AND mistake_id=?",
                (body.student_id, body.target_type, body.target_id, body.mistake_id),
            )
        else:
            conn.execute(
                """INSERT INTO attempts (student_id, target_type, target_id, mistake_id, result, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(student_id, target_type, target_id, mistake_id)
                   DO UPDATE SET result=excluded.result, updated_at=excluded.updated_at""",
                (body.student_id, body.target_type, body.target_id, body.mistake_id, body.result, now_iso()),
            )
    return {"ok": True}


class QuickAddMistakeIn(BaseModel):
    student_id: int = 1
    qid: str


def _dedup_exact_mistakes(conn) -> int:
    """安全清理早期未去重时反复点击「+ 收入错题本」产生的同 source_qid 冗余副本（严格保留有作答记录/最新的一份）。"""
    dup_groups = conn.execute(
        """SELECT student_id, source_qid FROM mistakes
           WHERE coalesce(source_qid, '') != ''
           GROUP BY student_id, source_qid HAVING COUNT(*) > 1"""
    ).fetchall()
    removed = 0
    for grp in dup_groups:
        rows = conn.execute(
            "SELECT id, exam_id, created_at FROM mistakes WHERE student_id=? AND source_qid=?",
            (grp["student_id"], grp["source_qid"]),
        ).fetchall()
        scored = []
        for r in rows:
            att_cnt = conn.execute(
                "SELECT COUNT(*) FROM attempts WHERE student_id=? AND target_type='mistake_check' AND mistake_id=?",
                (grp["student_id"], r["id"]),
            ).fetchone()[0]
            scored.append((att_cnt, str(r["created_at"] or ""), r["id"], r["exam_id"]))
        scored.sort(reverse=True)
        # 保留第 1 条（打卡最多/最新），删除其余冗余副本（若副本有零星打卡也不删，绝对安全）
        for att_cnt, _, mid, eid in scored[1:]:
            if att_cnt > 0:
                continue
            conn.execute("DELETE FROM mistakes WHERE id=?", (mid,))
            removed += 1
            left = conn.execute("SELECT COUNT(*) FROM mistakes WHERE exam_id=?", (eid,)).fetchone()[0]
            if left == 0:
                conn.execute("DELETE FROM exams WHERE id=?", (eid,))
    return removed


@app.post("/api/mistakes/from-question")
def add_mistake_from_question(body: QuickAddMistakeIn):
    """在真题库刷错题时一键加入错题本：自动按 (student_id, source_qid) 去重；完整保留题干/SVG/答案/五步剥洋葱解析，并自动匹配 2~3 道同考法检验题。"""
    with db_session() as conn:
        existing = conn.execute(
            "SELECT id, exam_id FROM mistakes WHERE student_id=? AND source_qid=? ORDER BY created_at DESC LIMIT 1",
            (body.student_id, body.qid),
        ).fetchone()
        if existing:
            return {
                "ok": True,
                "id": existing["id"],
                "exam_id": existing["exam_id"],
                "already_exists": True,
                "message": "该题已在错题本中，已自动去重，不会重复收录",
            }
        q = conn.execute("SELECT * FROM questions WHERE qid=?", (body.qid,)).fetchone()
        is_raw = False
        q_sub = "数学"
        if q:
            q_sub = _norm_subject(q["subject"])
        else:
            for cand_sub in ("语文", "英语", "化学", "物理", "数学"):
                rconn = _open_private_raw_db(cand_sub)
                if not rconn:
                    continue
                try:
                    rq = rconn.execute("SELECT * FROM raw_questions WHERE qid=?", (body.qid,)).fetchone()
                    if rq:
                        q = dict(rq)
                        q_sub = _norm_subject(q.get("subject") or cand_sub)
                        is_raw = True
                        break
                finally:
                    rconn.close()
        if not q:
            raise HTTPException(404, "题目不存在")
        lic = get_license_status()
        pack_key = get_pack_key((q["curriculum_key"] if not is_raw else "sh-hujiao-8a") or "sh-hujiao-8a") if lic["activated"] else None
        q_fmt = _format_raw_question(q) if is_raw else _format_question(q, pack_key)

        today = datetime.now().strftime("%Y-%m-%d")
        exam_id = f"{today}_真题库错题收录" if q_sub == "数学" else f"{today}_{q_sub}真题库错题收录"
        conn.execute(
            """INSERT OR IGNORE INTO exams (id, student_id, subject, date, title, source, note, created_at)
               VALUES (?, ?, ?, ?, ?, '真题库一键收录', '', ?)""",
            (exam_id, body.student_id, q_sub, today, f"{q_sub}真题库刷题错题本" if q_sub != "数学" else "真题库刷题错题本", now_iso()),
        )
        sm_ids = _pick_same_method_qids(
            conn,
            q["kp"],
            exclude_qid=q["qid"],
            pack_key=pack_key,
            limit=3,
            qno=f"{q['section']}第{q['num']}题",
            kaofa=q["exam"] or "",
            stem_txt=q_fmt.get("stem_txt") or "",
            subject=q_sub,
        )
        rich = q_fmt.get("rich") or {}
        steps = _extract_steps_from_question(q_fmt)
        wrong_txt = rich.get("pitfalls") or "从历年真题库标记做错，需重点复盘本题条件拆解与易错坑。"
        why_txt = rich.get("key_point") or "请对照下方解析，定位自己卡住的核心概念或推演环节。"
        fix_txt = rich.get("scholar_tips") or "先独立复述一遍破题思路，再完成下方同考法检验题。"
        mid = ("ML" if q_sub == "语文" else ("ME" if q_sub == "英语" else ("MC" if q_sub == "化学" else ("MP" if q_sub == "物理" else "M")))) + uuid.uuid4().hex[:5].upper()
        conn.execute(
            """INSERT INTO mistakes
            (id, student_id, exam_id, subject, qno, kp, kaofa, kaofa_kw_json, img_url,
             source_qid, stem_txt, svg_code, rich_json, same_method_json,
             student_ans, correct_ans, wrong_txt, why_txt, fix_txt,
             steps_json, teach, guard_passed, guard_hits_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, ?, ?, ?, ?, '刷题做错', ?, ?, ?, ?, ?, 1, 1, '[]', ?)""",
            (
                mid,
                body.student_id,
                exam_id,
                q_sub,
                f"{q['section']}第 {q['num']} 题",
                q["kp"],
                f"{q['kp_name']} · 真题变式",
                (q_fmt["q_images"][0] if q_fmt["q_images"] else ""),
                q["qid"],
                q_fmt.get("stem_txt") or "",
                q_fmt.get("svg_code") or "",
                json.dumps(rich, ensure_ascii=False) if rich else "",
                json.dumps(sm_ids, ensure_ascii=False),
                q_fmt.get("answer_txt") or q_fmt.get("answer_safe") or "见下方解题步骤",
                wrong_txt,
                why_txt,
                fix_txt,
                json.dumps(steps, ensure_ascii=False),
                today,
            ),
        )
    return {"ok": True, "id": mid}


class UpdateMistakeIn(BaseModel):
    qno: Optional[str] = None
    kp: Optional[str] = None
    stem_txt: Optional[str] = None
    has_figure: Optional[bool] = None
    kaofa: Optional[str] = None
    student_ans: Optional[str] = None
    correct_ans: Optional[str] = None
    wrong_txt: Optional[str] = None
    why_txt: Optional[str] = None
    fix_txt: Optional[str] = None
    steps: Optional[List[str]] = None
    teach: Optional[bool] = None
    rematch_checks: bool = False


@app.put("/api/mistakes/{mistake_id}")
def update_mistake(mistake_id: str, body: UpdateMistakeIn):
    """编辑已入库错题的题干、考点、答案、诊断与解题步骤（自动复核八上超纲护栏）。"""
    with db_session() as conn:
        row = conn.execute("SELECT * FROM mistakes WHERE id=?", (mistake_id,)).fetchone()
        if not row:
            raise HTTPException(404, "错题卡不存在")
        stu = conn.execute("SELECT * FROM students WHERE id=?", (row["student_id"],)).fetchone()
        ai = conn.execute("SELECT guard_enabled FROM ai_configs LIMIT 1").fetchone()
        m_sub = _norm_subject(row["subject"])
        rules = _student_forbidden_rules(stu, m_sub) if (stu and ai and ai["guard_enabled"]) else []

        qno = body.qno if body.qno is not None else row["qno"]
        kp = body.kp.strip() if body.kp is not None else row["kp"]
        stem_txt = body.stem_txt if body.stem_txt is not None else row["stem_txt"]
        has_figure = (1 if body.has_figure else 0) if body.has_figure is not None else int(row["has_figure"] or 0)
        kaofa = body.kaofa if body.kaofa is not None else row["kaofa"]
        student_ans = body.student_ans if body.student_ans is not None else row["student_ans"]
        correct_ans = body.correct_ans if body.correct_ans is not None else row["correct_ans"]
        wrong_txt = body.wrong_txt if body.wrong_txt is not None else row["wrong_txt"]
        why_txt = body.why_txt if body.why_txt is not None else row["why_txt"]
        fix_txt = body.fix_txt if body.fix_txt is not None else row["fix_txt"]
        steps = body.steps if body.steps is not None else json.loads(row["steps_json"] or "[]")
        teach = (1 if body.teach else 0) if body.teach is not None else int(row["teach"] or 0)

        ok_guard, hits = check_guard([wrong_txt, why_txt, fix_txt] + list(steps or []), rules)

        sm_json = row["same_method_json"]
        if body.rematch_checks or (body.kp is not None and kp and kp != row["kp"]):
            lic = get_license_status()
            pack_key = get_pack_key((stu["curriculum_key"] if stu else "") or "sh-hujiao-8a") if lic["activated"] else None
            kw = json.loads(row["kaofa_kw_json"] or "[]")
            sm_ids = _pick_same_method_qids(
                conn,
                kp,
                exclude_qid=row["source_qid"] or "",
                kaofa_kw=kw,
                pack_key=pack_key,
                limit=3,
                qno=qno,
                kaofa=kaofa,
                stem_txt=stem_txt,
                subject=m_sub,
            )
            sm_json = json.dumps(sm_ids, ensure_ascii=False)

        conn.execute(
            """UPDATE mistakes
               SET qno=?, kp=?, stem_txt=?, has_figure=?, kaofa=?, student_ans=?, correct_ans=?,
                   wrong_txt=?, why_txt=?, fix_txt=?, steps_json=?, teach=?,
                   guard_passed=?, guard_hits_json=?, same_method_json=?
               WHERE id=?""",
            (
                qno, kp, stem_txt, has_figure, kaofa, student_ans, correct_ans,
                wrong_txt, why_txt, fix_txt, json.dumps(steps, ensure_ascii=False), teach,
                1 if ok_guard else 0, json.dumps(hits, ensure_ascii=False), sm_json,
                mistake_id,
            ),
        )
    return {"ok": True, "id": mistake_id, "guard_passed": ok_guard, "guard_hits": hits}


class RecropMistakeIn(BaseModel):
    box: Dict[str, float]
    source_page_path: Optional[str] = None


@app.post("/api/mistakes/{mistake_id}/recrop")
def recrop_mistake(mistake_id: str, body: RecropMistakeIn):
    """按用户手拖坐标重新从原卷大图裁切单题图（不重新消耗 AI API 费用）。"""
    with db_session() as conn:
        row = conn.execute("SELECT * FROM mistakes WHERE id=?", (mistake_id,)).fetchone()
        if not row:
            raise HTTPException(404, "错题卡不存在")
        rel = (body.source_page_path or row["source_page_path"] or "").strip().replace("\\", "/")
        if not rel:
            raise HTTPException(400, "该错题缺少原卷页路径，请先选择对应的整页原卷图")
        base_resolved = get_data_dir().resolve()
        src_img = (get_data_dir() / rel).resolve()
        try:
            src_img.relative_to(base_resolved)
        except ValueError:
            raise HTTPException(400, "非法文件路径")
        if not src_img.is_file():
            raise HTTPException(404, "原卷照片文件不存在，可能已被手动清理")

        norm_box = normalize_ai_box(body.box)
        crop_dst = get_cropped_dir() / f"{mistake_id}.jpg"
        crop_box_normalized(src_img, crop_dst, norm_box)
        img_url = f"/api/media/data/cropped/{mistake_id}.jpg?v={int(time.time() * 1000)}"
        conn.execute(
            "UPDATE mistakes SET img_url=?, source_page_path=?, crop_box_json=? WHERE id=?",
            (img_url, rel, json.dumps(norm_box, ensure_ascii=False), mistake_id),
        )
    return {
        "ok": True,
        "id": mistake_id,
        "img_url": img_url,
        "crop_box": norm_box,
        "source_page_path": rel,
        "source_page_url": f"/api/media/data/{rel}",
    }


@app.delete("/api/mistakes/{mistake_id}")
def delete_mistake(mistake_id: str):
    """删除误识别/重复拆分的错题卡及对应裁剪图，若所属试卷已空则自动清理空试卷头。"""
    with db_session() as conn:
        row = conn.execute("SELECT id, exam_id FROM mistakes WHERE id=?", (mistake_id,)).fetchone()
        if not row:
            raise HTTPException(404, "错题卡不存在")
        exam_id = row["exam_id"]
        conn.execute("DELETE FROM attempts WHERE target_type IN ('mistake_check', 'mistake_manual_pass') AND mistake_id=?", (mistake_id,))
        conn.execute("DELETE FROM mistakes WHERE id=?", (mistake_id,))
        rem = conn.execute("SELECT COUNT(*) AS cnt FROM mistakes WHERE exam_id=?", (exam_id,)).fetchone()["cnt"]
        if rem == 0:
            conn.execute("DELETE FROM exams WHERE id=?", (exam_id,))
    crop_file = get_cropped_dir() / f"{mistake_id}.jpg"
    try:
        if crop_file.is_file():
            crop_file.unlink()
    except Exception:
        pass
    return {"ok": True, "deleted_id": mistake_id}


# ---------------- 7. 家长中心：BYOK 自备 AI 接口与双孩档案 ----------------
@app.get("/api/settings/ai")
def get_ai_settings():
    with db_session() as conn:
        row = conn.execute("SELECT * FROM ai_configs LIMIT 1").fetchone()
        if not row:
            return {}
        plain = decrypt_secret(row["api_key_enc"]) if row["api_key_enc"] else ""
        byok_ready = bool(row["base_url"] and (row["vision_model"] or row["text_model"]))
        active_mode = "official_promo" if (row["provider"] == "official_promo" or not byok_ready) else "byok"
        return {
            "provider": row["provider"],
            "mode": active_mode,
            "byok_configured": byok_ready,
            "base_url": row["base_url"],
            "api_key_masked": mask_secret(plain),
            "has_api_key": bool(plain),
            "vision_model": row["vision_model"],
            "text_model": row["text_model"],
            "guard_enabled": bool(row["guard_enabled"]),
            "last_tested_at": row["last_tested_at"] or "",
            "last_test_ok": bool(row["last_test_ok"]),
            "last_test_msg": row["last_test_msg"] or "",
        }


@app.get("/api/settings/ai/promo-quota")
async def get_promo_quota():
    """查询本设备在官方推广免费识卷通道的实时剩余页数（未激活 10 页 / 已激活 50 页 / 全站 500 页）。"""
    return await fetch_promo_quota(LICENSE_SERVER_URL, get_device_id(), get_saved_license_token())


class AiConfigIn(BaseModel):
    provider: str = "openai_compat"
    base_url: str = ""
    api_key: Optional[str] = None  # None 表示保持原密钥不变；空串表示清空
    vision_model: str = ""
    text_model: str = ""
    guard_enabled: bool = True


@app.put("/api/settings/ai")
def update_ai_settings(body: AiConfigIn):
    with db_session() as conn:
        row = conn.execute("SELECT id, api_key_enc FROM ai_configs LIMIT 1").fetchone()
        enc = row["api_key_enc"]
        if body.api_key is not None:
            enc = encrypt_secret(body.api_key.strip()) if body.api_key.strip() else ""
        conn.execute(
            """UPDATE ai_configs
               SET provider=?, base_url=?, api_key_enc=?, vision_model=?, text_model=?, guard_enabled=?, updated_at=?
               WHERE id=?""",
            (
                body.provider,
                _normalize_base_url(body.base_url),
                enc,
                body.vision_model.strip(),
                body.text_model.strip(),
                1 if body.guard_enabled else 0,
                now_iso(),
                row["id"],
            ),
        )
    return {"ok": True, **get_ai_settings()}


class AiModelsIn(BaseModel):
    base_url: Optional[str] = None
    api_key: Optional[str] = None


@app.post("/api/settings/ai/models")
async def list_ai_models(body: AiModelsIn):
    with db_session() as conn:
        row = conn.execute("SELECT * FROM ai_configs LIMIT 1").fetchone()
        base_url = body.base_url if body.base_url is not None else row["base_url"]
        api_key = body.api_key if body.api_key is not None else (decrypt_secret(row["api_key_enc"]) if row["api_key_enc"] else "")
    return await fetch_models(base_url, api_key)


class AiTestIn(BaseModel):
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    channel: str = "vision"  # 'vision' | 'text'


@app.post("/api/settings/ai/test")
async def test_ai_settings(body: AiTestIn):
    with db_session() as conn:
        row = conn.execute("SELECT * FROM ai_configs LIMIT 1").fetchone()
        base_url = body.base_url if body.base_url is not None else row["base_url"]
        api_key = body.api_key if body.api_key is not None else (decrypt_secret(row["api_key_enc"]) if row["api_key_enc"] else "")
        model = body.model or (row["vision_model"] if body.channel == "vision" else row["text_model"]) or row["vision_model"] or row["text_model"]
    res = await test_connection(base_url, api_key, model)
    with db_session() as conn:
        conn.execute(
            "UPDATE ai_configs SET last_tested_at=?, last_test_ok=?, last_test_msg=? WHERE id=?",
            (now_iso(), 1 if res["ok"] else 0, res["message"], row["id"]),
        )
    return res


class StudentUpdateIn(BaseModel):
    name: str
    avatar: str = "👧"
    region: str = "上海"
    textbook: str = "沪教版"
    stage: str = "初中"
    grade_term: str = "八年级上"
    forbidden_rules: List[str] = DEFAULT_FORBIDDEN_RULES
    physics_forbidden_rules: Optional[List[str]] = None
    chemistry_forbidden_rules: Optional[List[str]] = None
    english_forbidden_rules: Optional[List[str]] = None
    chinese_forbidden_rules: Optional[List[str]] = None


@app.put("/api/students/{student_id}")
def update_student(student_id: int, body: StudentUpdateIn):
    with db_session() as conn:
        sets = [
            "name=?", "avatar=?", "region=?", "textbook=?", "stage=?", "grade_term=?",
            "forbidden_rules_json=?",
        ]
        vals: List[Any] = [
            body.name.strip() or "学生",
            body.avatar,
            body.region,
            body.textbook,
            body.stage,
            body.grade_term,
            json.dumps(body.forbidden_rules, ensure_ascii=False),
        ]
        if body.physics_forbidden_rules is not None:
            sets.append("physics_forbidden_rules_json=?")
            vals.append(json.dumps(body.physics_forbidden_rules, ensure_ascii=False))
        if body.chemistry_forbidden_rules is not None:
            sets.append("chemistry_forbidden_rules_json=?")
            vals.append(json.dumps(body.chemistry_forbidden_rules, ensure_ascii=False))
        if body.english_forbidden_rules is not None:
            sets.append("english_forbidden_rules_json=?")
            vals.append(json.dumps(body.english_forbidden_rules, ensure_ascii=False))
        if body.chinese_forbidden_rules is not None:
            sets.append("chinese_forbidden_rules_json=?")
            vals.append(json.dumps(body.chinese_forbidden_rules, ensure_ascii=False))
        vals.append(student_id)
        conn.execute(f"UPDATE students SET {', '.join(sets)} WHERE id=?", vals)
    return {"ok": True}


# ---------------- 8. 手机直接拍照 / 电脑拖图上传 → BYOK 识别 → 确认入库 ----------------
def _detect_lan_ips() -> List[str]:
    ips: List[str] = []
    # 1. 优先通过本地路由表探测默认出网网卡的局域网 IPv4（不发出真实流量）
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("223.5.5.5", 80))
        primary = s.getsockname()[0]
        s.close()
        if primary and not primary.startswith("127."):
            ips.append(primary)
    except Exception:
        pass
    # 2. 补充扫描本机其他局域网 IPv4（兼容多网卡/热点，便于用户手工切换）
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith(("127.", "169.254.")) and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips or ["127.0.0.1"]


@app.get("/api/network/lan")
def get_lan_info(request: Request, student_id: int = 1, port: int = 8000):
    if is_cloud_mode():
        public_origin = os.environ.get("LEARNBOX_CLOUD_URL", "").strip().rstrip("/")
        if not public_origin:
            proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "https").split(",")[0].strip()
            host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(",")[0].strip()
            public_origin = f"{proto}://{host}" if host else "https://app.learnbox.cc"
        sp = current_space()
        qt = sign_qr_login_token(sp["space_id"], str(sp.get("code_hash") or "")) if sp else ""
        qt_q = f"&qt={qt}" if qt else ""
        return {
            "cloud_mode": True,
            "public_origin": public_origin,
            "qr_token": qt,
            "lan_ip": "",
            "port": 443,
            "all_ips": [],
            "workbench_url": f"{public_origin}/?student={student_id}{qt_q}",
            "mobile_snap_url": f"{public_origin}/?snap=1&student={student_id}{qt_q}",
        }
    ips = _detect_lan_ips()
    primary = ips[0]
    return {
        "cloud_mode": False,
        "lan_ip": primary,
        "port": port,
        "all_ips": ips,
        "workbench_url": f"http://{primary}:{port}/?student={student_id}",
        "mobile_snap_url": f"http://{primary}:{port}/?snap=1&student={student_id}",
    }


@app.get("/api/uploads/latest")
def get_latest_upload(student_id: int = 1, after: str = "", subject: str = "数学"):
    """供电脑端弹窗静默轮询：手机扫码刚拍完上传后，电脑端 3 秒内自动接管进入 AI 识别。"""
    sub = _norm_subject(subject)
    with db_session() as conn:
        row = conn.execute(
            """SELECT * FROM uploads WHERE student_id=? AND subject=? AND status='uploaded'
               ORDER BY created_at DESC LIMIT 1""",
            (student_id, sub),
        ).fetchone()
        if not row:
            return {"found": False}
        if after and row["created_at"] <= after:
            return {"found": False}
        return {
            "found": True,
            "upload_id": row["id"],
            "exam_date": row["exam_date"],
            "exam_title": row["exam_title"],
            "created_at": row["created_at"],
            "files": json.loads(row["files_json"] or "[]"),
        }


MAX_UPLOAD_PAGES = 6
MAX_SINGLE_IMAGE_MB = 15


@app.post("/api/uploads")
async def upload_exam_photos(
    files: List[UploadFile] = File(...),
    student_id: int = Form(1),
    subject: str = Form("数学"),
    exam_title: str = Form(""),
    exam_date: str = Form(""),
    rotations: str = Form("[]"),
    auto_orient: bool = Form(True),
    client_analyze: bool = Form(False),
):
    sub = _norm_subject(subject)
    if not files:
        raise HTTPException(400, "请至少选择一张试卷照片")
    if len(files) > MAX_UPLOAD_PAGES:
        raise HTTPException(
            400,
            f"单次最多上传 {MAX_UPLOAD_PAGES} 张试卷照片（您本次选择了 {len(files)} 张）。"
            f"一套初中{sub}试卷通常 4~6 页，按套分批上传可避免识别超时、节省您的 API 费用，也更方便按试卷名归档错题本。",
        )
    try:
        rot_list = json.loads(rotations or "[]")
        if not isinstance(rot_list, list):
            rot_list = []
    except Exception:
        rot_list = []
    lic = get_license_status()
    if not lic["activated"]:
        with db_session() as conn:
            up_cnt = conn.execute("SELECT COUNT(*) FROM uploads").fetchone()[0]
        if not can_upload_mistake(up_cnt, lic):
            raise HTTPException(403, f"免费体验版最多支持拍照录入 {lic['free_mistake_limit']} 次试卷，请输入激活码解锁无限次拍照。")
    uid = "up_" + uuid.uuid4().hex[:10]
    save_dir = get_upload_dir() / uid
    save_dir.mkdir(parents=True, exist_ok=True)
    max_bytes = MAX_SINGLE_IMAGE_MB * 1024 * 1024

    # 1. 先校验并暂存原图，收集未手动指定旋转角度的页面统一做全自动方向识别
    raw_paths: List[Path] = []
    manual_degs: List[Optional[int]] = []
    for idx, f in enumerate(files):
        raw_bytes = await f.read()
        if len(raw_bytes) > max_bytes:
            shutil.rmtree(save_dir, ignore_errors=True)
            mb = round(len(raw_bytes) / (1024 * 1024), 1)
            raise HTTPException(
                400,
                f"第 {idx + 1} 张照片（{f.filename or '未命名'}，约 {mb} MB）超过单张 {MAX_SINGLE_IMAGE_MB} MB 上限，请先压缩或重新拍摄后上传。",
            )
        raw_tmp = save_dir / f"raw_{idx+1}"
        raw_tmp.write_bytes(raw_bytes)
        raw_paths.append(raw_tmp)
        mdeg: Optional[int] = None
        if idx < len(rot_list) and rot_list[idx] is not None:
            try:
                v = int(rot_list[idx]) % 360
                if v != 0:
                    mdeg = v
            except Exception:
                mdeg = None
        manual_degs.append(mdeg)

    # 2. 对未手动旋转的页面一次性批量自动识别 0°/90°/180°/270°（约 0.3s/页，0 API 费用）
    auto_degs: Dict[int, int] = {}
    if auto_orient:
        auto_indices = [i for i, md in enumerate(manual_degs) if md is None]
        if auto_indices:
            detected = detect_exam_orientations_batch([raw_paths[i] for i in auto_indices])
            for i, d in zip(auto_indices, detected):
                auto_degs[i] = d

    saved = []
    for idx, raw_tmp in enumerate(raw_paths):
        out_jpg = save_dir / f"p{idx+1}.jpg"
        final_deg = manual_degs[idx] if manual_degs[idx] is not None else auto_degs.get(idx, 0)
        auto_applied = (manual_degs[idx] is None) and (final_deg != 0)
        w, h = normalize_uploaded_photo(raw_tmp, out_jpg, rotate_cw=final_deg)
        raw_tmp.unlink(missing_ok=True)
        saved.append({
            "page": idx + 1,
            "url": f"/api/media/data/uploads/{uid}/p{idx+1}.jpg",
            "path": f"uploads/{uid}/p{idx+1}.jpg",
            "w": w,
            "h": h,
            "auto_rotated": final_deg if auto_applied else 0,
        })

    dt = exam_date.strip() or datetime.now().strftime("%Y-%m-%d")
    init_status = "client_analyzing" if client_analyze else "uploaded"
    with db_session() as conn:
        conn.execute(
            """INSERT INTO uploads (id, student_id, subject, exam_title, exam_date, files_json, detected_json, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, '[]', ?, ?)""",
            (uid, student_id, sub, exam_title.strip(), dt, json.dumps(saved, ensure_ascii=False), init_status, now_iso()),
        )
    return {
        "upload_id": uid,
        "subject": sub,
        "exam_date": dt,
        "exam_title": exam_title.strip(),
        "files": saved,
        "max_pages": MAX_UPLOAD_PAGES,
        "auto_rotated_count": sum(1 for x in saved if x.get("auto_rotated")),
    }


class RotateUploadReq(BaseModel):
    page: int = 0  # 0 表示全部页，>=1 表示仅旋转第 page 页
    angle: int = 90  # 顺时针旋转角度：90 / -90 / 180 / 270


@app.post("/api/uploads/{upload_id}/rotate")
def rotate_upload_pages(upload_id: str, body: RotateUploadReq):
    """原地顺/逆时针旋正已上传的试卷照片（修复手机平拍俯拍时重力感应判错导致的横版躺倒），同步刷新宽高与框选坐标。"""
    deg = int(body.angle or 90) % 360
    if deg not in (90, 180, 270):
        raise HTTPException(400, "仅支持 90° / -90° / 180° 旋转")
    with db_session() as conn:
        up = conn.execute("SELECT * FROM uploads WHERE id=?", (upload_id,)).fetchone()
        if not up:
            raise HTTPException(404, "上传记录不存在")
        files = json.loads(up["files_json"] or "[]")
        detected = json.loads(up["detected_json"] or "[]")

    stamp = int(datetime.now().timestamp() * 1000)
    rotated_pages = set()
    url_map: Dict[int, str] = {}
    for f in files:
        pno = int(f.get("page") or 0)
        if body.page == 0 or pno == body.page:
            rel_path = f.get("path") or ""
            img_path = get_data_dir() / rel_path
            if not img_path.exists():
                raise HTTPException(404, f"第 {pno} 页原图文件不存在")
            nw, nh = rotate_image_inplace(img_path, deg)
            f["w"] = nw
            f["h"] = nh
            base_url = (f.get("url") or f"/api/media/data/{rel_path}").split("?", 1)[0]
            f["url"] = f"{base_url}?v={stamp}"
            rotated_pages.add(pno)
            url_map[pno] = f["url"]

    if not rotated_pages:
        raise HTTPException(404, f"未找到第 {body.page} 页试卷照片")

    for it in detected:
        pno = int(it.get("page") or 1)
        if pno in rotated_pages:
            it["page_url"] = url_map[pno]
            if it.get("box"):
                it["box"] = rotate_box_cw(it["box"], deg)

    with db_session() as conn:
        conn.execute(
            "UPDATE uploads SET files_json=?, detected_json=? WHERE id=?",
            (json.dumps(files, ensure_ascii=False), json.dumps(detected, ensure_ascii=False), upload_id),
        )
    return {
        "ok": True,
        "upload_id": upload_id,
        "rotated_pages": sorted(rotated_pages),
        "files": files,
        "items": detected,
    }


# 异步识卷任务注册表（按 (tenant_dir, upload_id) 隔离，彻底免疫手机 5G/Wi-Fi 切换与 Cloudflare 100s 长连接超时）
_ANALYZE_JOBS: Dict[Tuple[str, str], Dict[str, Any]] = {}


def _prune_analyze_jobs() -> None:
    now = time.time()
    stale = [k for k, v in _ANALYZE_JOBS.items() if now - float(v.get("updated_at") or v.get("started_at") or 0) > 900]
    for k in stale:
        _ANALYZE_JOBS.pop(k, None)


async def _execute_analyze_upload(
    upload_id: str,
    page: Optional[int] = None,
    single: bool = False,
    deep_think: bool = False,
    job_key: Optional[Tuple[str, str]] = None,
) -> Dict[str, Any]:
    """核心逐页/单题容错识别逻辑（供同步 /analyze 与异步 /analyze-start 共用）。"""
    with db_session() as conn:
        up = conn.execute("SELECT * FROM uploads WHERE id=?", (upload_id,)).fetchone()
        if not up:
            raise HTTPException(404, "上传记录不存在")
        sub = _norm_subject(up["subject"])
        stu = conn.execute("SELECT * FROM students WHERE id=?", (up["student_id"],)).fetchone()
        ai = conn.execute("SELECT * FROM ai_configs LIMIT 1").fetchone()
        kp_rows = [
            dict(r)
            for r in conn.execute(
                "SELECT kp, name FROM knowledge_points WHERE curriculum_key=? AND subject=? ORDER BY sort_order",
                (stu["curriculum_key"], sub),
            ).fetchall()
        ]
    base_url = ai["base_url"] or ""
    api_key = decrypt_secret(ai["api_key_enc"]) if ai["api_key_enc"] else ""
    vmodel = ai["vision_model"] or ai["text_model"] or ""
    byok_ready = bool(base_url and vmodel)
    use_promo = (ai["provider"] == "official_promo") or not byok_ready
    rules = _student_forbidden_rules(stu, sub) if ai["guard_enabled"] else []
    grade_lbl = _student_grade_label(stu, sub)
    default_ex_title = f"{sub}练习"
    files = json.loads(up["files_json"] or "[]")
    existing_items = json.loads(up["detected_json"] or "[]") if page is not None else []

    target_files = [f for f in files if f["page"] == page] if page is not None else files
    if not target_files:
        raise HTTPException(404, f"未找到第 {page} 页试卷照片")

    if job_key and job_key in _ANALYZE_JOBS:
        _ANALYZE_JOBS[job_key]["total_pages"] = len(target_files)
        _ANALYZE_JOBS[job_key]["done_pages"] = 0

    new_items: List[Dict[str, Any]] = []
    page_errors: List[Dict[str, Any]] = []
    page_warnings: List[Dict[str, Any]] = []
    rec_title = up["exam_title"]
    latest_promo_quota: Optional[Dict[str, Any]] = None
    did = get_device_id() if use_promo else ""
    lic_tok = get_saved_license_token() if use_promo else ""

    for idx_f, f in enumerate(target_files):
        p = get_data_dir() / f["path"]
        try:
            if use_promo:
                res = await analyze_exam_image_via_promo(
                    server_url=LICENSE_SERVER_URL,
                    device_id=did,
                    license_token=lic_tok,
                    image_path=p,
                    kp_catalog=kp_rows,
                    forbidden_rules=rules,
                    grade_label=grade_lbl,
                    subject=sub,
                    single_question=single,
                    deep_think=deep_think,
                )
                if isinstance(res.get("promo_quota"), dict):
                    latest_promo_quota = res["promo_quota"]
            else:
                res = await analyze_exam_image(
                    base_url=base_url,
                    api_key=api_key,
                    vision_model=vmodel,
                    image_path=p,
                    kp_catalog=kp_rows,
                    forbidden_rules=rules,
                    grade_label=grade_lbl,
                    subject=sub,
                    single_question=single,
                    deep_think=deep_think,
                )
            if not rec_title and res.get("exam_title"):
                rec_title = str(res["exam_title"]).strip()
            if res.get("warning"):
                page_warnings.append({"page": f["page"], "message": res["warning"]})
            for it in res.get("items") or []:
                it["page"] = f["page"]
                it["page_path"] = f["path"]
                it["page_url"] = f["url"]
                new_items.append(it)
        except Exception as exc:
            page_errors.append({"page": f["page"], "message": str(exc)})
        finally:
            if job_key and job_key in _ANALYZE_JOBS:
                _ANALYZE_JOBS[job_key]["done_pages"] = idx_f + 1
                _ANALYZE_JOBS[job_key]["updated_at"] = time.time()

    if page is not None:
        kept = [it for it in existing_items if it.get("page") != page]
        merged_items = sorted(kept + new_items, key=lambda x: (int(x.get("page") or 1), str(x.get("qno") or "")))
    else:
        merged_items = new_items

    err_summary = "；".join(f"第{e['page']}页：{e['message']}" for e in page_errors)
    if page is None and len(page_errors) == len(target_files) and not merged_items:
        with db_session() as conn:
            conn.execute("UPDATE uploads SET status='error', error_msg=? WHERE id=?", (err_summary, upload_id))
        raise HTTPException(400, f"AI 识别失败：{err_summary}")

    with db_session() as conn:
        for it in merged_items:
            it["kp"] = _sanitize_kp_code(
                conn,
                stu["curriculum_key"],
                sub,
                it.get("kp", ""),
                kaofa=it.get("kaofa", ""),
                stem_txt=it.get("stem_txt", ""),
                wrong_txt=it.get("wrong_txt", ""),
            )
        conn.execute(
            "UPDATE uploads SET exam_title=?, detected_json=?, status='analyzed', error_msg=? WHERE id=?",
            (rec_title or default_ex_title, json.dumps(merged_items, ensure_ascii=False), err_summary, upload_id),
        )
    return {
        "ok": True,
        "subject": sub,
        "exam_title": rec_title or default_ex_title,
        "items": merged_items,
        "page_errors": page_errors,
        "page_warnings": page_warnings,
        "ai_mode": "official_promo" if use_promo else "byok",
        "promo_quota": latest_promo_quota,
    }


@app.post("/api/uploads/{upload_id}/analyze")
async def analyze_upload(
    upload_id: str,
    page: Optional[int] = Query(None, ge=1),
    single: bool = Query(False),
    deep: bool = Query(False),
):
    """兼容旧版同步识卷接口（保留向后兼容，支持 ?deep=true 深度思考重算）。"""
    return await _execute_analyze_upload(upload_id, page=page, single=single, deep_think=deep)


@app.post("/api/uploads/{upload_id}/analyze-start")
async def start_analyze_upload(
    upload_id: str,
    page: Optional[int] = Query(None, ge=1),
    single: bool = Query(False),
    deep: bool = Query(False),
):
    """异步启动 AI 识卷任务（50ms 立即返回，前端每 1.5s 短轮询 /status，彻底杜绝手机断连与 Cloudflare 524 超时）。"""
    _prune_analyze_jobs()
    with db_session() as conn:
        up = conn.execute("SELECT id, files_json, status FROM uploads WHERE id=?", (upload_id,)).fetchone()
        if not up:
            raise HTTPException(404, "上传记录不存在")
        files = json.loads(up["files_json"] or "[]")
        target_files = [f for f in files if f["page"] == page] if page is not None else files
        if not target_files:
            raise HTTPException(404, f"未找到第 {page} 页试卷照片")

    tdir = get_data_dir()
    meta = current_space()
    job_key = (str(tdir), upload_id)
    existing = _ANALYZE_JOBS.get(job_key)
    if existing and existing.get("status") == "analyzing" and (time.time() - float(existing.get("started_at") or 0)) < 180:
        return {
            "ok": True,
            "upload_id": upload_id,
            "status": "analyzing",
            "reused": True,
            "total_pages": existing.get("total_pages", len(target_files)),
            "done_pages": existing.get("done_pages", 0),
        }

    if page is None:
        with db_session() as conn:
            conn.execute("UPDATE uploads SET status='analyzing', error_msg='' WHERE id=?", (upload_id,))

    now_ts = time.time()
    _ANALYZE_JOBS[job_key] = {
        "status": "analyzing",
        "started_at": now_ts,
        "updated_at": now_ts,
        "total_pages": len(target_files),
        "done_pages": 0,
        "deep_think": bool(deep),
        "result": None,
        "error": "",
    }

    async def _bg_worker():
        toks = set_tenant_context(tdir, meta) if is_cloud_mode() else None
        try:
            res = await _execute_analyze_upload(upload_id, page=page, single=single, deep_think=deep, job_key=job_key)
            _ANALYZE_JOBS[job_key].update({
                "status": "analyzed",
                "updated_at": time.time(),
                "result": res,
                "error": "",
            })
        except HTTPException as he:
            _ANALYZE_JOBS[job_key].update({
                "status": "error",
                "updated_at": time.time(),
                "error": str(he.detail or "AI 识别失败"),
            })
        except Exception as exc:
            _ANALYZE_JOBS[job_key].update({
                "status": "error",
                "updated_at": time.time(),
                "error": f"AI 识别失败：{exc}",
            })
        finally:
            if toks is not None:
                reset_tenant_context(toks)

    asyncio.create_task(_bg_worker())
    return {
        "ok": True,
        "upload_id": upload_id,
        "status": "analyzing",
        "reused": False,
        "total_pages": len(target_files),
        "done_pages": 0,
    }


@app.get("/api/uploads/{upload_id}/status")
def get_upload_analyze_status(upload_id: str):
    """供手机/平板/电脑每 1.5s 短轮询识卷结果（50ms 瞬回，无长连接超时风险）。"""
    tdir = get_data_dir()
    job_key = (str(tdir), upload_id)
    job = _ANALYZE_JOBS.get(job_key)
    if job:
        st = job.get("status")
        if st == "analyzing":
            return {
                "ok": True,
                "status": "analyzing",
                "done_pages": int(job.get("done_pages") or 0),
                "total_pages": int(job.get("total_pages") or 1),
                "elapsed_sec": int(max(0, time.time() - float(job.get("started_at") or time.time()))),
            }
        if st == "analyzed" and isinstance(job.get("result"), dict):
            return {"status": "analyzed", **job["result"]}
        if st == "error":
            return {"ok": False, "status": "error", "error": job.get("error") or "AI 识别失败"}

    with db_session() as conn:
        up = conn.execute("SELECT * FROM uploads WHERE id=?", (upload_id,)).fetchone()
        if not up:
            raise HTTPException(404, "上传记录不存在")
        st = up["status"] or "uploaded"
        if st == "analyzed":
            items = json.loads(up["detected_json"] or "[]")
            return {
                "ok": True,
                "status": "analyzed",
                "subject": _norm_subject(up["subject"]),
                "exam_title": up["exam_title"] or "",
                "items": items,
                "page_errors": [],
                "page_warnings": [],
                "promo_quota": None,
            }
        if st == "error":
            return {"ok": False, "status": "error", "error": up["error_msg"] or "AI 识别失败"}
        return {"ok": True, "status": st, "done_pages": 0, "total_pages": len(json.loads(up["files_json"] or "[]"))}


class ConfirmItem(BaseModel):
    page: int = 1
    page_path: str
    qno: str
    kp: str = "19.1"
    stem_txt: str = ""
    has_figure: bool = False
    kaofa: str = ""
    kaofa_kw: List[str] = []
    student_ans: str = ""
    correct_ans: str = ""
    wrong_txt: str = ""
    why_txt: str = ""
    fix_txt: str = ""
    steps: List[str] = []
    teach: bool = True
    user_adjusted: bool = False
    box: Dict[str, float] = {"x": 0.02, "y": 0.05, "w": 0.96, "h": 0.3}


class ConfirmUploadIn(BaseModel):
    exam_title: str = "数学练习"
    exam_date: str = ""
    items: List[ConfirmItem]


@app.post("/api/uploads/{upload_id}/confirm")
def confirm_upload(upload_id: str, body: ConfirmUploadIn):
    with db_session() as conn:
        up = conn.execute("SELECT * FROM uploads WHERE id=?", (upload_id,)).fetchone()
        if not up:
            raise HTTPException(404, "上传记录不存在")
        sub = _norm_subject(up["subject"])
        stu = conn.execute("SELECT * FROM students WHERE id=?", (up["student_id"],)).fetchone()
        ai = conn.execute("SELECT guard_enabled FROM ai_configs LIMIT 1").fetchone()
        rules = _student_forbidden_rules(stu, sub) if (ai and ai["guard_enabled"]) else []

        dt = body.exam_date.strip() or up["exam_date"] or datetime.now().strftime("%Y-%m-%d")
        title = body.exam_title.strip() or up["exam_title"] or f"{sub}练习"
        exam_id = f"{dt}_{title}" if sub == "数学" else f"{dt}_{sub}_{title}"
        conn.execute(
            """INSERT OR IGNORE INTO exams (id, student_id, subject, date, title, source, note, created_at)
               VALUES (?, ?, ?, ?, ?, '手机/网页拍照直传', '', ?)""",
            (exam_id, up["student_id"], sub, dt, title, now_iso()),
        )

        created_ids = []
        skipped_duplicates = 0
        # 防止误双击「确认入库」或同卷同题号重复入库
        existing_in_exam = {
            (_qno_sort_key(r["qno"] or ""), str(r["kp"] or "").strip())
            for r in conn.execute(
                "SELECT qno, kp FROM mistakes WHERE student_id=? AND exam_id=?",
                (up["student_id"], exam_id),
            ).fetchall()
        }
        for idx, it in enumerate(body.items):
            clean_kp = _sanitize_kp_code(
                conn,
                stu["curriculum_key"] or "sh-hujiao-8a",
                sub,
                it.kp,
                kaofa=it.kaofa,
                stem_txt=it.stem_txt,
                wrong_txt=it.wrong_txt,
            )
            it.kp = clean_kp
            dedup_key = (_qno_sort_key(it.qno or ""), str(it.kp or "").strip())
            if dedup_key[0][0] < 99999 and dedup_key in existing_in_exam:
                skipped_duplicates += 1
                continue
            existing_in_exam.add(dedup_key)
            mid = ("ML" if sub == "语文" else ("ME" if sub == "英语" else ("MC" if sub == "化学" else ("MP" if sub == "物理" else "M")))) + uuid.uuid4().hex[:5].upper()
            src_img = get_data_dir() / it.page_path
            crop_dst = get_cropped_dir() / f"{mid}.jpg"
            img_url = ""
            final_box = normalize_ai_box(it.box)
            if src_img.exists():
                if not it.user_adjusted:
                    final_box, _ = snap_and_check_box(src_img, final_box, auto_snap=False)
                crop_box_normalized(src_img, crop_dst, final_box)
                img_url = f"/api/media/data/cropped/{mid}.jpg"

            # 按考点 + 关键词自动从对应学科真题库挑 2~3 道同考法题
            lic = get_license_status()
            pack_key = get_pack_key(stu["curriculum_key"] or "sh-hujiao-8a") if lic["activated"] else None
            sm_ids = _pick_same_method_qids(
                conn,
                it.kp,
                kaofa_kw=it.kaofa_kw,
                pack_key=pack_key,
                limit=3,
                qno=it.qno,
                kaofa=it.kaofa,
                stem_txt=it.stem_txt,
                subject=sub,
            )

            ok_guard, hits = check_guard(
                [it.wrong_txt, it.why_txt, it.fix_txt] + list(it.steps or []), rules
            )
            conn.execute(
                """INSERT INTO mistakes
                (id, student_id, exam_id, subject, qno, kp, stem_txt, has_figure,
                 kaofa, kaofa_kw_json, img_url, source_page_path, crop_box_json,
                 same_method_json, student_ans, correct_ans, wrong_txt, why_txt, fix_txt,
                 steps_json, teach, guard_passed, guard_hits_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    mid, up["student_id"], exam_id, sub, it.qno, it.kp,
                    it.stem_txt.strip(), 1 if it.has_figure else 0,
                    it.kaofa, json.dumps(it.kaofa_kw, ensure_ascii=False),
                    img_url, it.page_path, json.dumps(final_box, ensure_ascii=False),
                    json.dumps(sm_ids, ensure_ascii=False),
                    it.student_ans, it.correct_ans, it.wrong_txt, it.why_txt, it.fix_txt,
                    json.dumps(it.steps, ensure_ascii=False),
                    1 if it.teach else 0, 1 if ok_guard else 0,
                    json.dumps(hits, ensure_ascii=False), dt,
                ),
            )
            created_ids.append(mid)
        conn.execute("UPDATE uploads SET status='confirmed' WHERE id=?", (upload_id,))
    return {"ok": True, "exam_id": exam_id, "created_ids": created_ids, "skipped_duplicates": skipped_duplicates}


# ---------------- 4.5 本地代数参数化无限加练出题引擎 ----------------
@app.get("/api/practice/generate")
def api_generate_practice(kp: str = Query(..., description="如 20.7 / 21.2 / 21.5 / 21.6"), seed: Optional[int] = None):
    lic = get_license_status()
    if not is_kp_unlocked(kp, lic):
        raise HTTPException(403, f"考点 {kp} 需激活完整版后解锁参数化无限加练")
    if kp not in SUPPORTED_ALGEBRA_KPS:
        raise HTTPException(400, f"考点 {kp} 暂不支持参数化生成，支持：{list(SUPPORTED_ALGEBRA_KPS.keys())}")
    item = generate_practice_question(kp, seed=seed)
    return {"ok": True, "item": item}


# ---------------- 8.5 30 天离线授权 & 资料包热更新 API ----------------
@app.get("/api/license/status")
def api_license_status():
    return get_license_status()


class LicenseActivateIn(BaseModel):
    code_or_token: str
    server_url: Optional[str] = None


@app.post("/api/license/activate")
async def api_license_activate(body: LicenseActivateIn):
    return await activate_license(body.code_or_token, body.server_url)


@app.post("/api/license/renew")
async def api_license_renew():
    return await try_silent_renew()


@app.post("/api/license/deactivate")
def api_license_deactivate():
    return deactivate_license()


@app.get("/api/update/check")
async def api_check_update():
    if is_cloud_mode():
        return {
            "online": True,
            "is_desktop": False,
            "app_version": APP_VERSION,
            "app_update_available": False,
            "latest_app_version": APP_VERSION,
            "installed_packs": get_installed_packs(),
            "pack_updates": [],
            "message": "云端 Web 版由服务端统一维护更新，当前已是最新版本。",
        }
    return await check_remote_updates()


@app.get("/api/update/status")
def api_update_status():
    return get_update_status()


class UpdateDownloadIn(BaseModel):
    mode: str = "app"  # 'app' | 'pack'
    download_url: str
    target_version: str = ""
    expected_sha256: str = ""
    pack_id: str = ""


@app.post("/api/update/download")
def api_update_download(body: UpdateDownloadIn):
    if is_cloud_mode():
        raise HTTPException(403, "云端版由服务端统一升级，不支持客户端触发下载")
    try:
        if body.mode == "pack":
            return start_pack_hot_update(body.pack_id, body.download_url, body.target_version, body.expected_sha256)
        return start_app_download(body.download_url, body.target_version, body.expected_sha256)
    except Exception as exc:
        raise HTTPException(400, str(exc))


@app.post("/api/update/apply")
def api_update_apply():
    if is_cloud_mode():
        raise HTTPException(403, "云端版由服务端统一升级")
    try:
        return apply_staged_app_update()
    except Exception as exc:
        raise HTTPException(400, str(exc))


@app.post("/api/packs/import")
async def api_import_pack(file: UploadFile = File(...), expected_sha256: str = Form("")):
    """离线导入 .db 学科资料包（自动先备份 user_data/*.bak，绝不覆盖错题与学习进度）。"""
    if is_cloud_mode():
        raise HTTPException(403, "云端版资料包由管理员统一更新")
    if not file.filename or not file.filename.endswith(".db"):
        raise HTTPException(400, "请选择后缀为 .db 的学径学科资料包文件")
    dst = PACKS_DIR / Path(file.filename).name
    dst.write_bytes(await file.read())
    try:
        return apply_pack_file(dst, expected_sha256.strip())
    except Exception as exc:
        dst.unlink(missing_ok=True)
        raise HTTPException(400, f"资料包校验或导入失败：{exc}")


# ---------------- 8.6 考前 30 天每日 20 分钟复习清单 ----------------
class ExamDateIn(BaseModel):
    exam_date: str = ""


@app.put("/api/students/{student_id}/exam-date")
def update_student_exam_date(student_id: int, body: ExamDateIn):
    val = (body.exam_date or "").strip()
    if val:
        try:
            datetime.strptime(val, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(400, "考试日期格式应为 YYYY-MM-DD")
    with db_session() as conn:
        conn.execute("UPDATE students SET exam_date=? WHERE id=?", (val, student_id))
    return {"ok": True, "exam_date": val}


def _build_daily_items(
    conn,
    student_id: int,
    curriculum_key: str,
    lic: dict,
    exclude_ids: Optional[set] = None,
    shuffle_mode: bool = False,
    subject: str = "数学",
) -> List[Dict[str, Any]]:
    """根据薄弱度（有错题的未学高频考点 > 未学必考考点）与未通关错题，智能生成当前学科今日 3 项（约 20 分钟）任务。"""
    sub = _norm_subject(subject)
    items: List[Dict[str, Any]] = []
    excl = exclude_ids or set()

    read_kps = {
        r["target_id"]
        for r in conn.execute(
            "SELECT target_id FROM attempts WHERE student_id=? AND target_type='kp_read' AND result='read'",
            (student_id,),
        ).fetchall()
    }
    mc_rows = conn.execute(
        "SELECT kp, COUNT(*) AS cnt FROM mistakes WHERE student_id=? AND subject=? GROUP BY kp",
        (student_id, sub),
    ).fetchall()
    mistake_cnt_by_kp = {r["kp"]: r["cnt"] for r in mc_rows}

    # 1) 挑选 1 个今日最值得补的薄弱高频考点（约 8 分钟）
    kp_rows = conn.execute(
        "SELECT kp, name, chapter, level, covers FROM knowledge_points WHERE curriculum_key=? AND subject=? ORDER BY sort_order, kp",
        (curriculum_key, sub),
    ).fetchall()
    unlocked_kps = [dict(r) for r in kp_rows if is_kp_unlocked(r["kp"], lic, sub)]
    picked_kp_code = ""
    if unlocked_kps:
        def _kp_score(k: dict):
            m_cnt = mistake_cnt_by_kp.get(k["kp"], 0)
            unread = 0 if k["kp"] in read_kps else 1
            lvl = 2 if "必考" in (k["level"] or "") else (1 if "高频" in (k["level"] or "") else 0)
            return (-m_cnt, -unread, -lvl, -(k["covers"] or 0))

        unlocked_kps.sort(key=_kp_score)
        fresh_kps = [k for k in unlocked_kps if f"kp:{k['kp']}" not in excl]
        if shuffle_mode and fresh_kps:
            # 优先从有错题的薄弱考点或前 6 个高优未学考点里随机换一个，避免来回只切两道
            weak_fresh = [k for k in fresh_kps if mistake_cnt_by_kp.get(k["kp"], 0) > 0]
            pool_kps = weak_fresh[:8] if weak_fresh else fresh_kps[:8]
            best_kp = random.choice(pool_kps)
        else:
            best_kp = (fresh_kps or unlocked_kps)[0]
        picked_kp_code = best_kp["kp"]
        m_cnt = mistake_cnt_by_kp.get(best_kp["kp"], 0)
        reason = (
            f"已有 {m_cnt} 道错题落在这一考点，优先补透"
            if m_cnt > 0
            else ("本学期必考高频考点，建议先通读 8 块精讲" if best_kp["kp"] not in read_kps else "考前巩固复盘 1 遍核心易错坑")
        )
        items.append(
            {
                "id": f"kp:{best_kp['kp']}",
                "kind": "kp",
                "minutes": 8,
                "title": f"精讲补漏：{best_kp['kp']} {best_kp['name']}",
                "subtitle": reason,
                "target": best_kp["kp"],
                "auto_done": best_kp["kp"] in read_kps and m_cnt == 0,
            }
        )

    # 2) 挑选最多 2 道「未通关错题」重做检验（每道约 6 分钟）
    m_rows = conn.execute(
        "SELECT id, qno, kp, kaofa, same_method_json, created_at FROM mistakes WHERE student_id=? AND subject=? ORDER BY created_at DESC, id ASC",
        (student_id, sub),
    ).fetchall()
    att_rows = conn.execute(
        "SELECT target_type, mistake_id, target_id, result FROM attempts WHERE student_id=? AND target_type IN ('mistake_check', 'mistake_manual_pass')",
        (student_id,),
    ).fetchall()
    att_map: Dict[str, Dict[str, str]] = {}
    manual_pass_set = set()
    for r in att_rows:
        if r["target_type"] == "mistake_manual_pass" and r["result"] == "ok":
            manual_pass_set.add(r["mistake_id"] or r["target_id"])
        elif r["target_type"] == "mistake_check":
            att_map.setdefault(r["mistake_id"], {})[r["target_id"]] = r["result"]

    pending_mistakes = []
    for m in m_rows:
        sm = json.loads(m["same_method_json"] or "[]")
        done_ok = sum(1 for qid in sm if att_map.get(m["id"], {}).get(qid) == "ok")
        passed = (m["id"] in manual_pass_set) or (bool(sm) and done_ok >= len(sm))
        if not passed:
            pending_mistakes.append((m, done_ok, len(sm)))

    fresh_mistakes = [x for x in pending_mistakes if f"mistake:{x[0]['id']}" not in excl]
    if shuffle_mode and len(fresh_mistakes) >= 2:
        chosen_mistakes = random.sample(fresh_mistakes, 2)
    elif shuffle_mode and fresh_mistakes:
        rest = [x for x in pending_mistakes if x not in fresh_mistakes]
        chosen_mistakes = fresh_mistakes + (random.sample(rest, min(1, len(rest))) if rest else [])
    else:
        chosen_mistakes = (fresh_mistakes + [x for x in pending_mistakes if x not in fresh_mistakes])[:2]

    for m, done_ok, total_sm in chosen_mistakes:
        items.append(
            {
                "id": f"mistake:{m['id']}",
                "kind": "mistake",
                "minutes": 6,
                "title": f"错题攻克：{m['qno']}（{m['kp']}）",
                "subtitle": f"{m['kaofa'] or '同考法检验'} · 当前通关进度 {done_ok}/{total_sm or 3}",
                "target": m["id"],
                "auto_done": False,
            }
        )

    # 3) 若未通关错题不足 2 道，用压轴/实验互动模型与真题检验补足今日 20 分钟闭环
    need = 3 - len(items)
    if need > 0:
        mod_rows = conn.execute(
            "SELECT code, name, grp, sort_order FROM yazhou_models WHERE curriculum_key=? AND subject=? ORDER BY sort_order, code",
            (curriculum_key, sub),
        ).fetchall()
        unlocked_mods = [dict(r) for idx, r in enumerate(mod_rows) if is_model_unlocked(idx, lic)]
        if unlocked_mods:
            fresh_mods = [m for m in unlocked_mods if f"model:{m['code']}" not in excl]
            if shuffle_mode and fresh_mods:
                mod = random.choice(fresh_mods)
            else:
                day_idx = datetime.now().timetuple().tm_yday % len(unlocked_mods)
                mod = (fresh_mods or unlocked_mods)[day_idx % len(fresh_mods or unlocked_mods)]
            items.append(
                {
                    "id": f"model:{mod['code']}",
                    "kind": "model",
                    "minutes": 6,
                    "title": f"{'语文专题与写作突破' if sub == '语文' else ('英语专项与作文突破' if sub == '英语' else ('实验与装置突破' if sub == '化学' else ('实验与作图突破' if sub == '物理' else '压轴剥洋葱')))}：{mod['code']} {mod['name']}",
                    "subtitle": "在互动工坊吃透 1 个古诗文/阅读/写作高分专题" if sub == "语文" else ("在互动工坊吃透 1 个英语高分专项与作文模板" if sub == "英语" else ("动手操控化学实验装置与曲线，吃透 1 个必考专项" if sub == "化学" else ("动手拖动物理实验图解，吃透 1 个必考专项" if sub == "物理" else "动手看懂 1 个压轴辅助线模型，胜过盲刷 20 道套路题"))),
                    "target": mod["code"],
                    "auto_done": False,
                }
            )
            need -= 1
    if need > 0 and unlocked_kps:
        prac_cands = [k for k in unlocked_kps if k["kp"] != picked_kp_code and f"practice:{k['kp']}" not in excl]
        if not prac_cands:
            prac_cands = [k for k in unlocked_kps if k["kp"] != picked_kp_code] or unlocked_kps
        second_kp = random.choice(prac_cands[:8]) if shuffle_mode else prac_cands[0]
        items.append(
            {
                "id": f"practice:{second_kp['kp']}",
                "kind": "practice",
                "minutes": 6,
                "title": f"真题验真懂：{second_kp['kp']} {second_kp['name']}",
                "subtitle": f"限时完成 2 道本考点上海{sub}期末真题模拟，核对解析",
                "target": second_kp["kp"],
                "auto_done": False,
            }
        )

    return items


@app.get("/api/daily-plan")
def get_daily_plan(student_id: int = 1, refresh: int = 0, subject: str = "数学"):
    sub = _norm_subject(subject)
    today = datetime.now().strftime("%Y-%m-%d")
    plan_key = _daily_plan_key(today, sub)
    lic = get_license_status()
    with db_session() as conn:
        stu = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        if not stu:
            raise HTTPException(404, "学生档案不存在")
        ck = stu["curriculum_key"]
        exam_date_str = (stu["exam_date"] or "").strip()

        row = conn.execute(
            "SELECT * FROM daily_plans WHERE student_id=? AND plan_date=?",
            (student_id, plan_key),
        ).fetchone()
        if not row or refresh:
            prev_items = json.loads(row["items_json"] or "[]") if row else []
            exclude_ids = {it.get("id") for it in prev_items if isinstance(it, dict)} if refresh else set()
            items = _build_daily_items(
                conn,
                student_id,
                ck,
                lic,
                exclude_ids=exclude_ids,
                shuffle_mode=bool(refresh),
                subject=sub,
            )
            completed = [] if refresh else (json.loads(row["completed_json"] or "[]") if row else [])
            # 清理掉不在新清单里的 completed id
            valid_ids = {it["id"] for it in items}
            completed = [cid for cid in completed if cid in valid_ids]
            conn.execute(
                """INSERT INTO daily_plans (student_id, plan_date, items_json, completed_json, updated_at)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(student_id, plan_date)
                   DO UPDATE SET items_json=excluded.items_json, completed_json=excluded.completed_json, updated_at=excluded.updated_at""",
                (student_id, plan_key, json.dumps(items, ensure_ascii=False), json.dumps(completed, ensure_ascii=False), now_iso()),
            )
        else:
            items = json.loads(row["items_json"] or "[]")
            completed = json.loads(row["completed_json"] or "[]")

        # 统计本学科累计打卡天数
        if sub == "数学":
            plan_rows = conn.execute(
                "SELECT plan_date, completed_json FROM daily_plans WHERE student_id=? AND plan_date NOT LIKE '%::%' ORDER BY plan_date DESC LIMIT 60",
                (student_id,),
            ).fetchall()
        else:
            plan_rows = conn.execute(
                "SELECT plan_date, completed_json FROM daily_plans WHERE student_id=? AND plan_date LIKE ? ORDER BY plan_date DESC LIMIT 60",
                (student_id, f"%::{sub}"),
            ).fetchall()
        checkin_days = sum(1 for r in plan_rows if len(json.loads(r["completed_json"] or "[]")) > 0)

    # 计算距期末天数（若未设置，给出 30 天冲刺默认参考值）
    days_left = 30
    exam_date_configured = False
    if exam_date_str:
        try:
            d_exam = datetime.strptime(exam_date_str, "%Y-%m-%d").date()
            days_left = max(0, (d_exam - datetime.now().date()).days)
            exam_date_configured = True
        except ValueError:
            pass

    completed_set = set(completed)
    for it in items:
        it["done"] = it["id"] in completed_set

    total_minutes = sum(int(it.get("minutes") or 6) for it in items)
    return {
        "ok": True,
        "plan_date": today,
        "exam_date": exam_date_str,
        "exam_date_configured": exam_date_configured,
        "days_left": days_left,
        "checkin_days": checkin_days,
        "total_minutes": total_minutes,
        "done_count": sum(1 for it in items if it["done"]),
        "total_count": len(items),
        "items": items,
    }


class DailyToggleIn(BaseModel):
    student_id: int = 1
    item_id: str
    done: Optional[bool] = None
    subject: str = "数学"


@app.post("/api/daily-plan/toggle")
def toggle_daily_plan_item(body: DailyToggleIn):
    sub = _norm_subject(body.subject)
    today = datetime.now().strftime("%Y-%m-%d")
    plan_key = _daily_plan_key(today, sub)
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM daily_plans WHERE student_id=? AND plan_date=?",
            (body.student_id, plan_key),
        ).fetchone()
        if not row:
            raise HTTPException(404, "今日任务清单尚未初始化，请刷新后重试")
        completed = json.loads(row["completed_json"] or "[]")
        exists = body.item_id in completed
        want_done = (not exists) if body.done is None else bool(body.done)
        if want_done and not exists:
            completed.append(body.item_id)
        elif not want_done and exists:
            completed = [x for x in completed if x != body.item_id]
        conn.execute(
            "UPDATE daily_plans SET completed_json=?, updated_at=? WHERE id=?",
            (json.dumps(completed, ensure_ascii=False), now_iso(), row["id"]),
        )
    return get_daily_plan(student_id=body.student_id, subject=sub)


# ---------------- 8.7 家长周报复盘数据（供前端一键生成高清 PNG 长图） ----------------
@app.get("/api/weekly-report")
def get_weekly_report(student_id: int = 1, subject: str = "数学"):
    sub = _norm_subject(subject)
    now = datetime.now()
    since_dt = (now - timedelta(days=7)).strftime("%Y-%m-%d 00:00:00")
    since_date = (now - timedelta(days=6)).strftime("%Y-%m-%d")
    today_date = now.strftime("%Y-%m-%d")

    with db_session() as conn:
        stu = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        if not stu:
            raise HTTPException(404, "学生档案不存在")
        ck = stu["curriculum_key"]

        kp_rows = conn.execute(
            "SELECT kp, name FROM knowledge_points WHERE curriculum_key=? AND subject=?", (ck, sub)
        ).fetchall()
        kp_total = len(kp_rows)
        kp_name_map = {r["kp"]: r["name"] for r in kp_rows}
        sub_qids = {
            r[0]
            for r in conn.execute(
                "SELECT qid FROM questions WHERE curriculum_key=? AND subject=?", (ck, sub)
            ).fetchall()
        }

        kp_read_rows = [
            r
            for r in conn.execute(
                "SELECT target_id, updated_at FROM attempts WHERE student_id=? AND target_type='kp_read' AND result='read' ORDER BY updated_at DESC",
                (student_id,),
            ).fetchall()
            if r["target_id"] in kp_name_map
        ]
        kp_read_total = len(kp_read_rows)
        kp_read_week_ids = [r["target_id"] for r in kp_read_rows if (r["updated_at"] or "") >= since_dt]

        q_done_rows = [
            r
            for r in conn.execute(
                "SELECT target_id, result, updated_at FROM attempts WHERE student_id=? AND target_type='question'",
                (student_id,),
            ).fetchall()
            if r["target_id"] in sub_qids
        ]
        q_done_total = len(q_done_rows)
        q_done_week = sum(1 for r in q_done_rows if (r["updated_at"] or "") >= since_dt)

        m_rows = conn.execute(
            "SELECT id, kp, same_method_json, created_at FROM mistakes WHERE student_id=? AND subject=?",
            (student_id, sub),
        ).fetchall()
        mc_rows = conn.execute(
            "SELECT target_type, mistake_id, target_id, result, updated_at FROM attempts WHERE student_id=? AND target_type IN ('mistake_check', 'mistake_manual_pass')",
            (student_id,),
        ).fetchall()
        mc_map: Dict[str, Dict[str, Tuple[str, str]]] = {}
        manual_pass_ts: Dict[str, str] = {}
        for r in mc_rows:
            if r["target_type"] == "mistake_manual_pass" and r["result"] == "ok":
                manual_pass_ts[r["mistake_id"] or r["target_id"]] = r["updated_at"] or ""
            elif r["target_type"] == "mistake_check":
                mc_map.setdefault(r["mistake_id"], {})[r["target_id"]] = (r["result"], r["updated_at"] or "")

        mistakes_total = len(m_rows)
        mistakes_passed_total = 0
        mistakes_passed_week = 0
        conquered_kps: List[str] = []
        for m in m_rows:
            sm = json.loads(m["same_method_json"] or "[]")
            done_info = [mc_map.get(m["id"], {}).get(qid) for qid in sm]
            if m["id"] in manual_pass_ts:
                mistakes_passed_total += 1
                if manual_pass_ts[m["id"]] >= since_dt:
                    mistakes_passed_week += 1
                if m["kp"] and m["kp"] not in conquered_kps:
                    conquered_kps.append(m["kp"])
            elif sm and all(x and x[0] == "ok" for x in done_info):
                mistakes_passed_total += 1
                latest_ts = max(x[1] for x in done_info if x)
                if latest_ts >= since_dt:
                    mistakes_passed_week += 1
                if m["kp"] and m["kp"] not in conquered_kps:
                    conquered_kps.append(m["kp"])

        # 本周每日清单打卡天数
        if sub == "数学":
            dp_rows = conn.execute(
                "SELECT plan_date, completed_json FROM daily_plans WHERE student_id=? AND plan_date NOT LIKE '%::%' AND plan_date >= ?",
                (student_id, since_date),
            ).fetchall()
        else:
            dp_rows = conn.execute(
                "SELECT plan_date, completed_json FROM daily_plans WHERE student_id=? AND plan_date LIKE ? AND substr(plan_date,1,10) >= ?",
                (student_id, f"%::{sub}", since_date),
            ).fetchall()
        week_checkin_days = sum(1 for r in dp_rows if len(json.loads(r["completed_json"] or "[]")) > 0)
        week_tasks_done = sum(len(json.loads(r["completed_json"] or "[]")) for r in dp_rows)

    for k in kp_read_week_ids:
        if k not in conquered_kps:
            conquered_kps.append(k)
    if not conquered_kps:
        for r in kp_read_rows[:4]:
            if r["target_id"] not in conquered_kps:
                conquered_kps.append(r["target_id"])

    highlight_tags = [
        f"{k} {kp_name_map.get(k, '')}".strip()
        for k in conquered_kps[:5]
    ]

    # 精准复习省时估算（相比盲刷题海，每补透 1 个考点或攻克 1 道错题约省 25 分钟无效刷题）
    effective_actions = max(
        1,
        len(kp_read_week_ids) + mistakes_passed_week * 2 + week_tasks_done + q_done_week,
    )
    saved_minutes_week = min(480, effective_actions * 20)
    saved_minutes_total = max(saved_minutes_week, (kp_read_total + mistakes_passed_total * 2 + q_done_total) * 18)

    tb_label = "统编五四新教材" if sub == "语文" else ("沪教新教材" if sub in ("化学", "英语") else ("沪科版新教材" if sub == "物理" else stu["textbook"]))
    return {
        "ok": True,
        "subject": sub,
        "student_name": stu["name"],
        "region_grade": f"{stu['region']}{tb_label} · {stu['grade_term']}{sub}",
        "period_label": f"{since_date} 至 {today_date}",
        "generated_at": today_date,
        "kp_total": kp_total,
        "kp_read_total": kp_read_total,
        "kp_read_week": len(kp_read_week_ids),
        "mistakes_total": mistakes_total,
        "mistakes_passed_total": mistakes_passed_total,
        "mistakes_passed_week": mistakes_passed_week,
        "mistakes_pending": max(0, mistakes_total - mistakes_passed_total),
        "questions_done_total": q_done_total,
        "questions_done_week": q_done_week,
        "week_checkin_days": week_checkin_days,
        "week_tasks_done": week_tasks_done,
        "saved_minutes_week": saved_minutes_week,
        "saved_minutes_total": saved_minutes_total,
        "highlight_tags": highlight_tags,
    }


# ---------------- 8.8 本地数据一键备份 / 换机无损恢复 ----------------
@app.get("/api/backup/export")
def export_local_backup(include_key: int = 1):
    """将 user_data 中的核心学习数据打包为 .zip 备份（自动排除 license.json / .device_id 以保障换机授权边界）。"""
    # 1. 先执行 SQLite WAL checkpoint，保证最新事务完整写入主 .db 文件
    try:
        with db_session() as conn:
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
            stu_cnt = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
            mistake_cnt = conn.execute("SELECT COUNT(*) FROM mistakes").fetchone()[0]
            att_cnt = conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
    except Exception as exc:
        raise HTTPException(500, f"数据库整理失败：{exc}")

    buf = io.BytesIO()
    ts = datetime.now().strftime("%Y%m%d-%H%M")
    mkf = get_master_key_file()
    dbp = get_db_path()
    psf = get_pack_state_file()
    udir = get_upload_dir()
    cdir = get_cropped_dir()
    meta = {
        "format": "learnbox-backup-v1",
        "app_version": APP_VERSION,
        "exported_at": now_iso(),
        "students_count": stu_cnt,
        "mistakes_count": mistake_cnt,
        "attempts_count": att_cnt,
        "includes_master_key": bool(include_key and mkf.exists()),
    }

    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("backup_meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
        if dbp.exists():
            zf.write(dbp, arcname="learnbox.db")
        if psf.exists():
            zf.write(psf, arcname="pack_state.json")
        if include_key and mkf.exists():
            zf.write(mkf, arcname=".master.key")
        for sub_name, sub_dir in (("uploads", udir), ("cropped", cdir)):
            if sub_dir.exists():
                for fp in sub_dir.rglob("*"):
                    if fp.is_file():
                        rel = fp.relative_to(sub_dir).as_posix()
                        zf.write(fp, arcname=f"{sub_name}/{rel}")

    payload = buf.getvalue()
    fname = f"LearnBox-Backup-{ts}.zip"
    return Response(
        content=payload,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{fname}"',
            "X-LearnBox-Backup-Mistakes": str(mistake_cnt),
        },
    )


@app.post("/api/backup/import")
async def import_local_backup(file: UploadFile = File(...)):
    """从 .zip 备份包一键无损恢复错题、试卷原图与学习进度（恢复前自动先留一份安全快照，绝不覆盖激活凭证）。"""
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(400, "请选择后缀为 .zip 的 LearnBox 学习备份包")
    raw = await file.read()
    if len(raw) > 200 * 1024 * 1024:
        raise HTTPException(400, "备份包体积超过 200 MB 上限，请检查是否选错文件")

    try:
        zf = zipfile.ZipFile(io.BytesIO(raw), "r")
    except zipfile.BadZipFile:
        raise HTTPException(400, "该文件不是有效的 ZIP 压缩包，已取消恢复")

    with zf:
        bad = zf.testzip()
        if bad is not None:
            raise HTTPException(400, f"备份压缩包损坏（条目 {bad} 校验失败），已取消恢复")
        names = zf.namelist()
        # 严格校验防路径穿越与结构合法性
        for nm in names:
            norm = nm.replace("\\", "/")
            if norm.startswith("/") or ".." in Path(norm).parts:
                raise HTTPException(400, f"检测到不安全压缩包路径（{nm}），已拦截")
        if "learnbox.db" not in names:
            raise HTTPException(400, "备份包中缺少核心数据库 learnbox.db，请确认是否选对了 LearnBox 备份包")

        db_bytes = zf.read("learnbox.db")
        if not db_bytes.startswith(b"SQLite format 3\x00"):
            raise HTTPException(400, "备份包中的 learnbox.db 不是有效的 SQLite 数据库文件")

        # 先在临时文件验证关键表结构完整，确认无损坏后再替换正式库
        dbp = get_db_path()
        psf = get_pack_state_file()
        mkf = get_master_key_file()
        udir = get_upload_dir()
        cdir = get_cropped_dir()
        tmp_db = get_data_dir() / f".restore_verify_{uuid.uuid4().hex[:8]}.db"
        try:
            tmp_db.write_bytes(db_bytes)
            vconn = sqlite3.connect(str(tmp_db))
            try:
                tables = {r[0] for r in vconn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                if not {"students", "mistakes", "attempts"}.issubset(tables):
                    raise HTTPException(400, "备份数据库缺少必要学习数据表，已取消恢复")
            finally:
                vconn.close()

            # 1. 恢复前先对当前数据库留安全快照
            bak_path = backup_user_db(reason="before_restore")

            # 2. 清理当前 WAL/SHM 并原子写入恢复后的数据库
            for suffix in ("-wal", "-shm"):
                p = Path(str(dbp) + suffix)
                if p.exists():
                    p.unlink(missing_ok=True)
            shutil.move(str(tmp_db), str(dbp))
        finally:
            if tmp_db.exists():
                tmp_db.unlink(missing_ok=True)

        # 3. 恢复 uploads/、cropped/、pack_state.json 与可选 .master.key（严禁覆盖 license.json 与 .device_id）
        restored_files = 0
        for nm in names:
            norm = nm.replace("\\", "/")
            if norm.endswith("/"):
                continue
            if norm == "pack_state.json":
                psf.write_bytes(zf.read(nm))
            elif norm == ".master.key":
                mkf.write_bytes(zf.read(nm))
            elif norm.startswith("uploads/"):
                rel = norm[len("uploads/"):]
                dst = (udir / rel).resolve()
                if str(dst).startswith(str(udir.resolve())):
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(zf.read(nm))
                    restored_files += 1
            elif norm.startswith("cropped/"):
                rel = norm[len("cropped/"):]
                dst = (cdir / rel).resolve()
                if str(dst).startswith(str(cdir.resolve())):
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(zf.read(nm))
                    restored_files += 1

    # 4. 补齐新版本字段并同步当前学科资料包，确保旧版备份恢复到新版程序后 100% 兼容
    init_db()
    try:
        sync_local_packs_on_startup()
    except Exception:
        pass

    with db_session() as conn:
        m_cnt = conn.execute("SELECT COUNT(*) FROM mistakes").fetchone()[0]
        a_cnt = conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]

    return {
        "ok": True,
        "message": f"数据已无损恢复！共恢复 {m_cnt} 张错题卡、{a_cnt} 条学习打卡记录与 {restored_files} 张原卷图片。",
        "mistakes_count": m_cnt,
        "attempts_count": a_cnt,
        "restored_files": restored_files,
        "safety_backup": str(bak_path.name) if bak_path else "",
    }


# ---------------- 9. 安全静态图片代理（只读原目录 + 新工程数据目录） ----------------
def _safe_file(base: Path, rel: str) -> FileResponse:
    target = (base / rel).resolve()
    base_res = base.resolve()
    if not str(target).startswith(str(base_res)) or not target.is_file():
        raise HTTPException(404, "资源不存在")
    return FileResponse(str(target), headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/media/source/{rel_path:path}")
def serve_source_media(rel_path: str):
    if is_cloud_mode():
        raise HTTPException(404, "资源不存在")
    return _safe_file(SOURCE_WORKBUDDY_DIR, rel_path)


@app.get("/api/media/data/{rel_path:path}")
def serve_data_media(rel_path: str):
    return _safe_file(get_data_dir(), rel_path)


# ---------------- 10. 托管前端构建产物（单端口部署） ----------------
if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(404, "API 未找到")
        cand = FRONTEND_DIST_DIR / full_path
        if full_path and cand.is_file():
            if cand.suffix == ".webmanifest":
                return FileResponse(str(cand), media_type="application/manifest+json")
            return FileResponse(str(cand))
        return FileResponse(
            str(FRONTEND_DIST_DIR / "index.html"),
            headers={"Cache-Control": "no-cache, no-store, must-revalidate", "Pragma": "no-cache"},
        )
