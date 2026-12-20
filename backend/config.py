# -*- coding: utf-8 -*-
"""应用配置：全部路径默认落于 D 盘新工程目录，对原 WorkBuddy 目录只读引用。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("LEARNBOX_DATA_DIR", str(BASE_DIR / "data")))
UPLOAD_DIR = DATA_DIR / "uploads"
CROPPED_DIR = DATA_DIR / "cropped"
QIMG_CACHE_DIR = DATA_DIR / "qimg_cache"
DB_PATH = Path(os.environ.get("LEARNBOX_DB_PATH", str(DATA_DIR / "learnbox.db")))
MASTER_KEY_FILE = DATA_DIR / ".master.key"

# 原 WorkBuddy 数据源（严格只读，绝不写回）
SOURCE_WORKBUDDY_DIR = Path(
    os.environ.get("LEARNBOX_SOURCE_DIR", r"D:\Workbuddy\2026-11-30-16-49-46")
)
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"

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

for _d in (DATA_DIR, UPLOAD_DIR, CROPPED_DIR, QIMG_CACHE_DIR):
    _d.mkdir(parents=True, exist_ok=True)
