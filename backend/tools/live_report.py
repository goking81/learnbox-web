# -*- coding: utf-8 -*-
r"""学径 LearnBox 一键实时运营战报（下载人数/城市分布/激活码使用/免费拍照额度/官网留资）。

用法：
    & 'D:\LearnBox-Web\.venv\Scripts\python.exe' 'D:\LearnBox-Web\backend\tools\live_report.py'
"""
import json
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADMIN_TOKEN_FILE = ROOT / "secrets" / "admin_token.txt"
API_URL = "https://auth.learnbox.cc/v1/admin/overview"


def to_bj(iso: str) -> str:
    if not iso:
        return "-"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone(timezone(timedelta(hours=8))).strftime("%m-%d %H:%M")
    except Exception:
        return iso


def main() -> None:
    tok = ADMIN_TOKEN_FILE.read_text(encoding="utf-8").strip()
    req = urllib.request.Request(
        API_URL,
        headers={
            "Authorization": f"Bearer {tok}",
            "User-Agent": "LearnBox-LiveReport/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    dl = data["downloads"]
    lic = data["licenses"]
    pv = data["promo_vision"]
    wl = data["waitlist"]

    print(f"================ LearnBox 实时战报（{data['bj_date']} {to_bj(data['generated_at'])}）================")
    print(f"\n[1] 安装包直连下载（auth.learnbox.cc/download/LearnBox-win64.zip）")
    print(f"    累计下载：{dl['total']} 次（去重 {dl['unique_downloaders']} 人） | 今日：{dl['today']} 次（去重 {dl['today_unique']} 人）")
    if dl["by_city"]:
        locs = ", ".join(f"{x['loc']}({x['uniq']}人/{x['cnt']}次)" for x in dl["by_city"][:8])
        print(f"    地区分布：{locs}")
    if dl["recent"]:
        print("    最近下载：")
        for r in dl["recent"][:8]:
            loc = r.get("city") or r.get("country") or "-"
            print(f"      · {to_bj(r['created_at'])} | v{r['version']} | {loc} | 来源:{r['source']} | 用户:{r['ip_hash'][:8]}")

    print(f"\n[2] 激活码与绑定电脑")
    print(f"    总码数：{lic['total_codes']} | 已激活码数：{lic['activated_codes']} | 已绑设备：{lic['total_bound_devices']} 台")
    for batch, info in lic["by_batch"].items():
        print(f"    · 批次 [{batch}]: {info['activated_codes']}/{info['total']} 个已用（共绑 {info['bound_devices']} 台电脑）")
    if lic["activated_list"]:
        print("    已激活明细：")
        for item in lic["activated_list"]:
            for d in item["devices"]:
                print(
                    f"      · {item['code']} [{item['note']}] -> {d['device_id']} "
                    f"(v{d.get('app_version') or '?'}) 首激 {to_bj(d.get('first_seen'))} / 最近 {to_bj(d.get('last_seen'))}"
                )

    print(f"\n[3] 推广期免配置拍照识卷通道")
    print(f"    全站已用：{pv['global_used']} / {pv['global_limit']} 页（剩余 {pv['global_remaining']} 页） | 触达设备：{pv['active_devices']} 台")
    for d in pv["devices"][:10]:
        print(f"      · {d['device_id']} | 累计 {d['used_pages']} 页 | 最近 {to_bj(d.get('last_used_at'))}")

    print(f"\n[4] 官网早鸟 / Mac 留资名单（k12.learnbox.cc）")
    print(f"    累计留资：{wl['total']} 条")
    for w in wl["recent"][:10]:
        print(f"      · {to_bj(w['created_at'])} | {w['platform']} | {w['grade']} | {w['contact']} | {w.get('note') or ''}")


if __name__ == "__main__":
    main()
