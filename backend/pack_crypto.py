# -*- coding: utf-8 -*-
"""学径 LearnBox · 资料包字段级 AES-256-GCM 加密引擎。

混合防破解核心：
- 免费体验额度（4 必考考点 + 2 互动模型 + 免费样板题）在 packs/*.db 中保持明文，双击秒开；
- 付费全册内容（其余 37 考点精讲、15 模型解析与 SVG、全部付费母题）写入磁盘前全部使用
  AES-256-GCM（ENC1:<base64(12B_nonce + ciphertext + 16B_tag)>）高强度加密；
- 32 字节内容密钥（pack_key）绝不出现在前端、客户端代码或 .exe 中，仅存在于本地 secrets/
  与 Cloudflare Worker Secret，仅在激活码/离线凭证通过 Ed25519 验签后随签名载荷下发，
  由客户端在内存中按需 0.3 秒即时解密展示，本地磁盘始终保持密文态。
"""
from __future__ import annotations

import base64
import os
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

PREFIX = "ENC1:"


def generate_pack_key_b64() -> str:
    """生成 256-bit (32 bytes) 随机 AES 内容密钥（Base64）。"""
    return base64.b64encode(os.urandom(32)).decode("ascii")


def is_encrypted(val: Optional[str]) -> bool:
    return isinstance(val, str) and val.startswith(PREFIX)


def encrypt_field(plaintext: Optional[str], key_b64: str) -> str:
    """使用 AES-256-GCM 加密单个文本字段（空字符串保持为空，不浪费空间）。"""
    if not plaintext:
        return ""
    if is_encrypted(plaintext):
        return plaintext
    key = base64.b64decode(key_b64.strip())
    nonce = os.urandom(12)
    ct = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), None)
    return PREFIX + base64.urlsafe_b64encode(nonce + ct).decode("ascii")


def decrypt_field(val: Optional[str], key_b64: Optional[str]) -> str:
    """按需内存解密；非 ENC1 前缀视为明文（兼容免费体验区与本地自用库）。"""
    if not val:
        return ""
    if not is_encrypted(val):
        return val
    if not key_b64:
        return ""
    try:
        key = base64.b64decode(key_b64.strip())
        raw = base64.urlsafe_b64decode(val[len(PREFIX):])
        nonce, ct = raw[:12], raw[12:]
        return AESGCM(key).decrypt(nonce, ct, None).decode("utf-8")
    except Exception:
        return ""
