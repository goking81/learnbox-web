<div align="center">

# 学径 · LearnBox K12 学习工作台

**学透考点、看懂压轴、消灭错题，在一个离线优先的家庭学习工作台里做完。**

专为中国中小学家庭打造的**自主学习整理软件 / 离线知识图谱与错题管理工具**（首发聚焦上海沪教版初中数学 6–9 年级，当前已完整上线八年级上 MVP）。

[![在线试玩](https://img.shields.io/badge/🌐_在线免下载试玩-k12.learnbox.cc-1f6f54?style=for-the-badge)](https://k12.learnbox.cc)
[![Vue 3](https://img.shields.io/badge/Frontend-Vue_3_+_Tailwind-42b883?style=for-the-badge&logo=vue.js&logoColor=white)](#技术架构)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI_+_SQLite-009688?style=for-the-badge&logo=fastapi&logoColor=white)](#技术架构)
[![BYOK](https://img.shields.io/badge/AI-BYOK_自备接口-2563eb?style=for-the-badge)](#自备-ai-接口byok与超纲护栏)

[在线交互试玩](https://k12.learnbox.cc) · [核心功能展示](#核心功能图文展示) · [技术架构](#技术架构) · [本地快速启动](#本地快速启动) · [路线图](#路线图)

</div>

---

## 🌐 在线免下载试玩官网

无需注册账号、无需安装环境，直接打开官网即可在浏览器里亲自体验**压轴题动态辅助线、知识点同屏对照演练与 3 题通关**：

👉 **产品官网与在线沙盒：[https://k12.learnbox.cc](https://k12.learnbox.cc)**

![学径 LearnBox 产品官网首屏](docs/screenshots/01-landing-hero.png)

---

## 为什么做学径 LearnBox？

辅导孩子做初中数学时，很多家长都踩过这四个坑：
1. **搜题软件总给超纲解法**：八年级刚学全等与勾股，拍搜动不动直接用“相似三角形 / 三角比 / 建系斜率”，孩子根本看不懂，写到卷子上还会被判扣分。
2. **几何压轴静态图看不懂**：把 4 条辅助线全叠在一张死图里，孩子看不出“第一步先画哪条线”。
3. **错题整理太重，坚持不了一周**：手机拍完要导到电脑、裁剪、手抄、再找同类型题巩固，家长累、孩子也不爱看。
4. **各种学习软件年年收会员费**：数据锁在云端，不续费就看不了自己的错题。

**学径 LearnBox 的解法**：**离线优先 + 严格教材不超纲护栏 + 分步动态图解 + 手机扫码直拍配同考法 3 题 + A4 空白卷打印 + BYOK 自备 AI 接口**。

---

## 核心功能图文展示

### 1. 🧭 复习总览与本学期知识地图
打开工作台，整学期章节进度、已复习考点与薄弱错题分布一目了然；左上角支持**多孩子档案一键切换**（如大宝八年级上 / 二宝三年级上），数据完全独立。

![学径工作台复习总览](docs/screenshots/02-workbench-overview.png)

### 2. 📐 压轴题 17 模型分步动态辅助线图解
将上海八上高频几何压轴归纳为 17 个核心模型（如手拉手旋转全等、一线三垂直、角平分线截长补短等）。点击 **「下一步（画辅助线）」**，辅助线与全等高亮逐层出现，全程锁定八上已学工具，**0 超纲**。

![压轴辅助线分步动态图解](docs/screenshots/03-geometry-sandbox.png)

### 3. 📖 全考点 8 块精讲 + 同屏对照例题演练
告别几 MB 的长网页来回翻找。左栏章节目录、中栏结构化 8 块精讲（**一句话讲透 · 核心公式 · 高频易错坑 · 答题逻辑顺序 · 学霸小抄**）、右栏同屏对照经典例题（答案默认折叠，刷错一键收入错题本）。

![知识点精讲与同屏例题演练](docs/screenshots/04-handbook-sandbox.png)

### 4. 🎯 手机扫码拍卷 + 同考法 3 题通关 + A4 护眼空白卷打印
- **同 Wi-Fi 手机扫码直拍**：告别导出照片放文件夹，手机拍完 3 秒自动同步到电脑大屏进入确认；
- **同考法 3 题检验闭环**：每道错题自动诊断「错在哪 / 为什么错 / 怎么改 / 八上步骤」，并匹配 3 道同考法检验题，**全部做对自动标记通关**；
- **一键打印 A4 空白重做卷**：自动隐藏原卷红笔与解析，留出充足草稿空白区，保护孩子视力。

![同考法3题通关与A4打印](docs/screenshots/05-mistake-print.png)

### 5. 🔑 自备大模型接口（BYOK）与教材超纲护栏
- **完全离线可用**：知识点精讲、压轴动图、题库刷题、手动错题与 A4 打印 **0 联网依赖、无需任何 API Key**；
- **灵活接入任意 OpenAI 兼容模型**：需要 AI 拍卷识错题时，可在「家长与 API」自由填入 **阿里云百炼（通义 VL）/ DeepSeek / 硅基流动 / 本地部署 Qwen** 等接口，支持一键自动拉取可用模型列表与连通性测试；
- **本机加密存储**：API Key 采用 **AES-256-GCM** 加密落盘，前端永不回显明文；
- **系统级超纲护栏**：支持按孩子年级自定义禁用词表（如 `坐标系 / 斜率 / sin / cos / tan / 相似 / 二次函数 / 圆`），AI 生成步骤后自动校验拦截。

---

## 技术架构

```mermaid
flowchart LR
  subgraph SITE["线上获客与试玩官网 · k12.learnbox.cc"]
    CF["Cloudflare Pages<br/>纯静态 Vue 3 + Tailwind（site/）"]
  end

  subgraph LOCAL["学径工作台本体（本地优先 / 可容器部署）"]
    FE["前端 SPA<br/>Vue 3 + Vite + Tailwind CSS"]
    BE["后端 API<br/>Python FastAPI + Pillow"]
    DB[("SQLite 数据库<br/>知识树 · 模型 · 题库 · 错题 · 打卡")]
    FS[("本地数据目录 data/<br/>上传原卷 · 裁剪图 · AES 密钥")]
  end

  AI["用户自备大模型 API（BYOK）<br/>通义 VL / DeepSeek / 本地 Qwen"]

  FE <--> BE
  BE <--> DB
  BE <--> FS
  BE -. 仅拍照识题时直连 .-> AI
```

### 仓库目录结构

```text
learnbox-web/
├─ site/                 # k12.learnbox.cc 纯静态产品官网与三大在线交互试玩沙盒
├─ frontend/             # 学径学习工作台前端（Vue 3 + Vite + Tailwind CSS）
├─ backend/              # FastAPI 后端（知识树、压轴模型、真题分页、错题本、BYOK、局域网扫码）
├─ deploy/               # Dockerfile + docker-compose.yml + Caddyfile（自动 HTTPS）
├─ docs/screenshots/     # README 图文展示素材
├─ start.ps1             # Windows 一键启动工作台（默认 8000 端口）
└─ start_site.ps1        # 本地预览官网静态构建产物（8001 端口）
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
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart httpx pillow cryptography

# 2) 构建工作台前端
cd frontend
npm install
npm run build
cd ..
```

### 2. 启动工作台

```powershell
# 仅本机安全访问（推荐在办公/公共网络使用）
.\.venv\Scripts\uvicorn.exe app:app --app-dir backend --host 127.0.0.1 --port 8000
```

打开浏览器访问 **http://127.0.0.1:8000**；进入右上角 **「⚙ API 设置」** 可配置自备大模型并测试连通性。

### 3. 本地开发或部署官网（`site/`）

```powershell
cd site
npm install
npm run dev      # 本地预览 http://127.0.0.1:5174
npm run build    # 构建纯静态产物到 site/dist/（可直接连接 Cloudflare Pages 自动部署）
```

---

## 路线图

- [x] **v0.9**：八上数学 41 考点精讲 + 17 压轴模型互动图解 + 错题同考法检验闭环 + BYOK 加密配置 + A4 空白卷打印
- [x] **v1.0-rc1**：上线 [k12.learnbox.cc](https://k12.learnbox.cc) 合规交互试玩官网（Cloudflare Pages 自动 CI/CD）
- [ ] **v1.0 正式版**：200–300 道上海八上原创重构母题库 + Windows 双击即用桌面端（`pywebview`）+ 三层物理分离（`app/` + `packs/` + `user_data/`）资料包热更新
- [ ] **v1.x 持续扩展**：上海初中数学全学段（六上～九下共 8 学期）→ 物理 / 英语 / 化学及小学学段扩展

---

## 隐私与合规声明

- 本仓库为纯源码工程，**不包含**任何第三方教辅解析截图、原卷扫描文件、数据库或个人 API 密钥。
- 运行时所有学生错题照片、做题记录与加密后的 API 密钥均严格保存在用户本地 `data/` 目录（已加入 `.gitignore`）。
- 产品定位为**家庭自主学习整理工具**，鼓励孩子自主复习知识图谱与复盘错题。
