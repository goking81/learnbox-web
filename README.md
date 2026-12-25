<div align="center">

# 学径 · LearnBox K12 离线学习工作台

**不刷题海。拆解一道真题，填补一个盲点。**

专为中国中小学家庭打造的**自主学习整理软件 / 离线知识图谱与错题管理工具**  
（首发聚焦上海新教材沪教版初中数学，当前已完整上线 **八年级上数学 `v1.5.0`**）

[![在线体验](https://img.shields.io/badge/🌐_免下载在线体验-k12.learnbox.cc-1f6f54?style=for-the-badge)](https://k12.learnbox.cc)
[![Latest Release](https://img.shields.io/badge/Windows_绿色版-v1.5.0_(31MB)-1d4ed8?style=for-the-badge)](https://github.com/goking81/learnbox-web/releases/latest)
[![Vue 3](https://img.shields.io/badge/Frontend-Vue_3_+_Tailwind-42b883?style=for-the-badge&logo=vue.js&logoColor=white)](#技术架构)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI_+_SQLite-009688?style=for-the-badge&logo=fastapi&logoColor=white)](#技术架构)
[![BYOK](https://img.shields.io/badge/AI-BYOK_自备接口-b45309?style=for-the-badge)](#自备-ai-接口byok与超纲护栏)

[免下载在线体验](https://k12.learnbox.cc) · [核心功能展示](#核心功能展示) · [技术架构](#技术架构) · [本地快速启动](#本地快速启动) · [路线图](#路线图)

</div>

---

## 🌐 免下载在线体验 & 绿色桌面版

无需注册账号、无需安装环境，手机与电脑浏览器打开官网即可直接上手体验核心必考模块、五步剥洋葱拆题与可拖动几何实验：

- **产品官网与在线体验工作台**：[https://k12.learnbox.cc](https://k12.learnbox.cc)
- **Windows 64 位绿色便携版（`v1.5.0`，约 31 MB）**：解压双击 `LearnBox.exe` 即用，免安装免配环境，所有数据仅存本地 `user_data/`

![学径 LearnBox 产品官网首屏](docs/screenshots/01-landing-hero.png)

---

## 为什么做学径 LearnBox？

辅导孩子做初中数学时，很多家长都踩过这四个坑：
1. **搜题软件只甩答案，还爱超纲炫技**：八年级刚学全等三角形与勾股定理，拍搜动不动用“相似三角形 / 三角比 / 建系斜率”，孩子看不懂，写到考卷上还会被判扣分。
2. **几何压轴静态图看不懂**：把 4 条辅助线全叠在一张死图里，孩子看不出“第一条辅助线是怎么想出来的”。
3. **错题本太重，坚持不了一周**：手机拍完要导电脑、裁剪、手抄；一翻开就能看见红叉和答案，孩子扫两眼“假会”，考前根本不真做。
4. **学习机昂贵、App 年年收会员费**：数据锁在别人云端，不续费就看不到自家错题，孩子对着联网平板还容易分心。

**学径 LearnBox 的解法**：**离线优先 + 同步零超纲护栏 + 五步剥洋葱思维流 + 可拖动 SVG 微实验 + 手机扫码拍卷 3 题通关 + A4 空白重做卷 + BYOK 自备 AI 接口**。

---

## 核心功能展示

### 1. 🧭 复习总览 · 考前 30 天每日 20 分钟清单 & 家长周报长图
- **智能每日 20 分钟清单**：按薄弱考点与未通关错题自动编排每日 3 项精准任务（1 个薄弱考点精讲 + 2 道未通关错题/模型），支持自定义期末考试倒计时、逐项打卡与直达学习；
- **家长每周学习复盘长图**：纯本地离线 Canvas 一键导出 2 倍超清脱敏 PNG 周报卡（支持自定义昵称，不含学校与隐私信息）；
- **多孩独立档案**：支持双孩/多孩一键切换（如大宝八年级上 / 二宝三年级上），数据完全隔离。

![学径工作台复习总览](docs/screenshots/02-workbench-overview.png)

### 2. 📐 五步剥洋葱 + 16 大压轴模型可拖动 SVG 微实验
- 紧扣上海新教材八上第 19~22 章，提炼 **16 大高频压轴模型（48 道全对板带图题，31 幅精确坐标 SVG）**，全程 **0 相似 / 0 三角比 / 0 坐标系函数**；
- **「五步剥洋葱」解题思维流**：`看题目标条件 ①②③ → 条件生条件联动辅助线 → 点击知识点徽章原地弹出图文速查 → 破题关键与易错坑 → 学霸大白话 Tips`；
- **纯离线可拖动动点实验**：将军饮马最短路径（三点共线磁吸变绿锁死 `10.00`）、等腰直角三角形 90° 旋转、矩形 `0°→180°` 翻折、基本轨迹留痕，鼠标与手机触屏通用。

![压轴辅助线分步动态图解](docs/screenshots/03-geometry-sandbox.png)

### 3. 📖 35 个新教材全册核心考点 8 块精讲（68 套考频排行）+ 138 道五步剥洋葱重构母题
- 严格按上海新教材 **第 19 → 20 → 21 → 22 章** 正序编排 **35/35 核心考点（0 空白考点）**，支持一键切换「按教材章 / 按 68 套期末卷考频排行（`🔥必考 / ⭐高频` 直观分层）」；
- 每个考点均配备结构化 **8 块实战精讲**（一句话讲透 · 核心考法 · 公式速记 · 孩子最常踩的坑 · 答题逻辑顺序 · 学霸小抄 · 真题题型模拟）；
- 全部 **138 道重构母题**（全 35 考点均 ≥ 3 题，高频考点 5~6 种细分考法，0 雷同、0 超纲）配 4 维精准同考法匹配，全站采用**印刷级完整根号（带顶横线）与上下竖分数**渲染。

![知识点精讲与同屏例题演练](docs/screenshots/04-handbook-sandbox.png)

### 4. 🎯 同 Wi-Fi 手机扫码拍卷 + 同考法 3 题通关 + A4 空白重做卷
- **手机扫码直传本机**：手机与电脑连同一 Wi-Fi，扫二维码直接拍整页试卷（单次最多 6 页，支持单页独立重试与印刷级公式预览），照片绝不经过任何第三方云；
- **四色错因诊断 + 同考法 3 题通关**：自动拆出「错在哪 / 为什么错 / 怎么改 / 解题步骤」，匹配 3 道同考法检验题，**3 题全部做对才自动标为已通关**；
- **一键打印 A4 护眼空白重做卷**：自动隐藏原卷红笔与解析、留足草稿区，并附家长自留的完整步骤参考答案页。

![同考法3题通关与A4打印](docs/screenshots/05-mistake-print.png)

### 5. 🔑 自备大模型接口（BYOK）、本地备份与双轨无损热更新
- **完全离线可用**：考点精讲、压轴可拖动动图、母题演练、手动错题与 A4 打印 **0 联网依赖、无需任何 API Key**；
- **BYOK 零抽成 + 内置 2 分钟保姆图文教程**：支持 **阿里云百炼（通义千问 VL）/ 硅基流动 / DeepSeek / 本地 Ollama & vLLM**，API Key 本地 **AES-256-GCM** 加密存储，前端永不回显明文；
- **系统级超纲护栏**：可按孩子年级自定义超纲禁用词表，AI 生成解题步骤后自动检测拦截；
- **一键备份与双轨自动升级**：支持导出 `.zip` 全量学习备份无损换机恢复；内置双轨自动更新引擎（题库秒级热合并 + 程序本体 SHA-256 校验白名单原目录升级重启，物理隔离绝不触碰 `user_data/`）。

---

## 技术架构

```mermaid
flowchart LR
  subgraph SITE["官网与免下载在线体验 · k12.learnbox.cc"]
    CF["Cloudflare Pages<br/>纯静态 Vue 3 + Tailwind（site/）"]
  end

  subgraph EDGE["边缘短码授权与早鸟服务 · auth.learnbox.cc"]
    WK["Cloudflare Workers + D1<br/>Ed25519 离线签发 · 下载加速 · 早鸟预约"]
  end

  subgraph LOCAL["学径桌面工作台本体（Windows 绿色便携版 / 本地优先）"]
    SHELL["pywebview 原生桌面壳（Edge WebView2）"]
    FE["前端 SPA<br/>Vue 3 + Vite + Tailwind CSS"]
    BE["后端 API<br/>Python FastAPI + Pillow + SymPy"]
    DB[("三层隔离数据目录<br/>_internal/ · packs/*.db · user_data/")]
  end

  AI["家长自备大模型 API（BYOK）<br/>阿里云百炼 / 硅基流动 / 本地 Qwen"]

  SHELL --> FE
  FE <--> BE
  BE <--> DB
  BE -. 仅激活/检查更新时 .-> WK
  BE -. 仅拍照识题时直连 .-> AI
```

### 仓库目录结构

```text
learnbox-web/
├─ site/                 # k12.learnbox.cc 官网与免下载在线体验工作台（含完整手机端 375px 适配）
├─ frontend/             # 学径桌面工作台前端（Vue 3 + Vite + Tailwind CSS）
├─ backend/              # FastAPI 后端（知识图谱、压轴模型、错题本、BYOK、每日清单、周报、备份、自升级）
│  └─ tools/             # SymPy 母题生成验算、AES-256 混合加密打包、Ed25519 授权与运营 CLI
├─ desktop/              # Windows 原生桌面壳入口（pywebview）与一键绿色版打包脚本（build_win.ps1）
├─ license_server/       # Cloudflare Workers + D1 轻量授权、下载代理与早鸟登记接口
├─ deploy/               # Docker Compose + Caddy 自托管配置
└─ docs/screenshots/     # README 图文展示素材
```

---

## 本地快速启动

### 环境要求
- Python 3.11+（支持 3.14）
- Node.js 20+

### 1. 安装依赖并构建前端

```powershell
# 1) 后端虚拟环境与依赖
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart httpx pillow cryptography sympy

# 2) 构建工作台前端
cd frontend
npm install
npm run build
cd ..
```

### 2. 启动本地工作台

```powershell
# 仅本机安全访问（推荐在办公/公共网络使用）
.\.venv\Scripts\uvicorn.exe app:app --app-dir backend --host 127.0.0.1 --port 8000
```

打开浏览器访问 **http://127.0.0.1:8000**；进入左侧 **「⚙ 家长与 API」** 可按 2 分钟图文指引配置自备大模型并测试连通性。

### 3. 本地开发或部署官网（`site/`）

```powershell
cd site
npm install
npm run dev      # 本地预览 http://127.0.0.1:5174
npm run build    # 构建纯静态产物到 site/dist/（连接 Cloudflare Pages 自动部署）
```

---

## 路线图

- [x] **v1.0**：上线 [k12.learnbox.cc](https://k12.learnbox.cc) 官网与免下载在线体验工作台、Windows 原生绿色便携版（`pywebview` + 三层隔离目录）、Ed25519 30 天离线授权与 AES-256 混合加密资料包
- [x] **v1.1**：对齐上海新教材八上 19~22 章（**35/35 核心考点全覆盖、16 大压轴模型 48 题、44 道 SymPy 验算五步剥洋葱母题**）、可拖动 SVG 几何实验室、全站印刷级根号与竖分数、BYOK 识卷 6 页限额与逐页独立重试
- [x] **v1.2**：内置**绿色便携版双轨自动升级引擎**（SHA-256 校验 + 白名单原地无损替换重启，绝不触碰 `user_data/`）
- [x] **v1.3**：官网全量手机端适配 + 三态设备识别（手机拦截/Mac 预约/Win 放行图）+ D1 早鸟真表单；桌面端新增**考前 30 天每日 20 分钟清单、家长周报 2x 超清 PNG 长图、本地数据一键备份/换机恢复（`.zip`）、2 分钟保姆 API 教程与左上角常驻版本号**
- [x] **v1.4（当前 `v1.4.0`）**：新增**期末真卷手绘红绿热力地图首屏直出**（直连真实错题库，0 错题新用户自动呈现纯命题规律批注）、**内测免配置拍照识卷通道 + 4 层标尺切图/拖框重裁/编辑删除**、**全站微暖真卷扫描质感 + 按需剥洋葱条件标色**，以及「复习地图 ↔ 知识点精讲 ↔ 错题攻克」定向跳转联动
- [ ] **v1.5 规划**：上海沪教版**八年级下数学**加密内容包（一次函数 / 代数方程 / 四边形可拖动动图）+ 根据早鸟预约需求发布 **macOS 原生公证版（`.dmg`）**
- [ ] **v2.x 扩展**：上海初中数学六~九年级全覆盖 → 横向拓展八年级物理（光路/受力交互动图）与小学阶段

---

## 隐私与合规声明

- 本仓库为纯源码工程，**不包含**任何第三方教辅解析截图、原卷扫描文件、私钥、数据库或个人 API 密钥。
- 运行时所有学生错题照片、做题记录、每日打卡与加密后的 API 密钥均严格保存在用户本地 `user_data/`（或开发态 `data/`）目录，绝不上传至学径服务器。
- 产品定位为**家庭自主学习整理软件 / 离线知识图谱与错题管理工具**，严守教材进度不超纲，帮助孩子自主补漏与高效复盘。
