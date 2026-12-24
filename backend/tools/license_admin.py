# -*- coding: utf-8 -*-
"""学径 LearnBox · Ed25519 授权管理与离线发码 CLI 工具。

用法示例：
  1. 生成 Ed25519 密钥对（私钥仅存于本地 secrets/，严禁提交到 Git）：
     python backend/tools/license_admin.py keygen
  2. 批量生成激活码（用于导入 Cloudflare D1 / 面包多 / 小红书店铺）：
     python backend/tools/license_admin.py mint --prefix LBX8A --count 20 --scope sh-hujiao-8a
  3. 签发一枚 30 天离线签名凭证（可直接粘贴到客户端离线激活，或做端到端测试）：
     python backend/tools/license_admin.py sign --code LBX8A-TEST-0001-2026 --device <device_id> --days 30
"""
from __future__ import annotations

import argparse
import base64
import json
import secrets
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
SECRETS_DIR = ROOT_DIR / "secrets"
PRIV_PATH = SECRETS_DIR / "ed25519_private.pem"
PUB_PATH = SECRETS_DIR / "ed25519_public.b64"
PACK_KEYS_PATH = SECRETS_DIR / "pack_keys.json"
ADMIN_TOKEN_PATH = SECRETS_DIR / "admin_token.txt"
DEFAULT_SERVER = "https://auth.learnbox.cc"

# 去除易混淆字符 0/O/1/I/L
ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def _b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def canonical_payload(payload: dict) -> bytes:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


def cmd_keygen(force: bool = False) -> None:
    SECRETS_DIR.mkdir(parents=True, exist_ok=True)
    if PRIV_PATH.exists() and not force:
        pub_b64 = PUB_PATH.read_text(encoding="utf-8").strip() if PUB_PATH.exists() else ""
        print(f"私钥已存在：{PRIV_PATH}（如需覆盖请加 --force）")
        print(f"PUBLIC_KEY_B64 = {pub_b64}")
        return
    priv = Ed25519PrivateKey.generate()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_raw = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    pub_b64 = base64.b64encode(pub_raw).decode("ascii")
    PRIV_PATH.write_bytes(priv_pem)
    PUB_PATH.write_text(pub_b64 + "\n", encoding="utf-8")
    print(f"✅ 已生成 Ed25519 密钥对：")
    print(f"   私钥（绝密，仅放本机/Cloudflare Secret）：{PRIV_PATH}")
    print(f"   公钥（可内置到客户端 license_mgr.py）：{pub_b64}")


def _rand_group(n: int = 4) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(n))


def cmd_mint(prefix: str, count: int, scope: str, max_devices: int) -> None:
    codes = [f"{prefix}-{_rand_group()}-{_rand_group()}-{_rand_group()}" for _ in range(count)]
    print(f"-- 生成 {count} 枚激活码（scope={scope}, max_devices={max_devices}）")
    for c in codes:
        print(c)
    print("\n-- 可直接导入 Cloudflare D1 (licenses 表) 的 SQL：")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for c in codes:
        print(
            f"INSERT INTO licenses (code, scopes_json, max_devices, status, note, created_at) "
            f"VALUES ('{c}', '[\"{scope}\"]', {max_devices}, 'active', 'batch', '{now}');"
        )


