# -*- coding: utf-8 -*-
"""客户自备 API Key（BYOK）的 AES-256-GCM 加密存储与掩码显示。"""
import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from tenant_ctx import get_master_key_file


def _load_master_key() -> bytes:
    env_key = os.environ.get("LEARNBOX_MASTER_KEY", "").strip()
    if env_key:
        return hashlib.sha256(env_key.encode("utf-8")).digest()
    mkf = get_master_key_file()
    if mkf.exists():
        raw = mkf.read_bytes().strip()
        return hashlib.sha256(raw).digest()
    raw = base64.urlsafe_b64encode(os.urandom(32))
    mkf.parent.mkdir(parents=True, exist_ok=True)
    mkf.write_bytes(raw)
    return hashlib.sha256(raw).digest()


def encrypt_secret(plain: str) -> str:
    if not plain:
        return ""
    key = _load_master_key()
    nonce = os.urandom(12)
    ct = AESGCM(key).encrypt(nonce, plain.encode("utf-8"), None)
    return base64.urlsafe_b64encode(nonce + ct).decode("ascii")


def decrypt_secret(token: str) -> str:
    if not token:
        return ""
    key = _load_master_key()
    raw = base64.urlsafe_b64decode(token.encode("ascii"))
    nonce, ct = raw[:12], raw[12:]
    return AESGCM(key).decrypt(nonce, ct, None).decode("utf-8")


def mask_secret(plain: str) -> str:
    if not plain:
        return ""
    if len(plain) <= 8:
        return plain[:2] + "****"
    return f"{plain[:4]}••••••••{plain[-4:]}"
