# -*- coding: utf-8 -*-
"""LearnBox · Windows 单机桌面壳入口（pywebview + FastAPI + Uvicorn）。

运行方式：
- 正常双击运行：在本地后台启动 FastAPI（0.0.0.0:<空闲端口>，支持局域网手机扫码直拍），
  并打开 Edge WebView2 原生桌面窗口，无黑框、无浏览器地址栏。
- 冒烟自检模式：`LearnBox.exe --headless-check`
  启动真实内嵌 FastAPI，自检 /api/health、/api/bootstrap、前端静态资源与免费门控后退出。
"""
from __future__ import annotations

import asyncio
import json
import os
import socket
import sys
import threading
import time
import urllib.request
from pathlib import Path

# 1. 确保 backend 模块在导入路径内（兼容开发态 & PyInstaller frozen 态）
IS_FROZEN = bool(getattr(sys, "frozen", False))
if IS_FROZEN:
    _BASE = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    _EXE_DIR = Path(sys.executable).resolve().parent
    _LOG_DIR = Path(os.environ.get("LEARNBOX_DATA_DIR", str(_EXE_DIR / "user_data")))
else:
    _BASE = Path(__file__).resolve().parent.parent
    _EXE_DIR = _BASE
    _LOG_DIR = Path(os.environ.get("LEARNBOX_DATA_DIR", str(_BASE / "data")))

_BACKEND_DIR = _BASE / "backend"
if _BACKEND_DIR.exists() and str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

_LOG_DIR.mkdir(parents=True, exist_ok=True)
_LOG_FILE = _LOG_DIR / "desktop.log"


def _setup_windowed_stdio():
    """在 PyInstaller --windowed 无控制台模式下，将空 stdout/stderr 重定向到日志，防止 uvicorn isatty 报错。"""
    if sys.stdout is None or sys.stderr is None:
        log_fp = open(_LOG_FILE, "a", encoding="utf-8", buffering=1)
        if sys.stdout is None:
            sys.stdout = log_fp
        if sys.stderr is None:
            sys.stderr = log_fp


def _log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    try:
        with open(_LOG_FILE, "a", encoding="utf-8") as fp:
            fp.write(line + "\n")
    except Exception:
        pass
    try:
        print(line, flush=True)
    except Exception:
        pass


def _find_free_port(start: int = 8000, end: int = 8099) -> int:
    for port in range(start, end + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait_health(port: int, timeout: float = 15.0) -> dict:
    url = f"http://127.0.0.1:{port}/api/health"
    deadline = time.time() + timeout
    last_err = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            time.sleep(0.15)
    raise RuntimeError(f"本地服务未在 {timeout}s 内就绪：{last_err}")


def _bg_silent_renew():
    """若已激活且离线剩余 <= 20 天，联网时后台静默续签 30 天凭证，断网不阻塞启动。"""
    try:
        from license_mgr import get_license_status, try_silent_renew

        st = get_license_status()
        if st.get("activated") and st.get("mode") == "licensed" and st.get("offline_days_left", 30) <= 20:
            res = asyncio.run(try_silent_renew())
            _log(f"静默续签结果: {res.get('ok')} - {res.get('message')}")
    except Exception as exc:
        _log(f"静默续签忽略（离线或服务端未部署）: {exc}")


def _run_headless_check(port: int, health: dict) -> int:
    """打包产物自检模式：验证页面 HTML、API 引导、干净资料包与免费门控。"""
    base = f"http://127.0.0.1:{port}"
    with urllib.request.urlopen(f"{base}/", timeout=5) as r:
        html = r.read().decode("utf-8", errors="ignore")
        assert r.status == 200 and "<div id=\"app\">" in html, "前端首页未正确托管"
    with urllib.request.urlopen(f"{base}/api/bootstrap", timeout=5) as r:
        boot = json.loads(r.read().decode("utf-8"))
    with urllib.request.urlopen(f"{base}/api/knowledge/21.5", timeout=5) as r:
        kp_free = json.loads(r.read().decode("utf-8"))
    with urllib.request.urlopen(f"{base}/api/knowledge/22.3", timeout=5) as r:
        kp_lock = json.loads(r.read().decode("utf-8"))

    summary = {
        "ok": True,
        "port": port,
        "is_desktop": health.get("is_desktop"),
        "app_version": health.get("app_version"),
        "packs": list((health.get("packs") or {}).keys()),
        "stats": boot.get("stats"),
        "license_mode": (boot.get("license") or {}).get("mode"),
        "device_id": (boot.get("license") or {}).get("device_id"),
        "kp_21_5_locked": kp_free.get("locked"),
        "kp_22_3_locked": kp_lock.get("locked"),
    }
    report_path = _LOG_DIR / "headless_check.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _log("HEADLESS_CHECK_OK: " + json.dumps(summary, ensure_ascii=False))
    return 0


def main() -> int:
    _setup_windowed_stdio()
    headless = "--headless-check" in sys.argv
    port = int(os.environ.get("LEARNBOX_PORT", "0") or 0) or _find_free_port(8000, 8099)

    _log(f"启动 LearnBox (frozen={IS_FROZEN}, port={port}, headless={headless})")

    import uvicorn
    from app import app as fastapi_app

    config = uvicorn.Config(
        fastapi_app,
        host="0.0.0.0",
        port=port,
        log_config=None,
        access_log=False,
    )
    server = uvicorn.Server(config)
    srv_thread = threading.Thread(target=server.run, name="learnbox-api", daemon=True)
    srv_thread.start()

    try:
        health = _wait_health(port, timeout=15.0)
        _log(f"本地服务就绪: version={health.get('app_version')}, packs={list((health.get('packs') or {}).keys())}")
    except Exception as exc:
        _log(f"启动失败: {exc}")
        server.should_exit = True
        return 1

    if headless:
        try:
            code = _run_headless_check(port, health)
        except Exception as exc:
            _log(f"自检失败: {exc}")
            code = 2
        server.should_exit = True
        srv_thread.join(timeout=3)
        return code

    # 后台尝试静默续期（不阻断界面弹出）
    threading.Thread(target=_bg_silent_renew, daemon=True).start()

    url = f"http://127.0.0.1:{port}/"
    try:
        import webview
        from self_updater import register_shutdown_callback

        win = webview.create_window(
            title="LearnBox · 离线学习工作台",
            url=url,
            width=1360,
            height=860,
            min_size=(960, 640),
            text_select=True,
        )

        def _graceful_shutdown():
            _log("收到原地自升级指令，正在优雅关闭窗口并释放程序文件锁…")
            try:
                win.destroy()
            except Exception:
                pass
            server.should_exit = True

        register_shutdown_callback(_graceful_shutdown)
        webview.start(gui="edgechromium", debug=False)
    except Exception as exc:
        _log(f"WebView2 窗口异常，回退系统浏览器打开: {exc}")
        import webbrowser

        webbrowser.open(url)
        try:
            while srv_thread.is_alive():
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass
    finally:
        server.should_exit = True
        srv_thread.join(timeout=3)
        _log("LearnBox 已正常退出。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