def ensure_pack_key(scope: str = "sh-hujiao-8a") -> str:
    """获取或生成指定学段的 AES-256-GCM 资料包内容密钥（仅存本地 secrets/pack_keys.json，绝不入库）。"""
    SECRETS_DIR.mkdir(parents=True, exist_ok=True)
    keys = {}
    if PACK_KEYS_PATH.exists():
        try:
            keys = json.loads(PACK_KEYS_PATH.read_text(encoding="utf-8"))
        except Exception:
            keys = {}
    if not keys.get(scope):
        keys[scope] = base64.b64encode(secrets.token_bytes(32)).decode("ascii")
        PACK_KEYS_PATH.write_text(json.dumps(keys, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return keys[scope]


def load_pack_keys(scopes: List[str]) -> dict:
    if not PACK_KEYS_PATH.exists():
        return {}
    try:
        all_keys = json.loads(PACK_KEYS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {s: all_keys[s] for s in scopes if s in all_keys}


def sign_token(
    code: str,
    device_id: str,
    scopes: List[str],
    days: int = 30,
    max_devices: int = 2,
    tier: str = "grade_full",
) -> str:
    if not PRIV_PATH.exists():
        raise FileNotFoundError(f"未找到私钥 {PRIV_PATH}，请先执行 keygen")
    priv = serialization.load_pem_private_key(PRIV_PATH.read_bytes(), password=None)
    assert isinstance(priv, Ed25519PrivateKey)
    now = datetime.now(timezone.utc)
    offline_until = now + timedelta(days=days)
    payload = {
        "v": 1,
        "code": code.strip().upper(),
        "tier": tier,
        "scopes": scopes,
        "device_id": device_id.strip(),
        "max_devices": max_devices,
        "issued_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "offline_until": offline_until.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    pkeys = load_pack_keys(scopes)
    if pkeys:
        payload["pack_keys"] = pkeys
    raw = canonical_payload(payload)
    sig = priv.sign(raw)
    return f"LBX1.{_b64u(raw)}.{_b64u(sig)}"


def _load_admin_token() -> str:
    if not ADMIN_TOKEN_PATH.exists():
        raise FileNotFoundError(f"未找到管理员密钥 {ADMIN_TOKEN_PATH}")
    tok = ADMIN_TOKEN_PATH.read_text(encoding="utf-8").strip()
    if not tok:
        raise ValueError("secrets/admin_token.txt 为空")
    return tok


def _admin_request(server: str, path: str, method: str = "GET", body: Optional[dict] = None) -> bytes:
    tok = _load_admin_token()
    url = server.rstrip("/") + path
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json",
            "User-Agent": "LearnBox-Admin-CLI/1.3",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read()


def cmd_cloud_mint(server: str, prefix: str, count: int, scopes: List[str], max_devices: int, note: str, out_file: str) -> None:
    raw = _admin_request(
        server,
        "/v1/admin/mint",
        method="POST",
        body={"prefix": prefix, "count": count, "scopes": scopes, "max_devices": max_devices, "note": note},
    )
    res = json.loads(raw.decode("utf-8"))
    codes = res.get("codes") or []
    print(f"✅ 已在云端 D1 成功生成并激活入库 {len(codes)} 枚卡密（scopes={scopes}, max_devices={max_devices}）：")
    for c in codes:
        print("  ", c)
    if out_file:
        p = Path(out_file)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(codes) + "\n", encoding="utf-8")
        print(f"\n📦 已导出小红书/发卡平台直接导入格式（一行一码）：{p.resolve()}")


def cmd_revoke(server: str, code: str) -> None:
    raw = _admin_request(server, "/v1/admin/revoke", method="POST", body={"code": code})
    res = json.loads(raw.decode("utf-8"))
    print(f"✅ 作废结果：{res}")


def cmd_waitlist(server: str, csv_out: str) -> None:
    if csv_out:
        raw = _admin_request(server, "/v1/admin/waitlist?format=csv", method="GET")
        p = Path(csv_out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        print(f"✅ 已导出官网早鸟与 Mac 预约名单 CSV：{p.resolve()}")
        return
    raw = _admin_request(server, "/v1/admin/waitlist", method="GET")
    res = json.loads(raw.decode("utf-8"))
    print(f"📋 官网早鸟预约总人数：{res.get('total', 0)}")
    print(f"   按设备平台分布：{json.dumps(res.get('by_platform', {}), ensure_ascii=False)}")
    print(f"   按孩子年级分布：{json.dumps(res.get('by_grade', {}), ensure_ascii=False)}")
    for item in (res.get("items") or [])[:20]:
        print(f"   - [{item.get('created_at')}] {item.get('contact')} | 年级={item.get('grade')} | 平台={item.get('platform')} | 备注={item.get('note')}")


def cmd_promo_stats(server: str) -> None:
    raw = _admin_request(server, "/v1/admin/promo-stats", method="GET")
    res = json.loads(raw.decode("utf-8"))
    print(f"📊 官方推广免费识卷网关状态：enabled={res.get('enabled')} | configured={res.get('configured')}")
    print(f"   全站总额度：已用 {res.get('global_used', 0)} / {res.get('global_limit', 2000)} 页（剩余 {res.get('global_remaining', 0)} 页）")
    print(f"   单设备上限：未激活累计 {res.get('free_limit', 10)} 页 ｜ 已激活累计 {res.get('activated_limit', 50)} 页（每日上限 {res.get('daily_limit', 20)} 页）")
    print(f"   累计使用设备数：{res.get('total_devices', 0)} 台")
    for d in (res.get("top_devices") or [])[:20]:
        print(f"   - {d.get('device_id')} | 已用 {d.get('used_pages')} 页 | 最近 {d.get('last_used_at')}")


def main() -> None:
    parser = argparse.ArgumentParser(description="学径 LearnBox Ed25519 授权与运营管理工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_kg = sub.add_parser("keygen", help="生成 Ed25519 密钥对")
    p_kg.add_argument("--force", action="store_true")

    p_m = sub.add_parser("mint", help="本地离线生成激活码与 SQL")
    p_m.add_argument("--prefix", default="LBX8A")
    p_m.add_argument("--count", type=int, default=10)
    p_m.add_argument("--scope", default="sh-hujiao-8a")
    p_m.add_argument("--max-devices", type=int, default=2)

    p_cm = sub.add_parser("cloud-mint", help="直接调 auth.learnbox.cc 批量铸码入库并导出小红书自动发货卡密 .txt")
    p_cm.add_argument("--server", default=DEFAULT_SERVER)
    p_cm.add_argument("--prefix", default="LBX8A")
    p_cm.add_argument("--count", type=int, default=20)
    p_cm.add_argument("--scopes", default="sh-hujiao-8a")
    p_cm.add_argument("--max-devices", type=int, default=2)
    p_cm.add_argument("--note", default="xhs_shop_batch")
    p_cm.add_argument("--out", default="", help="导出纯净卡密文本路径（一行一码，如 secrets/xhs_batch.txt）")

    p_rv = sub.add_parser("revoke", help="作废指定激活码（如退款订单）")
    p_rv.add_argument("--server", default=DEFAULT_SERVER)
    p_rv.add_argument("--code", required=True)

    p_wl = sub.add_parser("waitlist", help="查看官网早鸟/Mac预约统计或导出 CSV")
    p_wl.add_argument("--server", default=DEFAULT_SERVER)
    p_wl.add_argument("--csv", default="", help="导出 CSV 路径（如 secrets/waitlist.csv）")

    p_ps = sub.add_parser("promo-stats", help="查看推广期官方免费识卷网关 500 页总池与设备用量统计")
    p_ps.add_argument("--server", default=DEFAULT_SERVER)

    p_s = sub.add_parser("sign", help="签发 30 天离线签名凭证 LBX1.<payload>.<sig>")
    p_s.add_argument("--code", required=True)
    p_s.add_argument("--device", required=True, help="目标机器匿名设备 ID（客户端弹窗中可复制）")
    p_s.add_argument("--scopes", default="sh-hujiao-8a", help="逗号分隔已购学段，如 sh-hujiao-8a,sh-hujiao-8b")
    p_s.add_argument("--days", type=int, default=30)
    p_s.add_argument("--max-devices", type=int, default=2)

    p_pk = sub.add_parser("packkey", help="生成或查看资料包 AES-256 内容加密密钥（存本地 secrets/pack_keys.json）")
    p_pk.add_argument("--scope", default="sh-hujiao-8a")

    args = parser.parse_args()
    if args.cmd == "keygen":
        cmd_keygen(args.force)
    elif args.cmd == "packkey":
        k = ensure_pack_key(args.scope)
        print(f"✅ 资料包内容密钥已就绪 ({args.scope}): {PACK_KEYS_PATH}")
        print(f"   提示：可将 {PACK_KEYS_PATH} 整份 JSON 写入 Cloudflare Worker Secret: PACK_KEYS_JSON")
        print(f"   SHA-prefix = {k[:8]}…")
    elif args.cmd == "mint":
        cmd_mint(args.prefix, args.count, args.scope, args.max_devices)
    elif args.cmd == "cloud-mint":
        scopes = [s.strip() for s in args.scopes.split(",") if s.strip()]
        cmd_cloud_mint(args.server, args.prefix, args.count, scopes, args.max_devices, args.note, args.out)
    elif args.cmd == "revoke":
        cmd_revoke(args.server, args.code)
    elif args.cmd == "waitlist":
        cmd_waitlist(args.server, args.csv)
    elif args.cmd == "promo-stats":
        cmd_promo_stats(args.server)
    elif args.cmd == "sign":
        scopes = [s.strip() for s in args.scopes.split(",") if s.strip()]
        tok = sign_token(args.code, args.device, scopes, args.days, args.max_devices)
        print(tok)


if __name__ == "__main__":
    main()
