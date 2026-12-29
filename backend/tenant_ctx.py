# -*- coding: utf-8 -*-
"""学径 LearnBox · 云端多家庭口令空间物理隔离引擎（方案 A）。

设计原则：
1. 单机桌面模式（默认 LEARNBOX_CLOUD_MODE != "1"）：
   - 100% 返回 config.py 的原始单机路径，零开销、零行为变更。
2. 云端多家庭模式（LEARNBOX_CLOUD_MODE = "1"，部署于 app.learnbox.cc）：
   - 每个家庭口令拥有完全独立的物理子目录：
       <LEARNBOX_TENANTS_DIR>/spaces/<space_id>/
         ├── learnbox.db        # 独立错题/打卡/孩子档案/加密 API Key
         ├── uploads/           # 独立上传试卷原图
         ├── cropped/           # 独立错题裁剪图
         ├── backups/           # 独立备份
         ├── pack_state.json    # 独立资料包状态
         ├── .master.key        # 独立 AES-256-GCM 密钥
         └── .device_id         # 独立匿名设备码（每家庭独享免费体验额度计数）
   - 基于 contextvars.ContextVar 按请求动态路由，并发多家庭 0 串号、0 隐私交叉。
   - 严禁加载本机私人原卷池（private_raw_*.db），确保云端 100% 合规。
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
from contextvars import ContextVar
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import config as cfg

CLOUD_MODE: bool = os.environ.get("LEARNBOX_CLOUD_MODE", "").strip().lower() in ("1", "true", "yes", "on")
TENANTS_ROOT: Path = Path(
    os.environ.get("LEARNBOX_TENANTS_DIR", str(cfg.APP_DIR / "cloud_tenants"))
)
SPACES_DIR: Path = TENANTS_ROOT / "spaces"
SPACES_REGISTRY_FILE: Path = TENANTS_ROOT / "_spaces.json"
SESSION_KEY_FILE: Path = TENANTS_ROOT / "_session.key"
SESSION_COOKIE_NAME: str = "lbx_space_session"
SESSION_TTL_SECONDS: int = 30 * 86400  # 30 天免重登（适配 iPad 主屏幕全屏打开）
QR_LOGIN_TTL_SECONDS: int = 600        # 扫码免重登临时令牌有效期（10 分钟）

_REGISTRY_LOCK = threading.Lock()
_SPACE_INIT_LOCKS: Dict[str, threading.Lock] = {}
_SPACE_INIT_LOCKS_GUARD = threading.Lock()
_INITIALIZED_SPACES: set[str] = set()

# 请求级上下文变量（每个异步协程 / 线程池请求独立隔离）
_CURRENT_TENANT_DIR: ContextVar[Optional[Path]] = ContextVar("lbx_tenant_dir", default=None)
_CURRENT_SPACE_META: ContextVar[Optional[Dict[str, Any]]] = ContextVar("lbx_space_meta", default=None)


def is_cloud_mode() -> bool:
    return CLOUD_MODE


def current_space() -> Optional[Dict[str, Any]]:
    return _CURRENT_SPACE_META.get()


def set_tenant_context(tenant_dir: Optional[Path], meta: Optional[Dict[str, Any]]) -> Tuple[Any, Any]:
    t1 = _CURRENT_TENANT_DIR.set(tenant_dir)
    t2 = _CURRENT_SPACE_META.set(meta)
    return t1, t2


def reset_tenant_context(tokens: Tuple[Any, Any]) -> None:
    t1, t2 = tokens
    _CURRENT_TENANT_DIR.reset(t1)
    _CURRENT_SPACE_META.reset(t2)


# ---------------- 动态租户路径路由（单机模式直接走 config 原始路径） ----------------
def get_data_dir() -> Path:
    d = _CURRENT_TENANT_DIR.get()
    if d is not None:
        return d
    return cfg.USER_DATA_DIR


def get_db_path() -> Path:
    d = _CURRENT_TENANT_DIR.get()
    if d is not None:
        return d / "learnbox.db"
    return cfg.DB_PATH


def get_upload_dir() -> Path:
    return get_data_dir() / "uploads"


def get_cropped_dir() -> Path:
    return get_data_dir() / "cropped"


def get_backups_dir() -> Path:
    return get_data_dir() / "backups"


def get_pack_state_file() -> Path:
    return get_data_dir() / "pack_state.json"


def get_master_key_file() -> Path:
    return get_data_dir() / ".master.key"


def get_license_file() -> Path:
    return get_data_dir() / "license.json"


def get_device_id_file() -> Path:
    return get_data_dir() / ".device_id"


def get_clock_state_file() -> Path:
    return get_data_dir() / ".clock_state"


def ensure_tenant_dirs(tenant_dir: Path) -> None:
    for sub in (
        tenant_dir,
        tenant_dir / "uploads",
        tenant_dir / "cropped",
        tenant_dir / "qimg_cache",
        tenant_dir / "backups",
    ):
        sub.mkdir(parents=True, exist_ok=True)


def get_space_init_lock(space_id: str) -> threading.Lock:
    with _SPACE_INIT_LOCKS_GUARD:
        lk = _SPACE_INIT_LOCKS.get(space_id)
        if lk is None:
            lk = threading.Lock()
            _SPACE_INIT_LOCKS[space_id] = lk
        return lk


def is_space_initialized(space_id: str) -> bool:
    return space_id in _INITIALIZED_SPACES


def mark_space_initialized(space_id: str) -> None:
    _INITIALIZED_SPACES.add(space_id)


# ---------------- 家庭口令注册表与 HMAC 会话签名 ----------------
def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _to_halfwidth_ascii(raw: str) -> str:
    out = []
    for ch in raw or "":
        code = ord(ch)
        if 0xFF01 <= code <= 0xFF5E:
            out.append(chr(code - 0xFEE0))
        elif code == 0x3000:
            out.append(" ")
        else:
            out.append(ch)
    return "".join(out)


def normalize_code(raw: str) -> str:
    """统一激活码/口令归一化：不区分大小写、忽略空格与全角差异、自动补齐省略连字符的 17 位激活码。"""
    s = _to_halfwidth_ascii(raw).strip().upper()
    s = re.sub(r"[\s\u200b\ufeff]+", "", s)
    for dash in ("—", "–", "－", "−", "﹣", "_"):
        s = s.replace(dash, "-")
    s = re.sub(r"-{2,}", "-", s).strip("-")
    if "-" not in s and re.fullmatch(r"LBX[0-9A-Z]{2}[0-9A-Z]{12}", s):
        s = f"{s[:5]}-{s[5:9]}-{s[9:13]}-{s[13:17]}"
    return s


def _normalize_code(raw: str) -> str:
    return normalize_code(raw)


def _hash_code(norm_code: str) -> str:
    return hashlib.sha256(f"learnbox-space-v1:{norm_code}".encode("utf-8")).hexdigest()


def _mask_code(norm_code: str) -> str:
    if len(norm_code) <= 8:
        return norm_code[:2] + "****"
    return f"{norm_code[:8]}••••{norm_code[-4:]}"


def _load_session_secret() -> bytes:
    env_sec = os.environ.get("LEARNBOX_SESSION_SECRET", "").strip()
    if env_sec:
        return hashlib.sha256(env_sec.encode("utf-8")).digest()
    TENANTS_ROOT.mkdir(parents=True, exist_ok=True)
    if SESSION_KEY_FILE.exists():
        raw = SESSION_KEY_FILE.read_bytes().strip()
        if raw:
            return hashlib.sha256(raw).digest()
    raw = base64.urlsafe_b64encode(os.urandom(32))
    SESSION_KEY_FILE.write_bytes(raw)
    return hashlib.sha256(raw).digest()


def _load_registry_unlocked() -> Dict[str, Any]:
    if SPACES_REGISTRY_FILE.exists():
        try:
            data = json.loads(SPACES_REGISTRY_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("spaces"), dict):
                return data
        except Exception:
            pass
    return {"spaces": {}}


def _save_registry_unlocked(reg: Dict[str, Any]) -> None:
    TENANTS_ROOT.mkdir(parents=True, exist_ok=True)
    tmp = SPACES_REGISTRY_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(SPACES_REGISTRY_FILE)


def generate_passcode(prefix: str = "LBX-HOME") -> str:
    alphabet = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
    g1 = "".join(secrets.choice(alphabet) for _ in range(4))
    g2 = "".join(secrets.choice(alphabet) for _ in range(4))
    return f"{prefix}-{g1}-{g2}"


def create_space(
    label: str,
    custom_code: str = "",
    student_name: str = "孩子",
    full_unlock: bool = True,
    note: str = "",
) -> Tuple[Dict[str, Any], str]:
    """创建一个新的家庭物理隔离空间，返回 (space_meta, 明文口令)。"""
    raw_code = custom_code.strip() if custom_code.strip() else generate_passcode()
    norm = _normalize_code(raw_code)
    if len(norm) < 6:
        raise ValueError("口令长度至少 6 位（建议使用默认随机口令）")
    code_hash = _hash_code(norm)

    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        for existing in reg["spaces"].values():
            if existing.get("code_hash") == code_hash:
                raise ValueError("该口令已被其他家庭空间使用，请换一个口令。")
        space_id = "sp_" + secrets.token_hex(6)
        meta = {
            "space_id": space_id,
            "label": (label or "试用家庭").strip(),
            "student_name": (student_name or "孩子").strip(),
            "code_hash": code_hash,
            "code_masked": _mask_code(norm),
            "full_unlock": bool(full_unlock),
            "disabled": False,
            "note": (note or "").strip(),
            "created_at": _now_str(),
            "last_seen_at": "",
        }
        reg["spaces"][space_id] = meta
        _save_registry_unlocked(reg)

    ensure_tenant_dirs(SPACES_DIR / space_id)
    return meta, raw_code.upper()


def list_spaces() -> List[Dict[str, Any]]:
    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        items = list(reg["spaces"].values())
    items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return items


def set_space_disabled(space_id: str, disabled: bool) -> Dict[str, Any]:
    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        if space_id not in reg["spaces"]:
            raise KeyError(f"未找到家庭空间：{space_id}")
        reg["spaces"][space_id]["disabled"] = bool(disabled)
        _save_registry_unlocked(reg)
        return dict(reg["spaces"][space_id])


def reset_space_code(space_id: str, custom_code: str = "") -> Tuple[Dict[str, Any], str]:
    raw_code = custom_code.strip() if custom_code.strip() else generate_passcode()
    norm = _normalize_code(raw_code)
    if len(norm) < 6:
        raise ValueError("口令长度至少 6 位")
    code_hash = _hash_code(norm)
    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        if space_id not in reg["spaces"]:
            raise KeyError(f"未找到家庭空间：{space_id}")
        for sid, existing in reg["spaces"].items():
            if sid != space_id and existing.get("code_hash") == code_hash:
                raise ValueError("该口令已被其他家庭空间使用")
        reg["spaces"][space_id]["code_hash"] = code_hash
        reg["spaces"][space_id]["code_masked"] = _mask_code(norm)
        _save_registry_unlocked(reg)
        return dict(reg["spaces"][space_id]), raw_code.upper()


def cloud_device_id_for_code(norm_code: str) -> str:
    """为同一枚激活码生成确定性的云端匿名设备 ID（满足 ^LBXD-[0-9A-F]{16}$ 规范，1 枚码的云端平板空间仅占 1 个名额）。"""
    h = hashlib.sha256(f"lbx-cloud-dev-v1:{norm_code}".encode("utf-8")).hexdigest()[:14].upper()
    return f"LBXD-C0{h}"


def upsert_license_space(
    norm_code: str,
    token: str,
    offline_until: str = "",
    devices_used: int = 1,
    max_devices: int = 2,
) -> Dict[str, Any]:
    """用已通过 auth.learnbox.cc 验签的桌面激活码自动注册/更新对应的云端物理隔离家庭空间（一码两用）。"""
    code_hash = _hash_code(norm_code)
    space_id = "lic_" + hashlib.sha256(f"lbx-cloud-space-v1:{norm_code}".encode("utf-8")).hexdigest()[:12]
    dev_id = cloud_device_id_for_code(norm_code)
    masked = _mask_code(norm_code)
    now_s = _now_str()

    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        existing = reg["spaces"].get(space_id)
        if existing:
            if existing.get("disabled"):
                raise PermissionError("该家庭云端空间已被管理员停用")
            existing["code_hash"] = code_hash
            existing["code_masked"] = masked
            existing["full_unlock"] = True
            existing["last_seen_at"] = now_s
            existing["offline_until"] = offline_until
            existing["devices_used"] = devices_used
            existing["max_devices"] = max_devices
            meta = dict(existing)
        else:
            meta = {
                "space_id": space_id,
                "label": f"家庭空间 ({norm_code[-4:]})",
                "student_name": "孩子",
                "code_hash": code_hash,
                "code_masked": masked,
                "full_unlock": True,
                "disabled": False,
                "source": "license_code",
                "cloud_device_id": dev_id,
                "offline_until": offline_until,
                "devices_used": devices_used,
                "max_devices": max_devices,
                "note": "通过桌面激活码一码两用自动开通",
                "created_at": now_s,
                "last_seen_at": now_s,
            }
            reg["spaces"][space_id] = meta
        _save_registry_unlocked(reg)

    tdir = SPACES_DIR / space_id
    ensure_tenant_dirs(tdir)
    # 写入固定云端 device_id 与真实 Ed25519 签名凭证（复用免费 50 页拍卷额度与资料包解密密钥！）
    (tdir / ".device_id").write_text(dev_id + "\n", encoding="utf-8")
    (tdir / "license.json").write_text(
        json.dumps(
            {
                "token": token,
                "code": norm_code,
                "activated_at": now_s,
                "channel": "cloud_unified_code",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return meta


def verify_passcode(raw_code: str) -> Optional[Dict[str, Any]]:
    norm = _normalize_code(raw_code)
    if not norm:
        return None
    h = _hash_code(norm)
    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        for sid, meta in reg["spaces"].items():
            if hmac.compare_digest(str(meta.get("code_hash") or ""), h):
                if meta.get("disabled"):
                    return None
                meta["last_seen_at"] = _now_str()
                _save_registry_unlocked(reg)
                return dict(meta)
    return None


def get_space_by_id(space_id: str, touch: bool = False) -> Optional[Dict[str, Any]]:
    with _REGISTRY_LOCK:
        reg = _load_registry_unlocked()
        meta = reg["spaces"].get(space_id)
        if not meta or meta.get("disabled"):
            return None
        if touch:
            now_s = _now_str()
            # 最多每分钟写一次 last_seen_at，避免高频写盘
            if (meta.get("last_seen_at") or "")[:16] != now_s[:16]:
                meta["last_seen_at"] = now_s
                _save_registry_unlocked(reg)
        return dict(meta)


def sign_session_cookie(space_id: str, code_hash: str) -> str:
    """生成带过期时间与口令版本绑定（改密/吊销即立刻失效）的 HMAC-SHA256 会话令牌。"""
    exp = int(time.time()) + SESSION_TTL_SECONDS
    ver = (code_hash or "")[:12]
    payload = f"{space_id}.{exp}.{ver}"
    sig = hmac.new(_load_session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    return f"{payload}.{sig}"


def verify_session_cookie(token: str) -> Optional[Dict[str, Any]]:
    raw = (token or "").strip()
    parts = raw.split(".")
    if len(parts) != 4:
        return None
    space_id, exp_s, ver, sig = parts
    try:
        exp = int(exp_s)
    except ValueError:
        return None
    if exp < int(time.time()):
        return None
    payload = f"{space_id}.{exp_s}.{ver}"
    expected_sig = hmac.new(_load_session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(sig, expected_sig):
        return None
    meta = get_space_by_id(space_id, touch=True)
    if not meta:
        return None
    # 口令被重置时旧 Cookie 自动失效
    if (meta.get("code_hash") or "")[:12] != ver:
        return None
    return meta


def sign_qr_login_token(space_id: str, code_hash: str) -> str:
    """生成 10 分钟有效的同家庭扫码免重登临时令牌（绑定口令版本，吊销/改密即刻失效）。"""
    exp = int(time.time()) + QR_LOGIN_TTL_SECONDS
    ver = (code_hash or "")[:12]
    payload = f"qr.{space_id}.{exp}.{ver}"
    sig = hmac.new(_load_session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    return f"{payload}.{sig}"


def verify_qr_login_token(token: str) -> Optional[Dict[str, Any]]:
    raw = (token or "").strip()
    parts = raw.split(".")
    if len(parts) != 5 or parts[0] != "qr":
        return None
    _, space_id, exp_s, ver, sig = parts
    try:
        exp = int(exp_s)
    except ValueError:
        return None
    if exp < int(time.time()):
        return None
    payload = f"qr.{space_id}.{exp_s}.{ver}"
    expected_sig = hmac.new(_load_session_secret(), payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    if not hmac.compare_digest(sig, expected_sig):
        return None
    meta = get_space_by_id(space_id, touch=True)
    if not meta:
        return None
    if (meta.get("code_hash") or "")[:12] != ver:
        return None
    return meta


def get_tenant_dir_for_space(space_id: str) -> Path:
    d = SPACES_DIR / space_id
    ensure_tenant_dirs(d)
    return d
