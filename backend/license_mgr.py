# -*- coding: utf-8 -*-
"""学径 LearnBox · Ed25519 30 天离线授权与反向试用门控引擎。

安全与商业原则：
1. 零账号、零硬件指纹：随机生成匿名设备 ID 存于 user_data/.device_id。
2. 非对称离线验签：客户端仅内置 Ed25519 公钥，无法逆向伪造签名凭证。
3. 30 天纯离线可用：每次联机激活/静默续期下发 30 天离线窗口，防时钟大幅回拨。
4. 双激活通道：既支持联网输入激活码（LBX8A-XXXX-XXXX-XXXX），也支持直接导入离线签名凭证（LBX1.<payload>.<sig>）。
5. 反向免费体验：未激活仍可体验 4 个核心必考考点 + 2 个压轴动图 + 3 次拍照录错题 + A4 打印。
"""
from __future__ import annotations

import base64
import json
import os
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from config import (
    APP_DIR,
    APP_VERSION,
    IS_FROZEN,
    LICENSE_SERVER_URL,
)
from tenant_ctx import (
    current_space,
    get_clock_state_file,
    get_device_id_file,
    get_license_file,
    is_cloud_mode,
    normalize_code,
)

# Ed25519 公钥（Base64 Raw 32 bytes；安全公开，仅用于离线验签，私钥严格留在 secrets/ 与 Worker Secret）
DEFAULT_PUBLIC_KEY_B64 = "qTb8o6wIzzAowV51U+XkJO0WNFifXT5oXU/yxSl03GU="

# 免费体验版开放额度（按学科隔离；配合官方推广 10 页免配置体验）
FREE_KPS_BY_SUBJECT = {
    "数学": {"21.5", "22.1", "20.7", "22.8"},
    "物理": {"4.5", "4.3", "5.3", "5.6"},
    "化学": {"1.3", "2.3", "3.4", "3.5"},
    "英语": {"0.1", "6.1", "7.1", "9.1"},
    "语文": {"1.1", "1.6", "2.5", "3.1"},
}
FREE_KPS = FREE_KPS_BY_SUBJECT["数学"]
FREE_MODEL_LIMIT = 2
FREE_MISTAKE_LIMIT = 10


def get_free_kps(subject: str = "数学") -> set:
    return FREE_KPS_BY_SUBJECT.get(subject, FREE_KPS)


def _b64u_decode(s: str) -> bytes:
    pad = "=" * ((4 - len(s) % 4) % 4)
    return base64.urlsafe_b64decode(s + pad)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_iso(ts: str) -> datetime:
    s = (ts or "").strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _get_public_key() -> Ed25519PublicKey:
    b64 = os.environ.get("LEARNBOX_PUBKEY_B64", DEFAULT_PUBLIC_KEY_B64).strip()
    return Ed25519PublicKey.from_public_bytes(base64.b64decode(b64))


def get_saved_license_token() -> str:
    """读取本机已保存的 Ed25519 签名凭证原文（用于向官方体验网关证明已激活身份以解锁 50 页额度）。"""
    lf = get_license_file()
    if not lf.exists():
        return ""
    try:
        saved = json.loads(lf.read_text(encoding="utf-8"))
        return str(saved.get("token") or "").strip()
    except Exception:
        return ""


def get_device_id() -> str:
    """获取或生成本机匿名随机设备 ID（不读取主板/硬盘序列号）。"""
    df = get_device_id_file()
    if df.exists():
        val = df.read_text(encoding="utf-8").strip()
        if val:
            return val
    did = "LBXD-" + secrets.token_hex(8).upper()
    df.parent.mkdir(parents=True, exist_ok=True)
    df.write_text(did + "\n", encoding="utf-8")
    return did


def _check_clock_guard(now: datetime) -> Tuple[bool, str]:
    """防时钟大幅回拨检查（允许 24 小时正常时区/校时误差）。"""
    try:
        cf = get_clock_state_file()
        if cf.exists():
            raw = cf.read_text(encoding="utf-8").strip()
            if raw:
                last_dt = _parse_iso(raw)
                delta = (last_dt - now).total_seconds()
                if delta > 86400:
                    return False, "检测到本机系统时间异常回拨，请校准系统时间或联网刷新授权。"
        cf.parent.mkdir(parents=True, exist_ok=True)
        cf.write_text(now.strftime("%Y-%m-%dT%H:%M:%SZ"), encoding="utf-8")
    except Exception:
        pass
    return True, ""


