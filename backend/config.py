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

APP_VERSION = "1.6.0"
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
    "LEARNBOX_MANIFEST_URL", "https://k12.learnbox.cc/manifest.json"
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

# 默认上海沪科版（五四学制）新教材八上物理超纲禁用词库
# 说明：2024 新教材八上严格为 5 章（测量/机械运动/声现象/光现象/运动和力），不含密度/压强/浮力/功功率/电学/高中力学；
# 其中「密度」支持家长在「家长与 API」按学校超前进度一键勾选放行。
DEFAULT_PHYSICS_FORBIDDEN_RULES = [
    "密度",
    "ρ=m/V",
    "压强",
    "帕斯卡",
    "连通器",
    "大气压",
    "浮力",
    "阿基米德",
    "杠杆",
    "滑轮",
    "机械效率",
    "做功",
    "功率",
    "动能",
    "势能",
    "比热容",
    "欧姆定律",
    "加速度",
    "F=ma",
    "牛顿第二定律",
    "正交分解",
    "1/u+1/v=1/f",
]

# 默认上海新教材（五四学制）八上化学超纲禁用词库
# 说明：2024 上海官方《8A化学教参》《一课一练》《新思路》均锁定八上为专题1~3（18大核心考点）；
# 其中「专题4 水的净化/电解水」默认拦截，同时支持家长在「家长与 API」按学校超前进度一键放行。
DEFAULT_CHEMISTRY_FORBIDDEN_RULES = [
    "电解水",
    "硬水和软水",
    "自来水厂净水",
    "明矾净水",
    "质量守恒定律",
    "化学方程式配平",
    "根据化学方程式计算",
    "相对分子质量",
    "化合价",
    "元素周期表",
    "原子结构示意图",
    "核外电子排布",
    "离子符号",
    "金刚石和石墨",
    "同素异形体",
    "置换反应",
    "复分解反应",
    "金属活动性顺序",
    "酸碱中和反应",
    "pH试纸",
    "溶解度曲线",
    "物质的量",
]

# 默认上海沪教新教材（五四学制）八上英语超纲禁用词库
# 说明：2024 沪教新教材八上 U1–U6 官方核心语法为五大基础时态 + 时间/让步/原因/条件状语从句 + 不定代词 + 动词不定式；
# 其中「现在完成时 / 宾语从句 / 被动语态」支持家长在「家长与 API」按学校超前进度一键勾选放行。
DEFAULT_ENGLISH_FORBIDDEN_RULES = [
    "现在完成时",
    "宾语从句",
    "被动语态",
    "过去完成时",
    "过去将来时",
    "现在完成进行时",
    "虚拟语气",
    "非限制性定语从句",
    "定语从句",
    "倒装句",
    "强调句",
    "独立主格",
    "分词作状语",
    "动名词复合结构",
]

# 默认上海统编五四新教材（2025 秋）八上语文超纲禁用词库
# 说明：2025 秋八上官方锁定 18 首古诗词 + 9 篇文言文 + 实用类/记叙文阅读 + 《红岩》/《红星照耀中国》+ 600 字记叙文；
# 其中「昆虫记」「桃花源记」「小石潭记」支持家长在「家长与 API」按校本拓展进度一键勾选放行。
DEFAULT_CHINESE_FORBIDDEN_RULES = [
    "昆虫记",
    "桃花源记",
    "小石潭记",
    "岳阳楼记",
    "醉翁亭记",
    "湖心亭看雪",
    "出师表",
    "曹刿论战",
    "鱼我所欲也",
    "卖炭翁",
    "水调歌头",
    "行路难",
    "钢铁是怎样炼成的",
    "水浒传",
    "儒林外史",
    "驳论文论证结构",
]

for _d in (USER_DATA_DIR, PACKS_DIR, UPLOAD_DIR, CROPPED_DIR, QIMG_CACHE_DIR, BACKUPS_DIR):
    _d.mkdir(parents=True, exist_ok=True)
