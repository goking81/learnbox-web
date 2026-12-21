# 学径 LearnBox · 轻量授权服务端（Cloudflare Workers + D1）

极简无账号授权服务，使用 Cloudflare 免费额度即可稳定运行（每日 10 万次免费请求 + D1 免费数据库）。

## 核心机制
- **1 码 2 台电脑**：同 Wi-Fi 下手机/iPad 扫码直连不占电脑授权名额。
- **30 天纯离线**：联机激活或静默续期时用 Ed25519 私钥签发 30 天离线凭证 `LBX1.<payload>.<sig>`，客户端内置公钥离线验签。
- **零客服自动释放**：旧设备超过 30 天未联网续期，下一次新设备激活时自动清理僵尸记录并释放名额。

## 5 步上线到 `auth.learnbox.cc`

```bash
cd license_server
npx wrangler d1 create learnbox-licenses
# 把输出的 database_id 填进 wrangler.toml
npx wrangler d1 execute learnbox-licenses --remote --file=./schema.sql
npx wrangler secret put ED25519_PRIVATE_PEM   # 粘贴本地 secrets/ed25519_private.pem
npx wrangler secret put PACK_KEYS_JSON        # 粘贴本地 secrets/pack_keys.json（混合加密 0.3s 秒解密钥）
npx wrangler secret put ADMIN_TOKEN           # 自定义管理员口令
npx wrangler deploy
```

部署完成后，在 Cloudflare Workers → `learnbox-license-api` → Settings → Domains & Routes 绑定自定义域名 `auth.learnbox.cc` 即可自动 HTTPS。

## 批量生成激活码（用于小红书店铺 / 面包多自动发卡）
```bash
# 方式 1：本地离线生成 + D1 SQL 导入
python backend/tools/license_admin.py mint --prefix LBX8A --count 50 --scope sh-hujiao-8a

# 方式 2：调用已部署的 Worker 管理接口
curl -X POST https://auth.learnbox.cc/v1/admin/mint \
  -H "Authorization: Bearer <YOUR_ADMIN_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"prefix":"LBX8A","count":20,"scopes":["sh-hujiao-8a"],"max_devices":2}'
```