def verify_signed_token(token: str, expected_device_id: Optional[str] = None) -> Tuple[bool, Dict[str, Any], str]:
    """纯离线校验 LBX1.<payload_b64u>.<sig_b64u> 签名凭证。"""
    tok = (token or "").strip()
    parts = tok.split(".")
    if len(parts) != 3 or parts[0] != "LBX1":
        return False, {}, "凭证格式无效（应为 LBX1.<载荷>.<签名>）"
    try:
        raw_payload = _b64u_decode(parts[1])
        sig = _b64u_decode(parts[2])
        pub = _get_public_key()
        pub.verify(sig, raw_payload)
        payload = json.loads(raw_payload.decode("utf-8"))
    except InvalidSignature:
        return False, {}, "签名校验未通过（凭证可能被篡改或密钥不匹配）"
    except Exception as exc:
        return False, {}, f"凭证解析失败：{exc}"

    if not isinstance(payload, dict):
        return False, {}, "凭证载荷结构损坏"

    did = expected_device_id or get_device_id()
    tok_did = str(payload.get("device_id") or "").strip()
    if tok_did != did:
        return False, payload, f"该凭证绑定于其他设备（目标设备 {tok_did[:10]}…），请用激活码在本机重新激活。"

    now = _utc_now()
    ok_clock, clock_msg = _check_clock_guard(now)
    if not ok_clock:
        return False, payload, clock_msg

    try:
        offline_until = _parse_iso(payload.get("offline_until", ""))
    except Exception:
        return False, payload, "凭证缺少有效的离线到期时间"

    if now > offline_until:
        return False, payload, "连续 30 天未联网的离线缓冲期已到，请联网一键免感续签（永久买断，无需重新付费）。"

    return True, payload, "ok"


def _mask_code(code: str) -> str:
    c = (code or "").strip()
    if len(c) <= 9:
        return c
    return c[:6] + "****" + c[-4:]


