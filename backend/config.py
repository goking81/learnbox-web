# -*- coding: utf-8 -*-
"""应用配置：支持三层目录分离（程序本体 / 学科资料包 packs / 用户数据 user_data）。

- 桌面打包态（PyInstaller frozen）：
    APP_DIR       = sys._MEIPASS（只读程序与前端静态资源）
    EXE_DIR       = 可执行文件所在目录（绿色便携目录）
    PACKS_DIR     = EXE_DIR / "packs"（学科资料包，可热更）
    USER_DATA_DIR = EXE_DIR / "user_data"（错题/进度/加密 API Key/激活凭证，升级绝不覆盖）
- 本地开发态：
    兼容 D:\\LearnBox-Web\\data，对原 WorkBuddy 目录严格只读。
"""
import os
import sys
from pathlib import Path

APP_VERSION = "1.0.0"
IS_FROZEN = bool(getattr(sys, "frozen", False))

if IS_FROZEN:
    APP_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    EXE_DIR = Path(sys.executable).resolve().parent
    DEFAULT_DATA_DIR = EXE_DIR / "user_data"
    DEFAULT_PACKS_DIR = EXE_DIR / "packs"
else:
    APP_DIR = Path(__file__).resolve().parent.parent
    EXE_DIR = APP_DIR
    DEFAULT_DATA_DIR = APP_DIR / "data"
    DEFAULT_PACKS_DIR = APP_DIR / "packs"

BASE_DIR = APP_DIR
DATA_DIR = Path(os.environ.get("LEARNBOX_DATA_DIR", str(DEFAULT_DATA_DIR)))
USER_DATA_DIR = DATA_DIR
PACKS_DIR = Path(os.environ.get("LEARNBOX_PACKS_DIR", str(DEFAULT_PACKS_DIR)))

UPLOAD_DIR = USER_DATA_DIR / "uploads"
CROPPED_DIR = USER_DATA_DIR / "cropped"
QIMG_CACHE_DIR = USER_DATA_DIR / "qimg_cache"
BACKUPS_DIR = USER_DATA_DIR / "backups"

DB_PATH = Path(os.environ.get("LEARNBOX_DB_PATH", str(USER_DATA_DIR / "learnbox.db")))
MASTER_KEY_FILE = USER_DATA_DIR / ".master.key"
LICENSE_FILE = USER_DATA_DIR / "license.json"
DEVICE_ID_FILE = USER_DATA_DIR / ".device_id"
CLOCK_STATE_FILE = USER_DATA_DIR / ".clock_state"
PACK_STATE_FILE = USER_DATA_DIR / "pack_state.json"

# 轻量授权服务端与资料包更新清单地址（支持环境变量覆盖；离线时静默降级）
LICENSE_SERVER_URL = os.environ.get("LEARNBOX_LICENSE_URL", "https://auth.learnbox.cc").rstrip("/")
UPDATE_MANIFEST_URL = os.environ.get(
    "LEARNBOX_MANIFEST_URL", "https://download.learnbox.cc/manifest.json"
).strip()

# 原 WorkBuddy 数据源（仅本地开发自用只读，打包桌面版不依赖）
SOURCE_WORKBUDDY_DIR = Path(
    os.environ.get("LEARNBOX_SOURCE_DIR", r"D:\Workbuddy\2026-11-30-16-49-46")
)
FRONTEND_DIST_DIR = Path(
    os.environ.get("LEARNBOX_FRONTEND_DIR", str(APP_DIR / "frontend" / "dist"))
)

# 默认上海八上数学超纲禁用词库（可在家长中心按孩子/学期自定义）
DEFAULT_FORBIDDEN_RULES = [
    "坐标系",
    "斜率",
    "两点距离公式",
    "向量",
    "sin",
    "cos",
    "tan",
    "三角比",
    "三角函数",
    "余弦定理",
    "正弦定理",
    "相似三角形",
    "相似比",
    "四点共圆",
    "圆周角",
    "切线长",
    "二次函数",
    "抛物线",
]

for _d in (USER_DATA_DIR, PACKS_DIR, UPLOAD_DIR, CROPPED_DIR, QIMG_CACHE_DIR, BACKUPS_DIR):
    _d.mkdir(parents=True, exist_ok=True)
