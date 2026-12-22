-- 学径 LearnBox 轻量授权服务端（Cloudflare D1 极简双表）
-- 商业规则：无账号体系 · 1 码最多绑 2 台设备 · 30 天未续期自动回收名额

CREATE TABLE IF NOT EXISTS licenses (
  code TEXT PRIMARY KEY,
  scopes_json TEXT NOT NULL DEFAULT '["sh-hujiao-8a"]',
  max_devices INTEGER NOT NULL DEFAULT 2,
  status TEXT NOT NULL DEFAULT 'active', -- 'active' | 'revoked'
  tier TEXT NOT NULL DEFAULT 'grade_full',
  note TEXT DEFAULT '',
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS device_bindings (
  code TEXT NOT NULL,
  device_id TEXT NOT NULL,
  app_version TEXT DEFAULT '',
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  PRIMARY KEY (code, device_id),
  FOREIGN KEY (code) REFERENCES licenses(code)
);

CREATE INDEX IF NOT EXISTS idx_bindings_last_seen ON device_bindings(code, last_seen);

-- 官网早鸟与 Mac/后续年级预约名单（支持邮箱/微信号，同联系方式+平台去重）
CREATE TABLE IF NOT EXISTS waitlist (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  contact TEXT NOT NULL,
  grade TEXT NOT NULL DEFAULT '8a',
  platform TEXT NOT NULL DEFAULT 'windows',
  source TEXT NOT NULL DEFAULT 'k12-site',
  note TEXT DEFAULT '',
  user_agent TEXT DEFAULT '',
  created_at TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_waitlist_contact_platform ON waitlist(contact, platform);
CREATE INDEX IF NOT EXISTS idx_waitlist_created_at ON waitlist(created_at);