def get_license_status() -> Dict[str, Any]:
    """返回前端展示与后端门控所需的完整授权状态。"""
    did = get_device_id()
    dev_unlock = (not IS_FROZEN) and os.environ.get("LEARNBOX_DEV_UNLOCK", "") == "1"

    base_info: Dict[str, Any] = {
        "activated": False,
        "mode": "free",  # 'free' | 'licensed' | 'dev_unlock' | 'expired'
        "device_id": did,
        "code_masked": "",
        "tier": "free_trial",
        "scopes": [],
        "has_pack_key": False,
        "max_devices": 2,
        "offline_until": "",
        "offline_days_left": 0,
        "message": "当前为免费体验版（开放 4 大核心必考考点 + 2 个压轴动图 + 3 次拍照体验）。",
        "free_kps": sorted(FREE_KPS),
        "free_kps_by_subject": {k: sorted(v) for k, v in FREE_KPS_BY_SUBJECT.items()},
        "free_model_limit": FREE_MODEL_LIMIT,
        "free_mistake_limit": FREE_MISTAKE_LIMIT,
        "server_url": LICENSE_SERVER_URL,
        "app_version": APP_VERSION,
        "is_desktop": IS_FROZEN,
    }

    if dev_unlock:
        base_info.update(
            {
                "activated": True,
                "mode": "dev_unlock",
                "tier": "dev_full",
                "scopes": ["sh-hujiao-8a", "sh-hujiao-3a"],
                "offline_days_left": 999,
                "message": "本地开发全解锁模式（仅开发环境有效，打包桌面版默认严格验签）。",
            }
        )
        return base_info

    # 云端多家庭口令模式：若管理员为该家庭空间开启了 full_unlock，则直接解锁全部五科完整版
    if is_cloud_mode():
        sp = current_space()
        if sp and sp.get("full_unlock"):
            base_info.update(
                {
                    "activated": True,
                    "mode": "cloud_space",
                    "code_masked": sp.get("code_masked", ""),
                    "tier": "grade_full",
                    "scopes": ["sh-hujiao-8a"],
                    "has_pack_key": bool(_load_server_pack_key("sh-hujiao-8a")),
                    "offline_days_left": 30,
                    "message": f"云端家庭专属空间「{sp.get('label', '试用家庭')}」已开通，八上五科全解锁且数据物理隔离。",
                }
            )
            return base_info

    lf = get_license_file()
    if not lf.exists():
        return base_info

    try:
        saved = json.loads(lf.read_text(encoding="utf-8"))
        token = saved.get("token", "")
    except Exception:
        base_info["message"] = "本地授权文件损坏，请重新激活。"
        return base_info

    ok, payload, msg = verify_signed_token(token, did)
    if not ok:
        base_info["mode"] = "expired" if "到期" in msg else "free"
        base_info["code_masked"] = _mask_code(payload.get("code", ""))
        base_info["offline_until"] = payload.get("offline_until", "")
        base_info["message"] = msg
        return base_info

    offline_until = _parse_iso(payload["offline_until"])
    days_left = max(0, int((offline_until - _utc_now()).total_seconds() // 86400) + 1)
    base_info.update(
        {
            "activated": True,
            "mode": "licensed",
            "code_masked": _mask_code(payload.get("code", "")),
            "tier": payload.get("tier", "grade_full"),
            "scopes": payload.get("scopes") or ["sh-hujiao-8a"],
            "has_pack_key": bool(payload.get("pack_keys")),
            "max_devices": int(payload.get("max_devices") or 2),
            "offline_until": payload["offline_until"],
            "offline_days_left": days_left,
            "message": f"永久买断版已激活（支持连续 30 天纯离线，当前离线缓冲余 {days_left} 天，联网自动免感续签）。",
        }
    )
    return base_info


def _load_server_pack_key(curriculum_key: str = "sh-hujiao-8a") -> Optional[str]:
    """仅限云端多家庭托管模式读取服务端持有的资料包解密密钥（绝不下发给前端）。"""
    env_k = os.environ.get("LEARNBOX_PACK_KEY_SH8A", "").strip()
    if env_k and curriculum_key == "sh-hujiao-8a":
        return env_k
    pfile = APP_DIR / "secrets" / "pack_keys.json"
    if pfile.is_file():
        try:
            data = json.loads(pfile.read_text(encoding="utf-8"))
            val = data.get(curriculum_key)
            if isinstance(val, str) and val.strip():
                return val.strip()
        except Exception:
            pass
    return None


def get_pack_key(curriculum_key: str = "sh-hujiao-8a") -> Optional[str]:
    """仅从通过 Ed25519 验签的本地凭证载荷（或云端完整版服务端密钥）读取 AES-256 资料包解密密钥（严禁下发给前端）。"""
    if is_cloud_mode():
        sp = current_space()
        if sp and sp.get("full_unlock"):
            sk = _load_server_pack_key(curriculum_key)
            if sk:
                return sk
    lf = get_license_file()
    if not lf.exists():
        return None
    try:
        saved = json.loads(lf.read_text(encoding="utf-8"))
        token = saved.get("token", "")
        ok, payload, _ = verify_signed_token(token, get_device_id())
        if not ok:
            return None
        pkeys = payload.get("pack_keys") or {}
        if isinstance(pkeys, dict):
            val = pkeys.get(curriculum_key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    except Exception:
        return None
    return None


async def activate_license(code_or_token: str, server_url: Optional[str] = None) -> Dict[str, Any]:
    """激活入口：自动识别「纯离线签名凭证 LBX1...」或「联机激活码 LBX8A-...」。"""
    raw = (code_or_token or "").strip()
    if not raw:
        return {"ok": False, "message": "请输入激活码或离线签名凭证"}

    did = get_device_id()

    # 通道 A：直接粘贴 Ed25519 离线签名凭证 LBX1.<payload>.<sig>
    if raw.startswith("LBX1."):
        ok, payload, msg = verify_signed_token(raw, did)
        if not ok:
            return {"ok": False, "message": msg}
        lf = get_license_file()
        lf.parent.mkdir(parents=True, exist_ok=True)
        lf.write_text(
            json.dumps(
                {
                    "token": raw,
                    "code": payload.get("code", ""),
                    "activated_at": _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "channel": "offline_token",
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        return {"ok": True, "message": "离线签名凭证校验通过，永久买断版已解锁！", "status": get_license_status()}

    # 通道 B：标准激活码，联网向 Cloudflare Workers 授权服务换取 30 天签名凭证（不区分大小写、容忍空格/缺横杠）
    norm_code = normalize_code(raw)
    url = (server_url or LICENSE_SERVER_URL).rstrip("/") + "/v1/activate"
    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(
                url,
                json={"code": norm_code, "device_id": did, "app_version": APP_VERSION},
            )
        data = resp.json() if resp.content else {}
        if resp.status_code != 200 or not data.get("token"):
            err = data.get("error") or data.get("message") or f"授权服务返回 HTTP {resp.status_code}"
            return {"ok": False, "message": err}
    except Exception as exc:
        return {
            "ok": False,
            "message": f"无法连接授权服务器（{url}）：{exc}。若当前离线或内测中，可直接粘贴 LBX1 开头的离线签名凭证。",
        }

    token = data["token"]
    ok, payload, msg = verify_signed_token(token, did)
    if not ok:
        return {"ok": False, "message": f"服务端下发凭证验签失败：{msg}"}

    lf = get_license_file()
    lf.parent.mkdir(parents=True, exist_ok=True)
    lf.write_text(
        json.dumps(
            {
                "token": token,
                "code": payload.get("code", norm_code),
                "activated_at": _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                "channel": "online_code",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return {"ok": True, "message": "激活成功！永久买断版已解锁（支持连续 30 天纯离线，联网自动免感续签）。", "status": get_license_status()}


async def try_silent_renew() -> Dict[str, Any]:
    """联网静默续签：仅在已激活且剩余离线天数 <= 20 天时向服务端续签新 30 天凭证。"""
    st = get_license_status()
    if st["mode"] != "licensed" or st["offline_days_left"] > 20:
        return {"renewed": False, "reason": "not_needed"}
    try:
        lf = get_license_file()
        saved = json.loads(lf.read_text(encoding="utf-8"))
        code = saved.get("code", "")
        if not code:
            return {"renewed": False, "reason": "no_code"}
        url = LICENSE_SERVER_URL + "/v1/renew"
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.post(url, json={"code": code, "device_id": get_device_id(), "app_version": APP_VERSION})
        if resp.status_code == 200:
            data = resp.json()
            tok = data.get("token", "")
            ok, _, _ = verify_signed_token(tok, get_device_id())
            if ok:
                saved["token"] = tok
                saved["renewed_at"] = _utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")
                lf.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")
                return {"renewed": True}
    except Exception:
        pass
    return {"renewed": False, "reason": "offline_or_skipped"}


def deactivate_license() -> Dict[str, Any]:
    """本机清除授权凭证，退回免费体验版（不删除任何错题与学习进度）。"""
    lf = get_license_file()
    if lf.exists():
        lf.unlink(missing_ok=True)
    return {"ok": True, "status": get_license_status()}


# ---------------- 反向试用门控辅助函数 ----------------
def is_kp_unlocked(kp: str, status: Optional[Dict[str, Any]] = None, subject: str = "数学") -> bool:
    st = status or get_license_status()
    if st["activated"]:
        return True
    return kp in get_free_kps(subject)


def is_model_unlocked(sort_index: int, status: Optional[Dict[str, Any]] = None) -> bool:
    st = status or get_license_status()
    if st["activated"]:
        return True
    return sort_index < FREE_MODEL_LIMIT


def can_upload_mistake(current_upload_count: int, status: Optional[Dict[str, Any]] = None) -> bool:
    st = status or get_license_status()
    if st["activated"]:
        return True
    return current_upload_count < FREE_MISTAKE_LIMIT
