# 学径 LearnBox · `app.learnbox.cc` 云端多家庭口令托管版（方案 A）部署与口令管理指南

> 适用场景：朋友家里没有 Windows 电脑或不想开电脑，希望直接拿 **iPad / 安卓平板 / 手机浏览器** 打开 `https://app.learnbox.cc` 随时复习八上五科（语·数·英·物·化）。

---

## 一、安全与隔离保障

1. **家庭物理级完全隔离**：每个口令对应独立物理目录 `cloud_tenants/spaces/<space_id>/`（含独立 `learnbox.db`、独立 `uploads/`、独立 `cropped/`、独立 `.master.key` 与 `.device_id`），不同家庭彼此 100% 不可见。
2. **零私人数据泄露**：云端模式强制禁用 `_open_private_raw_db()` 与 `/api/media/source/*`，绝不会暴露开发者本机任何私人原卷库或孩子错题。
3. **口令登录墙 + 30 天免重登**：未登录拦截所有 `/api/*`（返回 HTTP 401）；输入一次口令种下 `HttpOnly + SameSite=Lax + Secure` 签名 Cookie（30 天有效），停用或重置口令后对方平板会话立即失效。
4. **全屏 PWA 体验**：平板 Safari / Chrome 点「添加到主屏幕」即可像原生 App 一样无地址栏全屏运行。

---

## 二、管理员日常口令管理（4 条常用命令）

在项目根目录 `D:\LearnBox-Web` 执行：

```powershell
# 1. 给朋友新开一个独立家庭空间（自动生成随机口令 + 可直接发微信的邀请文案）
.\.venv\Scripts\python.exe backend\tools\manage_spaces.py create --label "老王家八上" --student "小明"

# 2. 查看所有已开家庭空间（状态、错题数、磁盘占用、最近访问时间）
.\.venv\Scripts\python.exe backend\tools\manage_spaces.py list

# 3. 停用某个家庭口令（对方平板立即踢下线）
.\.venv\Scripts\python.exe backend\tools\manage_spaces.py revoke sp_xxxxxx

# 4. 重置某个家庭口令（旧设备需用新口令重登）
.\.venv\Scripts\python.exe backend\tools\manage_spaces.py reset-code sp_xxxxxx
```

---

## 三、两种上线 `https://app.learnbox.cc` 的方式

### 方式 1（最省钱最快 · 推荐）：跑在自己本地常开服务器上 + Cloudflare Tunnel

无需买公网云服务器、无需备案、无需配 SSL 证书，3 分钟上线：

1. **启动云端隔离服务（端口 `8088`）**：
   ```powershell
   powershell -ExecutionPolicy Bypass -File D:\LearnBox-Web\deploy\start_cloud_win.ps1
   ```
   *(会自动读取 `secrets/pack_keys.json` 解密 5 科公发包，绝不下发给前端)*
2. **在 Cloudflare Zero Trust → Networks → Tunnels 配置一条公网路由**：
   - Public Hostname：`app.learnbox.cc`
   - Service Type：`HTTP`
   - URL：`127.0.0.1:8088`
   - *(如果您本地服务器已经在跑 `cloudflared` 穿透本地 Qwen4 API，直接在同一条 Tunnel 里加一条 `app.learnbox.cc -> http://127.0.0.1:8088` 路由即可！)*

### 方式 2：部署在独立云主机（Docker Compose + Caddy 自动 HTTPS）

1. 将域名 `app.learnbox.cc` 的 DNS `A` 记录解析到云主机公网 IP；
2. 在服务器项目根目录创建 `.env`（填上 `LEARNBOX_PACK_KEY_SH8A` 和随机 `LEARNBOX_SESSION_SECRET`），并确认 `packs/pack_sh_8a_*.db` 5 个公发包已就位；
3. 启动容器：
   ```bash
   cd deploy
   docker compose up -d --build
   ```
4. 在容器内创建朋友口令：
   ```bash
   docker exec -it learnbox-cloud-app python backend/tools/manage_spaces.py create --label "老王家八上" --student "小明"
   ```
