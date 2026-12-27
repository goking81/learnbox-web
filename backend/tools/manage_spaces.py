# -*- coding: utf-8 -*-
"""学径 LearnBox · 云端多家庭口令空间管理 CLI（app.learnbox.cc 专用）。

常用命令示例：
  # 1. 为朋友新建独立家庭空间并生成专属口令（默认全解锁八上五科）
  python backend/tools/manage_spaces.py create --label "老王家八上" --student "小明"

  # 2. 查看所有已开通的家庭空间（备注、状态、错题数、最近访问时间）
  python backend/tools/manage_spaces.py list

  # 3. 停用 / 恢复 / 重置某个家庭口令
  python backend/tools/manage_spaces.py revoke sp_xxxxxx
  python backend/tools/manage_spaces.py enable sp_xxxxxx
  python backend/tools/manage_spaces.py reset-code sp_xxxxxx
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

import tenant_ctx as tc


def _space_stats(space_id: str) -> tuple[int, float]:
    sdir = tc.SPACES_DIR / space_id
    if not sdir.exists():
        return 0, 0.0
    m_cnt = 0
    dbp = sdir / "learnbox.db"
    if dbp.is_file():
        try:
            con = sqlite3.connect(str(dbp))
            m_cnt = con.execute("SELECT COUNT(*) FROM mistakes").fetchone()[0]
            con.close()
        except Exception:
            pass
    total_bytes = sum(p.stat().st_size for p in sdir.rglob("*") if p.is_file())
    return m_cnt, round(total_bytes / (1024 * 1024), 2)


def cmd_create(args: argparse.Namespace) -> None:
    meta, plain_code = tc.create_space(
        label=args.label,
        custom_code=args.code or "",
        student_name=args.student or "孩子",
        full_unlock=not args.trial,
        note=args.note or "",
    )
    domain = os.environ.get("LEARNBOX_CLOUD_URL", "https://app.learnbox.cc").rstrip("/")
    print("\n✅ 已创建独立家庭空间（物理目录 100% 隔离）：")
    print(f"   空间 ID   : {meta['space_id']}")
    print(f"   家庭备注  : {meta['label']}（默认档案：{meta['student_name']}）")
    print(f"   专属口令  : {plain_code}")
    print(f"   权限级别  : {'八上五科完整版（全解锁）' if meta['full_unlock'] else '免费体验版'}")
    print(f"   数据目录  : {tc.SPACES_DIR / meta['space_id']}")
    print("\n--- 可直接复制发微信给朋友的邀请说明 ---")
    print(
        f"给你开了个「学径 LearnBox 八上五科」独立家庭空间（数据完全隔离，只存你家自己的错题和进度）：\n"
        f"1. 用 iPad / 安卓平板 / 电脑浏览器打开：{domain}\n"
        f"2. 输入你的家庭专属口令：{plain_code}（输一次记住 30 天）\n"
        f"3. 推荐 iPad Safari 点右上角「分享 ⎙ → 添加到主屏幕」，以后点桌面绿色图标就能全屏像 App 一样直接用！"
    )
    print("------------------------------------------\n")


def cmd_list(_: argparse.Namespace) -> None:
    items = tc.list_spaces()
    if not items:
        print(f"当前尚无家庭空间（注册表：{tc.SPACES_REGISTRY_FILE}）。可用 create 命令创建。")
        return
    print(f"\n共 {len(items)} 个云端家庭空间（根目录：{tc.TENANTS_ROOT}）：\n")
    print(f"{'Space ID':<16} {'状态':<6} {'级别':<6} {'口令(脱敏)':<18} {'错题数':<6} {'占用MB':<8} {'最近访问':<20} 备注")
    print("-" * 104)
    for it in items:
        mc, mb = _space_stats(it["space_id"])
        st = "停用" if it.get("disabled") else "正常"
        lv = "完整版" if it.get("full_unlock") else "体验版"
        print(
            f"{it['space_id']:<16} {st:<6} {lv:<6} {it.get('code_masked',''):<18} "
            f"{mc:<6} {mb:<8.2f} {(it.get('last_seen_at') or '-'):<20} {it.get('label','')}"
        )
    print()


def cmd_revoke(args: argparse.Namespace) -> None:
    meta = tc.set_space_disabled(args.space_id, True)
    print(f"🛑 已停用家庭空间 {meta['space_id']}（{meta['label']}），其平板会话已立即失效。")


def cmd_enable(args: argparse.Namespace) -> None:
    meta = tc.set_space_disabled(args.space_id, False)
    print(f"✅ 已恢复家庭空间 {meta['space_id']}（{meta['label']}）。")


def cmd_reset(args: argparse.Namespace) -> None:
    meta, plain_code = tc.reset_space_code(args.space_id, args.code or "")
    print(f"🔑 已重置家庭空间 {meta['space_id']}（{meta['label']}）口令，旧设备需重新登录：")
    print(f"   新口令：{plain_code}")


def main() -> None:
    p = argparse.ArgumentParser(description="学径 LearnBox 云端多家庭口令空间管理工具")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_c = sub.add_parser("create", help="创建新的家庭专属口令空间")
    p_c.add_argument("--label", required=True, help="家庭备注（如：老王家八上）")
    p_c.add_argument("--student", default="孩子", help="默认孩子档案名称（默认：孩子）")
    p_c.add_argument("--code", default="", help="自定义口令（留空则自动生成高熵随机口令）")
    p_c.add_argument("--trial", action="store_true", help="以免费体验版模式创建（不加则默认解锁五科完整版）")
    p_c.add_argument("--note", default="", help="附加备注")
    p_c.set_defaults(func=cmd_create)

    p_l = sub.add_parser("list", help="查看全部家庭空间及用量")
    p_l.set_defaults(func=cmd_list)

    p_r = sub.add_parser("revoke", help="停用指定家庭空间（立即踢下线）")
    p_r.add_argument("space_id")
    p_r.set_defaults(func=cmd_revoke)

    p_e = sub.add_parser("enable", help="重新启用已停用的家庭空间")
    p_e.add_argument("space_id")
    p_e.set_defaults(func=cmd_enable)

    p_rc = sub.add_parser("reset-code", help="重置指定家庭空间口令（旧会话立即失效）")
    p_rc.add_argument("space_id")
    p_rc.add_argument("--code", default="", help="指定新口令（留空随机生成）")
    p_rc.set_defaults(func=cmd_reset)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
