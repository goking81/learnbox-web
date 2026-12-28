-- 学径 LearnBox 轻量授权服务端（Cloudflare D1 极简双表）
-- 商业规则：无账号体系 · 1 码最多绑 2 台设备 · 30 天未续期自动回收名额

CREATE TABLE IF NOT EXISTS licenses (
  code TEXT PRIMARY KEY,
  scopes_json TEXT NOT NULL DEFAULT '["sh-hujiao-8a"]',
  max_devices INTEGER NOT NULL DEFAULT 2,
  status TEXT NOT NULL DEFAULT 'active', -- 'active' | 'revoked'
  tier TEXT NOT NULL DEFAULT 'grade_full',
  promo_unlimited INTEGER NOT NULL DEFAULT 0, -- 1 = 种子内测无限免配置识卷（不限累计50页/每日20页/全站池上限）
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

-- 推广期官方免配置拍照识卷配额（全站 2000 页天花板 + 单设备未激活累计 10 页 / 已激活累计 50 页 + 每日上限 20 页）
CREATE TABLE IF NOT EXISTS promo_global_quota (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  used_pages INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);
INSERT OR IGNORE INTO promo_global_quota (id, used_pages, updated_at) VALUES (1, 0, '2026-01-01T00:00:00Z');

CREATE TABLE IF NOT EXISTS promo_device_usage (
  device_id TEXT PRIMARY KEY,
  used_pages INTEGER NOT NULL DEFAULT 0,
  last_day_bucket TEXT NOT NULL DEFAULT '',
  day_count INTEGER NOT NULL DEFAULT 0,
  last_minute_bucket TEXT NOT NULL DEFAULT '',
  minute_count INTEGER NOT NULL DEFAULT 0,
  last_used_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_promo_device_last_used ON promo_device_usage(last_used_at);

-- 客户端安装包下载打点日志（脱敏 IP 哈希 + 城市 + 版本，用于实时统计真实下载人数与地区分布）
CREATE TABLE IF NOT EXISTS download_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  version TEXT NOT NULL,
  source TEXT DEFAULT '',
  ip_hash TEXT DEFAULT '',
  country TEXT DEFAULT '',
  city TEXT DEFAULT '',
  user_agent TEXT DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_download_events_created_at ON download_events(created_at);
CREATE INDEX IF NOT EXISTS idx_download_events_ip_hash ON download_events(ip_hash);
