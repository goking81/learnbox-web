# 学径 LearnBox · Web 学习工作台（MVP）

独立建在 `D:\LearnBox-Web`，对原 WorkBuddy 目录 `D:\Workbuddy\2026-11-30-16-49-46` 严格只读，不产生任何修改。

## 1. 本地一键启动（Windows）

```powershell
powershell -ExecutionPolicy Bypass -File D:\LearnBox-Web\start.ps1
```

启动后浏览器打开：**http://127.0.0.1:8000**

## 2. 配置你家本地的 Qwen 4.0（或任意 OpenAI 兼容 API）

1. 打开页面左侧或右上角 **「⚙ 家长与 API」**。
2. 填入你的 **API Base URL**（例如 `http://127.0.0.1:xxxx/v1` 或家里服务器的局域网地址）、**API Key**（若本地免鉴权可留空或填 `sk-local`）、**识图模型名**、**文本模型名**。
3. 点 **「保存配置」** → 点 **「测试识图模型连通性」** 验证通路。
4. 之后在左侧点 **「📷 拍照 / 传卷录错题」** 即可直接上传试卷照片，由你的 Qwen 自动识错题、判考点、写八上步骤并配 3 道同考法真题。

## 3. 部署到云服务器（子域名 `k12.learnbox.cc`）

1. 在 `learnbox.cc` 的 DNS 解析里添加一条 `A` 记录：`k12` → 指向你的云服务器公网 IP。
2. 将 `D:\LearnBox-Web` 上传到服务器，同时把题图资产目录只读挂到服务器（例如 `/srv/learnbox_assets`）。
3. 在 `deploy/` 目录下执行：

```bash
LEARNBOX_MASTER_KEY="换成你的随机强密钥" SOURCE_ASSETS_DIR="/srv/learnbox_assets" docker compose up -d --build
```

Caddy 会自动为 `https://k12.learnbox.cc` 签发并续期 HTTPS 证书，手机外网打开即可直接调用后置摄像头拍试卷。

## 4. 重新从原 WorkBuddy 目录同步数据（只读）

```powershell
D:\LearnBox-Web\.venv\Scripts\python.exe D:\LearnBox-Web\backend\migrate_from_workbuddy.py
```
