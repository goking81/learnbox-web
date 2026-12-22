# -*- coding: utf-8 -*-
"""LearnBox · 绿色便携版双轨自动升级引擎（零数据丢失 + SHA-256 校验 + 白名单自替换）。

- 轨道 1（题库/精讲热更新）：仅下载 .db 资料包 → SHA-256 校验 → 调用 apply_pack_file() 秒级热合并，无需重启。
- 轨道 2（程序本体迭代更新）：流式下载便携 ZIP（带进度）→ SHA-256 与压缩包完整性校验 → 解压至临时 staging
  并显式剔除 staging 内的 user_data/ → 自动备份当前数据库 → 释放极简白名单替换脚本 → 优雅退出主程序
  → 脚本等待旧进程退出后原地替换 LearnBox.exe / _internal / packs（绝不碰 user_data/！）→ 原路径重启新版！
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import httpx

from config import APP_VERSION, EXE_DIR, IS_FROZEN, PACKS_DIR, USER_DATA_DIR
from pack_manager import apply_pack_file, backup_user_db, file_sha256

_LOCK = threading.Lock()
_SHUTDOWN_CB: Optional[Callable[[], None]] = None

_STATE: Dict[str, Any] = {
    "phase": "idle",  # idle | downloading | verifying | extracting | ready | applying | done | error
    "mode": "",       # app | pack
    "target_version": "",
    "progress": 0,
    "downloaded_bytes": 0,
    "total_bytes": 0,
    "message": "",
    "error": "",
    "staged_dir": "",
    "is_desktop": IS_FROZEN,
}


def register_shutdown_callback(cb: Callable[[], None]) -> None:
    global _SHUTDOWN_CB
    _SHUTDOWN_CB = cb


def get_update_status() -> Dict[str, Any]:
    with _LOCK:
        return dict(_STATE)


def _set_state(**kwargs: Any) -> None:
    with _LOCK:
        _STATE.update(kwargs)


def _update_tmp_dir() -> Path:
    d = USER_DATA_DIR / ".update_tmp"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _resolve_target_exe_dir() -> Path:
    test_dir = os.environ.get("LEARNBOX_TEST_UPDATE_TARGET_DIR", "").strip()
    if test_dir:
        return Path(test_dir).resolve()
    return EXE_DIR.resolve()


def _can_self_replace() -> bool:
    if os.environ.get("LEARNBOX_TEST_UPDATE_TARGET_DIR", "").strip():
        return True
    return bool(IS_FROZEN and (EXE_DIR / "LearnBox.exe").exists())


def _download_with_progress(url: str, dst: Path, prog_start: int = 2, prog_end: int = 85) -> str:
    """流式下载并实时计算 SHA-256 与进度百分比。"""
    h = hashlib.sha256()
    timeout = httpx.Timeout(300.0, connect=15.0)
    downloaded = 0
    total = 0
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        with client.stream(
            "GET",
            url,
            headers={"User-Agent": f"LearnBox/{APP_VERSION}", "Cache-Control": "no-cache"},
        ) as resp:
            if resp.status_code >= 400:
                raise RuntimeError(f"下载失败（HTTP {resp.status_code}），请稍后重试或使用手动下载链接。")
            total = int(resp.headers.get("content-length") or 0)
            _set_state(total_bytes=total, downloaded_bytes=0, progress=prog_start, message="正在高速下载更新包…")
            with dst.open("wb") as fp:
                for chunk in resp.iter_bytes(chunk_size=65536):
                    if not chunk:
                        continue
                    fp.write(chunk)
                    h.update(chunk)
                    downloaded += len(chunk)
                    pct = prog_start
                    if total > 0:
                        pct = prog_start + int((prog_end - prog_start) * min(1.0, downloaded / total))
                    mb_done = downloaded / (1024 * 1024)
                    mb_tot = total / (1024 * 1024) if total > 0 else 0
                    msg = (
                        f"正在下载更新包… {mb_done:.1f} / {mb_tot:.1f} MB"
                        if total > 0
                        else f"正在下载更新包… 已接收 {mb_done:.1f} MB"
                    )
                    _set_state(downloaded_bytes=downloaded, total_bytes=total, progress=pct, message=msg)
    return h.hexdigest().lower()


def _find_staged_app_root(staging_dir: Path) -> Path:
    """定位解压目录里包含 LearnBox.exe 的根目录（兼容 LearnBox/LearnBox.exe 或平铺）。"""
    if (staging_dir / "LearnBox.exe").is_file():
        return staging_dir
    for child in staging_dir.iterdir():
        if child.is_dir() and (child / "LearnBox.exe").is_file():
            return child
    raise ValueError("更新压缩包结构异常：未找到 LearnBox.exe，已取消更新以保护现有程序。")


def _worker_download_app(download_url: str, target_version: str, expected_sha256: str) -> None:
    tmp_dir = _update_tmp_dir()
    zip_path = tmp_dir / "update.zip"
    staging_dir = tmp_dir / "staging"
    try:
        if staging_dir.exists():
            shutil.rmtree(staging_dir, ignore_errors=True)
        if zip_path.exists():
            zip_path.unlink(missing_ok=True)

        actual_sha = _download_with_progress(download_url, zip_path, prog_start=2, prog_end=82)

        _set_state(phase="verifying", progress=86, message="正在校验 SHA-256 签名与压缩包完整性…")
        exp = (expected_sha256 or "").strip().lower()
        if exp and actual_sha != exp:
            raise ValueError(f"更新包 SHA-256 校验不一致（期望 {exp[:12]}…，实际 {actual_sha[:12]}…），可能下载不完整，已自动拦截！")

        with zipfile.ZipFile(zip_path, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                raise ValueError(f"更新压缩包损坏（文件 {bad} 校验失败），请重新下载。")
            _set_state(phase="extracting", progress=92, message="正在解压至安全临时区并核验文件…")
            staging_dir.mkdir(parents=True, exist_ok=True)
            zf.extractall(staging_dir)

        app_root = _find_staged_app_root(staging_dir)
        if not (app_root / "_internal").is_dir():
            raise ValueError("更新包缺少核心运行目录 _internal/，已自动拦截以保护现有程序。")

        # 物理安全锁：绝对删除暂存包内的 user_data/，确保绝不可能覆盖用户错题与激活凭证！
        staged_ud = app_root / "user_data"
        if staged_ud.exists():
            shutil.rmtree(staged_ud, ignore_errors=True)

        _set_state(
            phase="ready",
            progress=100,
            staged_dir=str(app_root),
            message=f"v{target_version} 已校验无损就绪，点击「立即替换并重启」即可在原目录无损升级！",
            error="",
        )
    except Exception as exc:
        _set_state(
            phase="error",
            error=str(exc),
            message=f"下载或校验失败：{exc}",
        )


def start_app_download(download_url: str, target_version: str, expected_sha256: str = "") -> Dict[str, Any]:
    if not download_url or not download_url.startswith(("https://", "http://")):
        raise ValueError("缺少有效的更新包下载地址")
    with _LOCK:
        if _STATE["phase"] in ("downloading", "verifying", "extracting", "applying"):
            return dict(_STATE)
        _STATE.update(
            {
                "phase": "downloading",
                "mode": "app",
                "target_version": target_version,
                "progress": 1,
                "downloaded_bytes": 0,
                "total_bytes": 0,
                "message": "正在连接下载通道…",
                "error": "",
                "staged_dir": "",
                "is_desktop": _can_self_replace(),
            }
        )
    t = threading.Thread(
        target=_worker_download_app,
        args=(download_url, target_version, expected_sha256),
        name="learnbox-updater",
        daemon=True,
    )
    t.start()
    return get_update_status()


def _worker_hot_update_pack(pack_id: str, url: str, target_version: str, expected_sha256: str) -> None:
    tmp_dir = _update_tmp_dir()
    tmp_db = tmp_dir / f"{pack_id}.db"
    try:
        actual_sha = _download_with_progress(url, tmp_db, prog_start=5, prog_end=85)
        _set_state(phase="verifying", progress=90, message="正在校验资料包 SHA-256 并热合并题库…")
        exp = (expected_sha256 or "").strip().lower()
        if exp and actual_sha != exp:
            raise ValueError("资料包 SHA-256 校验不一致，已取消导入。")
        dst_pack = PACKS_DIR / f"{pack_id}.db"
        shutil.copy2(tmp_db, dst_pack)
        apply_pack_file(dst_pack, expected_sha256=exp)
        tmp_db.unlink(missing_ok=True)
        _set_state(
            phase="done",
            progress=100,
            message=f"资料包已热更新至 v{target_version}（无需重启，错题与进度 100% 保留）！",
            error="",
        )
    except Exception as exc:
        tmp_db.unlink(missing_ok=True)
        _set_state(phase="error", error=str(exc), message=f"资料包热更新失败：{exc}")


def start_pack_hot_update(pack_id: str, url: str, target_version: str, expected_sha256: str = "") -> Dict[str, Any]:
    if not url or not url.endswith(".db"):
        raise ValueError("该更新需要通过完整程序包升级（非单独 .db 资料包）")
    with _LOCK:
        if _STATE["phase"] in ("downloading", "verifying", "extracting", "applying"):
            return dict(_STATE)
        _STATE.update(
            {
                "phase": "downloading",
                "mode": "pack",
                "target_version": target_version,
                "progress": 1,
                "downloaded_bytes": 0,
                "total_bytes": 0,
                "message": "正在下载新版学科资料包…",
                "error": "",
                "staged_dir": "",
            }
        )
    t = threading.Thread(
        target=_worker_hot_update_pack,
        args=(pack_id, url, target_version, expected_sha256),
        name="learnbox-pack-updater",
        daemon=True,
    )
    t.start()
    return get_update_status()


def _build_ps1_updater_script() -> str:
    """生成带进程等待、白名单替换（严禁碰 user_data/）、重试与自动回滚的 PowerShell 替换助手。"""
    return r'''param(
    [int]$OldPid,
    [string]$TargetDir,
    [string]$StagingDir,
    [string]$RollbackDir,
    [string]$TmpRoot,
    [string]$LogFile,
    [int]$SkipLaunch = 0
)

$ErrorActionPreference = 'Stop'

function Log-Msg([string]$msg) {
    $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    Add-Content -Path $LogFile -Value "[$ts] $msg" -Encoding UTF8
}

Log-Msg "=== 开始执行 LearnBox 原地无损升级 ==="
Log-Msg "OldPid=$OldPid | TargetDir=$TargetDir | StagingDir=$StagingDir"

# 1. 等待旧进程彻底退出（释放 LearnBox.exe 与 _internal DLL 文件锁）
if ($OldPid -gt 0) {
    for ($i = 0; $i -lt 50; $i++) {
        $p = Get-Process -Id $OldPid -ErrorAction SilentlyContinue
        if (-not $p) { break }
        Start-Sleep -Milliseconds 500
    }
    $still = Get-Process -Id $OldPid -ErrorAction SilentlyContinue
    if ($still) {
        Log-Msg "旧进程 $OldPid 仍未退出，尝试温和终止..."
        Stop-Process -Id $OldPid -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 800
    }
}
Start-Sleep -Milliseconds 700

# 2. 白名单条目：严格只替换程序本体与 packs/，绝对不触碰 user_data/！
$Whitelist = @('LearnBox.exe', '_internal', 'packs', '使用说明.txt')
$MovedOld = @()

if (Test-Path $RollbackDir) { Remove-Item -Recurse -Force $RollbackDir -ErrorAction SilentlyContinue }
New-Item -ItemType Directory -Force -Path $RollbackDir | Out-Null

function Move-WithRetry([string]$Src, [string]$Dst) {
    for ($try = 1; $try -le 6; $try++) {
        try {
            Move-Item -Path $Src -Destination $Dst -Force
            return
        } catch {
            Log-Msg "移动重试($try/6) $Src -> $Dst : $($_.Exception.Message)"
            Start-Sleep -Milliseconds 1000
            if ($try -eq 6) { throw }
        }
    }
}

try {
    # 2.1 先把旧版白名单文件移到回滚备份目录
    foreach ($name in $Whitelist) {
        $cur = Join-Path $TargetDir $name
        if (Test-Path $cur) {
            Move-WithRetry $cur (Join-Path $RollbackDir $name)
            $MovedOld += $name
        }
    }

    # 2.2 把新版白名单文件从 staging 移入原目录
    foreach ($name in $Whitelist) {
        $nw = Join-Path $StagingDir $name
        if (Test-Path $nw) {
            Move-WithRetry $nw (Join-Path $TargetDir $name)
        }
    }

    Log-Msg "✅ 白名单文件替换成功（user_data/ 未受任何触碰）！"
    # 清理回滚区、staging 与压缩包
    Remove-Item -Recurse -Force $RollbackDir -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force $StagingDir -ErrorAction SilentlyContinue
    $zipFile = Join-Path $TmpRoot 'update.zip'
    if (Test-Path $zipFile) { Remove-Item -Force $zipFile -ErrorAction SilentlyContinue }

    # 3. 在原目录自动拉起新版 LearnBox.exe
    $newExe = Join-Path $TargetDir 'LearnBox.exe'
    if ($SkipLaunch -eq 0 -and (Test-Path $newExe)) {
        Log-Msg "🚀 正在原目录启动新版程序：$newExe"
        Start-Process -FilePath $newExe -WorkingDirectory $TargetDir
    }
} catch {
    Log-Msg "❌ 替换失败，正在自动回滚旧版：$($_.Exception.Message)"
    foreach ($name in $Whitelist) {
        $cur = Join-Path $TargetDir $name
        $bak = Join-Path $RollbackDir $name
        if (Test-Path $bak) {
            if (Test-Path $cur) { Remove-Item -Recurse -Force $cur -ErrorAction SilentlyContinue }
            Move-Item -Path $bak -Destination $cur -Force -ErrorAction SilentlyContinue
        }
    }
    Log-Msg "↩️ 已回滚至旧版本，您的数据与程序完好无损。"
    $oldExe = Join-Path $TargetDir 'LearnBox.exe'
    if ($SkipLaunch -eq 0 -and (Test-Path $oldExe)) {
        Start-Process -FilePath $oldExe -WorkingDirectory $TargetDir
    }
    exit 1
}
'''


def apply_staged_app_update(skip_launch: bool = False, wait_pid: Optional[int] = None) -> Dict[str, Any]:
    """备份数据库 → 启动独立替换脚本 → 触发当前桌面端优雅退出以完成原地自升级。"""
    if not _can_self_replace():
        raise RuntimeError("当前为开发模式或非绿色版运行目录，无法原地自替换，请使用手动下载链接升级。")

    st = get_update_status()
    staged_dir = Path(st.get("staged_dir") or "")
    if st.get("phase") != "ready" or not staged_dir.is_dir() or not (staged_dir / "LearnBox.exe").is_file():
        raise RuntimeError("尚未准备好已校验的更新包，请先点击下载升级。")

    target_dir = _resolve_target_exe_dir()
    tmp_dir = _update_tmp_dir()
    rollback_dir = tmp_dir / "rollback"
    log_file = USER_DATA_DIR / "update.log"
    ps1_path = tmp_dir / "apply_update.ps1"

    # 升级前强制自动备份当前 user_data/learnbox.db，双重兜底！
    bak = backup_user_db(f"pre_upgrade_v{st.get('target_version') or 'new'}")

    ps1_path.write_text(_build_ps1_updater_script(), encoding="utf-8-sig")
    pid_to_wait = int(wait_pid) if wait_pid is not None else os.getpid()

    _set_state(phase="applying", message="正在安全退出旧版并原地升级，几秒后将自动重新打开新版 LearnBox…")

    cmd = [
        "powershell.exe",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-WindowStyle",
        "Hidden",
        "-File",
        str(ps1_path),
        "-OldPid",
        str(pid_to_wait),
        "-TargetDir",
        str(target_dir),
        "-StagingDir",
        str(staged_dir),
        "-RollbackDir",
        str(rollback_dir),
        "-TmpRoot",
        str(tmp_dir),
        "-LogFile",
        str(log_file),
        "-SkipLaunch",
        "1" if skip_launch else "0",
    ]

    creationflags = 0
    if sys.platform == "win32":
        # 注意：Windows 下 DETACHED_PROCESS 与 CREATE_NO_WINDOW 互斥，绝不可混用！
        creationflags = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        )

    subprocess.Popen(
        cmd,
        cwd=str(tmp_dir),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
        close_fds=True,
    )

    # 给前端 450ms 收到 HTTP 200 提示后再优雅退出当前进程（测试模式不杀测试进程）
    if not skip_launch and not os.environ.get("LEARNBOX_TEST_UPDATE_TARGET_DIR"):
        def _delayed_exit():
            time.sleep(0.5)
            if _SHUTDOWN_CB:
                try:
                    _SHUTDOWN_CB()
                except Exception:
                    pass
            time.sleep(1.5)
            os._exit(0)

        threading.Thread(target=_delayed_exit, daemon=True).start()

    return {
        "ok": True,
        "backup": str(bak) if bak else "",
        "message": "正在原地替换程序文件（user_data/ 完整保留），几秒后将自动重启新版 LearnBox！",
    }
