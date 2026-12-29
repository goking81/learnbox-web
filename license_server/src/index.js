/**
 * 学径 LearnBox · 轻量授权服务端（Cloudflare Workers + D1 + 原生 Web Crypto Ed25519）
 *
 * 零账号体系、零第三方依赖、免费额度即可承载数万家长：
 * - POST /v1/activate              校验激活码 → 自动回收超 30 天未续期设备 → 校验 ≤ 2 台 → 签发 30 天 Ed25519 离线凭证
 * - POST /v1/renew                 客户端静默续签下一个 30 天离线窗口
 * - POST /v1/admin/mint            批量生成激活码（需 Authorization: Bearer <ADMIN_TOKEN>）
 * - GET  /download/LearnBox-win64.zip  国内高速直连下载通道（Cloudflare 边缘节点流式代理最新桌面绿色版，无需直连 GitHub）
 * - GET  /health                   健康检查
 */

const OFFLINE_DAYS = 30
const ALPHABET = '23456789ABCDEFGHJKMNPQRSTUVWXYZ'
const GITHUB_OWNER = 'goking81'
const GITHUB_REPO = 'learnbox-web'
const MANIFEST_URL = 'https://k12.learnbox.cc/manifest.json'
const FALLBACK_VERSION = '1.6.3'
const DEFAULT_PUBLIC_KEY_B64 = 'qTb8o6wIzzAowV51U+XkJO0WNFifXT5oXU/yxSl03GU='

function jsonResp(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-LearnBox-Token',
    },
  })
}

function b64uEncode(bytes) {
  let bin = ''
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i])
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
}

function pemToPkcs8Bytes(pem) {
  const clean = pem.replace(/-----[^-]+-----/g, '').replace(/\s+/g, '')
  const bin = atob(clean)
  const out = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i)
  return out
}

function sortDeep(val) {
  if (Array.isArray(val)) return val.map(sortDeep)
  if (val && typeof val === 'object') {
    const out = {}
    for (const k of Object.keys(val).sort()) out[k] = sortDeep(val[k])
    return out
  }
  return val
}

function canonicalJson(obj) {
  return JSON.stringify(sortDeep(obj))
}

async function signLicensePayload(privatePem, payload) {
  const keyBytes = pemToPkcs8Bytes(privatePem)
  const key = await crypto.subtle.importKey('pkcs8', keyBytes, { name: 'Ed25519' }, false, ['sign'])
  const raw = new TextEncoder().encode(canonicalJson(payload))
  const sigBuf = await crypto.subtle.sign({ name: 'Ed25519' }, key, raw)
  return `LBX1.${b64uEncode(raw)}.${b64uEncode(new Uint8Array(sigBuf))}`
}

function randGroup(n = 4) {
  const buf = new Uint8Array(n)
  crypto.getRandomValues(buf)
  let s = ''
  for (let i = 0; i < n; i++) s += ALPHABET[buf[i] % ALPHABET.length]
  return s
}

function normalizeLicenseCode(raw) {
  // 全角转半角 + 去空格/零宽字符 + 大写 + 统一连字符
  let s = String(raw || '').replace(/[\uFF01-\uFF5E]/g, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0))
  s = s.replace(/\u3000/g, ' ').trim().toUpperCase()
  s = s.replace(/[\s\u200B\uFEFF]+/g, '')
  s = s.replace(/[—–－−﹣_]/g, '-').replace(/-{2,}/g, '-').replace(/^-+|-+$/g, '')
  // 兼容家长漏写连字符的 17 位标准码（如 lbx8ahxnttkqznl3g -> LBX8A-HXNT-TKQZ-NL3G）
  if (!s.includes('-') && /^LBX[0-9A-Z]{2}[0-9A-Z]{12}$/.test(s)) {
    s = `${s.slice(0, 5)}-${s.slice(5, 9)}-${s.slice(9, 13)}-${s.slice(13, 17)}`
  }
  return s
}

async function handleActivateOrRenew(request, env, isRenew = false) {
  const body = await request.json().catch(() => ({}))
  const code = normalizeLicenseCode(body.code)
  const deviceId = String(body.device_id || '').trim()
  const appVersion = String(body.app_version || '').trim()

  if (!code || !deviceId) {
    return jsonResp({ error: '缺少激活码或设备标识' }, 400)
  }

  const lic = await env.DB.prepare('SELECT * FROM licenses WHERE code = ?').bind(code).first()
  if (!lic) {
    return jsonResp({ error: '激活码不存在，请核对字母与数字是否输入有误（不区分大小写，已自动忽略空格与横杠差异）' }, 404)
  }
  if (lic.status !== 'active') {
    return jsonResp({ error: '该激活码已被停用或退款作废' }, 403)
  }

  const now = new Date()
  const nowIso = now.toISOString().replace(/\.\d{3}Z$/, 'Z')
  const cutoffIso = new Date(now.getTime() - OFFLINE_DAYS * 86400 * 1000).toISOString().replace(/\.\d{3}Z$/, 'Z')

  // 1. 自动清理超过 30 天未联网续期的旧设备，零客服自动释放名额
  await env.DB.prepare('DELETE FROM device_bindings WHERE code = ? AND last_seen < ?')
    .bind(code, cutoffIso)
    .run()

  // 2. 查询当前有效绑定设备
  const existing = await env.DB.prepare('SELECT device_id FROM device_bindings WHERE code = ?')
    .bind(code)
    .all()
  const boundIds = (existing.results || []).map((r) => r.device_id)
  const alreadyBound = boundIds.includes(deviceId)

  if (!alreadyBound) {
    if (isRenew) {
      return jsonResp({ error: '当前设备未绑定该激活码，请重新输入激活码激活' }, 403)
    }
    if (boundIds.length >= (lic.max_devices || 2)) {
      return jsonResp(
        {
          error: `该激活码已达到上限（最多同时绑定 ${lic.max_devices || 2} 台电脑）。若您已更换电脑，旧设备停止使用 30 天后将自动释放名额；家里手机/iPad 扫码直连不占用电脑名额。`,
        },
        403,
      )
    }
    await env.DB.prepare(
      'INSERT INTO device_bindings (code, device_id, app_version, first_seen, last_seen) VALUES (?, ?, ?, ?, ?)',
    )
      .bind(code, deviceId, appVersion, nowIso, nowIso)
      .run()
  } else {
    await env.DB.prepare('UPDATE device_bindings SET last_seen = ?, app_version = ? WHERE code = ? AND device_id = ?')
      .bind(nowIso, appVersion, code, deviceId)
      .run()
  }

  // 3. 签发 30 天 Ed25519 离线凭证
  const offlineUntil = new Date(now.getTime() + OFFLINE_DAYS * 86400 * 1000).toISOString().replace(/\.\d{3}Z$/, 'Z')
  let scopes = ['sh-hujiao-8a']
  try {
    scopes = JSON.parse(lic.scopes_json || '["sh-hujiao-8a"]')
  } catch {}

  const payload = {
    v: 1,
    code,
    tier: lic.tier || 'grade_full',
    scopes,
    device_id: deviceId,
    max_devices: lic.max_devices || 2,
    issued_at: nowIso,
    offline_until: offlineUntil,
  }
  // 混合防破解：仅对已验证激活码下发其已购学段的 AES-256 资料包解密密钥（0.3 秒本地秒解）
  if (env.PACK_KEYS_JSON) {
    try {
      const allPackKeys = JSON.parse(env.PACK_KEYS_JSON)
      const grantedKeys = {}
      for (const sc of scopes) {
        if (allPackKeys[sc]) grantedKeys[sc] = allPackKeys[sc]
      }
      if (Object.keys(grantedKeys).length > 0) {
        payload.pack_keys = grantedKeys
      }
    } catch {}
  }
  const token = await signLicensePayload(env.ED25519_PRIVATE_PEM, payload)
  return jsonResp({
    ok: true,
    token,
    offline_until: offlineUntil,
    devices_used: alreadyBound ? boundIds.length : boundIds.length + 1,
    max_devices: lic.max_devices || 2,
  })
}

async function handleAdminMint(request, env) {
  const auth = request.headers.get('Authorization') || ''
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) {
    return jsonResp({ error: 'Unauthorized' }, 401)
  }
  const body = await request.json().catch(() => ({}))
  const prefix = String(body.prefix || 'LBX8A').toUpperCase()
  const count = Math.min(200, Math.max(1, parseInt(body.count || 10, 10)))
  const scopes = Array.isArray(body.scopes) && body.scopes.length ? body.scopes : ['sh-hujiao-8a']
  const maxDevices = Math.min(5, Math.max(1, parseInt(body.max_devices || 2, 10)))
  const note = String(body.note || 'api_mint')
  const nowIso = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')

  const codes = []
  for (let i = 0; i < count; i++) {
    const c = `${prefix}-${randGroup()}-${randGroup()}-${randGroup()}`
    await env.DB.prepare(
      'INSERT INTO licenses (code, scopes_json, max_devices, status, tier, note, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
    )
      .bind(c, JSON.stringify(scopes), maxDevices, 'active', 'grade_full', note, nowIso)
      .run()
    codes.push(c)
  }
  return jsonResp({ ok: true, count: codes.length, codes })
}

async function handleAdminRevoke(request, env) {
  const auth = request.headers.get('Authorization') || ''
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) {
    return jsonResp({ error: 'Unauthorized' }, 401)
  }
  const body = await request.json().catch(() => ({}))
  const code = String(body.code || '').trim().toUpperCase()
  if (!code) return jsonResp({ error: '缺少要停用的激活码' }, 400)
  const res = await env.DB.prepare("UPDATE licenses SET status = 'revoked' WHERE code = ?").bind(code).run()
  return jsonResp({ ok: true, code, changed: res?.meta?.changes || 0 })
}

async function handleWaitlistSubmit(request, env) {
  const body = await request.json().catch(() => ({}))
  const contact = String(body.contact || body.email || '').trim()
  const grade = String(body.grade || '8a').trim().slice(0, 32)
  const platform = String(body.platform || 'windows').trim().toLowerCase().slice(0, 24)
  const source = String(body.source || 'k12-site').trim().slice(0, 40)
  const note = String(body.note || '').trim().slice(0, 200)
  const ua = String(request.headers.get('User-Agent') || '').slice(0, 180)

  if (!contact || contact.length < 3 || contact.length > 120) {
    return jsonResp({ error: '请填写有效的邮箱或微信号（3~120 个字符）' }, 400)
  }
  const nowIso = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')

  const existing = await env.DB.prepare(
    'SELECT id FROM waitlist WHERE contact = ? AND platform = ?',
  )
    .bind(contact, platform)
    .first()

  if (existing) {
    await env.DB.prepare(
      'UPDATE waitlist SET grade = ?, source = ?, note = ?, user_agent = ?, created_at = ? WHERE id = ?',
    )
      .bind(grade, source, note, ua, nowIso, existing.id)
      .run()
  } else {
    await env.DB.prepare(
      'INSERT INTO waitlist (contact, grade, platform, source, note, user_agent, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
    )
      .bind(contact, grade, platform, source, note, ua, nowIso)
      .run()
  }

  return jsonResp({
    ok: true,
    already_registered: Boolean(existing),
    contact,
    grade,
    platform,
    recorded_at: nowIso,
  })
}

async function handleAdminWaitlist(request, env, url) {
  const auth = request.headers.get('Authorization') || ''
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) {
    return jsonResp({ error: 'Unauthorized' }, 401)
  }
  const rowsRes = await env.DB.prepare(
    'SELECT id, contact, grade, platform, source, note, created_at FROM waitlist ORDER BY created_at DESC LIMIT 2000',
  ).all()
  const rows = rowsRes.results || []

  if ((url.searchParams.get('format') || '').toLowerCase() === 'csv') {
    const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`
    const lines = ['id,contact,grade,platform,source,note,created_at']
    for (const r of rows) {
      lines.push([r.id, r.contact, r.grade, r.platform, r.source, r.note, r.created_at].map(esc).join(','))
    }
    return new Response('\uFEFF' + lines.join('\r\n'), {
      status: 200,
      headers: {
        'Content-Type': 'text/csv; charset=utf-8',
        'Content-Disposition': 'attachment; filename="learnbox-waitlist.csv"',
        'Access-Control-Allow-Origin': '*',
      },
    })
  }

  const byPlatform = {}
  const byGrade = {}
  for (const r of rows) {
    byPlatform[r.platform] = (byPlatform[r.platform] || 0) + 1
    byGrade[r.grade] = (byGrade[r.grade] || 0) + 1
  }
  return jsonResp({
    ok: true,
    total: rows.length,
    by_platform: byPlatform,
    by_grade: byGrade,
    items: rows,
  })
}

async function sha256Short(text) {
  if (!text) return ''
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))
  const arr = new Uint8Array(buf)
  let hex = ''
  for (let i = 0; i < 6; i++) hex += arr[i].toString(16).padStart(2, '0')
  return hex
}

async function recordDownloadEvent(request, env, url, ver) {
  try {
    // 忽略续传分片请求（仅记录整包首次下载，防止多线程下载器把 1 次下载算成多次）
    const rng = (request.headers.get('Range') || '').trim()
    if (rng && !/^bytes=0-/i.test(rng)) return
    const ip = request.headers.get('CF-Connecting-IP') || ''
    const ipHash = await sha256Short(`lbx-dl:${ip}`)
    const ref = request.headers.get('Referer') || ''
    let src = (url.searchParams.get('src') || '').trim().slice(0, 40)
    if (!src && ref) {
      try {
        src = new URL(ref).hostname.slice(0, 40)
      } catch {
        src = ref.slice(0, 40)
      }
    }
    const cf = request.cf || {}
    const country = String(cf.country || '').slice(0, 16)
    const city = String(cf.city || cf.region || '').slice(0, 48)
    const ua = String(request.headers.get('User-Agent') || '').slice(0, 160)
    const nowIso = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')
    await env.DB.prepare(
      'INSERT INTO download_events (version, source, ip_hash, country, city, user_agent, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)',
    )
      .bind(ver, src || 'direct', ipHash, country, city, ua, nowIso)
      .run()
  } catch {}
}

async function handleDownload(request, env, ctx, url) {
  // 支持显式版本 ?v=1.1.4 或默认从 k12.learnbox.cc/manifest.json 自动取最新版本号
  let ver = (url.searchParams.get('v') || '').replace(/^v/i, '').trim()
  if (!ver || !/^\d+\.\d+\.\d+$/.test(ver)) {
    ver = FALLBACK_VERSION
    try {
      const mResp = await fetch(MANIFEST_URL, {
        headers: { 'User-Agent': 'LearnBox-Download-Proxy/1.0' },
        cf: { cacheTtl: 180, cacheEverything: true },
      })
      if (mResp.ok) {
        const mJson = await mResp.json()
        const lv = String(mJson?.app?.latest_version || '').replace(/^v/i, '').trim()
        if (/^\d+\.\d+\.\d+$/.test(lv)) ver = lv
      }
    } catch {}
  }

  const fileName = `LearnBox-v${ver}-win64.zip`
  const upstreamUrl = `https://github.com/${GITHUB_OWNER}/${GITHUB_REPO}/releases/download/v${ver}/${fileName}`
  const isHead = request.method === 'HEAD'

  const upstream = await fetch(upstreamUrl, {
    method: isHead ? 'HEAD' : 'GET',
    redirect: 'follow',
    headers: { 'User-Agent': 'LearnBox-Download-Proxy/1.0' },
    cf: { cacheTtl: 3600, cacheEverything: true },
  })

  if (!upstream.ok) {
    return jsonResp(
      { error: `安装包暂未就绪（v${ver}，上游返回 HTTP ${upstream.status}），请稍后重试。` },
      upstream.status === 404 ? 404 : 502,
    )
  }

  const headers = new Headers()
  headers.set('Content-Type', 'application/zip')
  headers.set('Content-Disposition', `attachment; filename="${fileName}"`)
  headers.set('Cache-Control', 'public, max-age=3600')
  headers.set('Access-Control-Allow-Origin', '*')
  headers.set('X-LearnBox-Version', ver)
  const cl = upstream.headers.get('Content-Length')
  if (cl) headers.set('Content-Length', cl)

  // 仅对真实 GET 下载异步写入 D1 打点（HEAD 探活不计数，waitUntil 零延迟影响下载速度）
  if (!isHead && env.DB) {
    const p = recordDownloadEvent(request, env, url, ver)
    if (ctx && typeof ctx.waitUntil === 'function') {
      ctx.waitUntil(p)
    } else {
      await p
    }
  }

  return new Response(isHead ? null : upstream.body, {
    status: 200,
    headers,
  })
}

// =========================================================================
// 推广期官方免配置拍照识卷网关（全站 500 页上限 + 单设备未激活 10 页 / 已激活 50 页）
// 上游 API 地址、密钥与模型名严格存放在 Worker Secrets，永不进入客户端或代码库
// =========================================================================

function b64uDecode(str) {
  const s = String(str || '').replace(/-/g, '+').replace(/_/g, '/')
  const pad = '='.repeat((4 - (s.length % 4)) % 4)
  const bin = atob(s + pad)
  const out = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i)
  return out
}

async function verifyOfflineToken(token, expectedDeviceId) {
  try {
    const parts = String(token || '').trim().split('.')
    if (parts.length !== 3 || parts[0] !== 'LBX1') return false
    const rawPayload = b64uDecode(parts[1])
    const sigBytes = b64uDecode(parts[2])
    const pubBin = atob(DEFAULT_PUBLIC_KEY_B64)
    const pubBytes = new Uint8Array(pubBin.length)
    for (let i = 0; i < pubBin.length; i++) pubBytes[i] = pubBin.charCodeAt(i)
    const pubKey = await crypto.subtle.importKey('raw', pubBytes, { name: 'Ed25519' }, false, ['verify'])
    const valid = await crypto.subtle.verify({ name: 'Ed25519' }, pubKey, sigBytes, rawPayload)
    if (!valid) return false
    const payload = JSON.parse(new TextDecoder().decode(rawPayload))
    if (!payload || payload.device_id !== expectedDeviceId) return false
    if (payload.offline_until && Date.parse(payload.offline_until) < Date.now()) return false
    return true
  } catch {
    return false
  }
}

async function getDeviceActivationInfo(env, deviceId, licenseToken) {
  if (!deviceId) return { activated: false, promoUnlimited: false }
  try {
    const row = await env.DB.prepare(
      `SELECT COUNT(*) AS cnt, MAX(COALESCE(l.promo_unlimited, 0)) AS promo_unlimited
       FROM device_bindings b
       JOIN licenses l ON l.code = b.code
       WHERE b.device_id = ? AND l.status = 'active'`,
    )
      .bind(deviceId)
      .first()
    if (row && Number(row.cnt || 0) > 0) {
      return { activated: true, promoUnlimited: Number(row.promo_unlimited || 0) === 1 }
    }
  } catch {
    // 兼容尚未迁移 promo_unlimited 列的旧库
    try {
      const row2 = await env.DB.prepare(
        `SELECT 1 AS ok FROM device_bindings b
         JOIN licenses l ON l.code = b.code
         WHERE b.device_id = ? AND l.status = 'active'
         LIMIT 1`,
      )
        .bind(deviceId)
        .first()
      if (row2 && row2.ok) return { activated: true, promoUnlimited: false }
    } catch {}
  }
  if (licenseToken) {
    const ok = await verifyOfflineToken(licenseToken, deviceId)
    return { activated: ok, promoUnlimited: false }
  }
  return { activated: false, promoUnlimited: false }
}

function beijingDayBucket(now = new Date()) {
  // 按东八区（北京时间）切分自然日，避免早晨 8 点重置造成家长困惑
  const bj = new Date(now.getTime() + 8 * 3600 * 1000)
  return bj.toISOString().slice(0, 10)
}

function getPromoCfg(env) {
  const enabled = String(env.PROMO_OCR_ENABLED ?? '1').trim() !== '0'
  const globalLimit = Math.max(1, parseInt(env.PROMO_GLOBAL_LIMIT || '2000', 10) || 2000)
  const freeLimit = Math.max(1, parseInt(env.PROMO_FREE_LIMIT || '10', 10) || 10)
  const activatedLimit = Math.max(freeLimit, parseInt(env.PROMO_ACTIVATED_LIMIT || '50', 10) || 50)
  const dailyLimit = Math.max(1, parseInt(env.PROMO_DAILY_LIMIT || '20', 10) || 20)
  const rpmLimit = Math.max(1, parseInt(env.PROMO_RPM_LIMIT || '6', 10) || 6)
  const baseUrl = String(env.PROMO_AI_BASE_URL || '')
    .trim()
    .replace(/\/+$/, '')
    .replace(/\/(chat\/completions|completions|models)$/, '')
  const apiKey = String(env.PROMO_AI_API_KEY || '').trim()
  const model = String(env.PROMO_AI_MODEL || '').trim()
  const configured = Boolean(baseUrl && model)
  return { enabled, globalLimit, freeLimit, activatedLimit, dailyLimit, rpmLimit, baseUrl, apiKey, model, configured }
}

async function readPromoQuotaSnapshot(env, deviceId, licenseToken) {
  const cfg = getPromoCfg(env)
  const { activated, promoUnlimited } = await getDeviceActivationInfo(env, deviceId, licenseToken)
  const deviceLimit = promoUnlimited ? 999999 : activated ? cfg.activatedLimit : cfg.freeLimit
  const dailyLimit = promoUnlimited ? 999999 : cfg.dailyLimit
  const todayBucket = beijingDayBucket()

  const gRow = await env.DB.prepare('SELECT used_pages FROM promo_global_quota WHERE id = 1').first()
  const dRow = deviceId
    ? await env.DB.prepare('SELECT used_pages, last_day_bucket, day_count FROM promo_device_usage WHERE device_id = ?')
        .bind(deviceId)
        .first()
    : null

  const globalUsed = Number(gRow?.used_pages || 0)
  const deviceUsed = Number(dRow?.used_pages || 0)
  const dailyUsed = dRow && dRow.last_day_bucket === todayBucket ? Number(dRow.day_count || 0) : 0
  const globalRemaining = promoUnlimited ? 999999 : Math.max(0, cfg.globalLimit - globalUsed)
  const deviceRemaining = promoUnlimited ? 999999 : Math.max(0, deviceLimit - deviceUsed)
  const dailyRemaining = promoUnlimited ? 999999 : Math.max(0, dailyLimit - dailyUsed)
  const effectiveRemaining = promoUnlimited ? 999999 : Math.min(globalRemaining, deviceRemaining, dailyRemaining)

  let canUse = true
  let reason = ''
  if (!cfg.enabled) {
    canUse = false
    reason = '官方推广体验通道已暂停，请前往「家长与 API」填入您自己的 API 继续使用。'
  } else if (!cfg.configured) {
    canUse = false
    reason = '官方推广体验通道正在配置模型服务，暂不可用；您可先填入自己的 API 使用。'
  } else if (!promoUnlimited && globalRemaining <= 0) {
    canUse = false
    reason = `推广期全站 ${cfg.globalLimit} 页免费体验额度已全部领完，请前往「家长与 API」填入您自己的 API（2 分钟配好，一学期不到 ¥5）继续无限使用。`
  } else if (!promoUnlimited && deviceRemaining <= 0) {
    canUse = false
    reason = activated
      ? `本设备已用完推广期累计赠送的 ${cfg.activatedLimit} 页免费识卷额度，请前往「家长与 API」填入您自己的 API 继续无限使用。`
      : `免费体验版已用完累计赠送的 ${cfg.freeLimit} 页免配置识卷额度；激活内测版可提升至累计 ${cfg.activatedLimit} 页，或直接填写您自己的 API 无限使用。`
  } else if (!promoUnlimited && dailyRemaining <= 0) {
    canUse = false
    reason = `本设备今日免费识别已达上限（${cfg.dailyLimit} 页/天），明日 0 点自动恢复（本机累计仍剩 ${deviceRemaining} 页）；如需立刻继续也可填写您自己的 API。`
  }

  return {
    ok: true,
    enabled: cfg.enabled,
    configured: cfg.configured,
    activated,
    unlimited: promoUnlimited,
    device_used: deviceUsed,
    device_limit: deviceLimit,
    device_remaining: deviceRemaining,
    daily_used: dailyUsed,
    daily_limit: dailyLimit,
    daily_remaining: dailyRemaining,
    free_limit: cfg.freeLimit,
    activated_limit: cfg.activatedLimit,
    global_used: globalUsed,
    global_limit: cfg.globalLimit,
    global_remaining: globalRemaining,
    effective_remaining: canUse ? effectiveRemaining : 0,
    can_use: canUse,
    reason,
  }
}

async function handleVisionQuota(request, env, url) {
  const deviceId = String(url.searchParams.get('device_id') || '').trim()
  const token = String(request.headers.get('X-LearnBox-Token') || url.searchParams.get('token') || '').trim()
  if (!deviceId || deviceId.length < 6 || deviceId.length > 64) {
    return jsonResp({ error: '缺少有效的设备标识 device_id' }, 400)
  }
  const snap = await readPromoQuotaSnapshot(env, deviceId, token)
  return jsonResp(snap)
}

async function refundPromoQuota(env, deviceId, nowIso, dayBucket, skipGlobal = false) {
  try {
    if (!skipGlobal) {
      await env.DB.prepare(
        'UPDATE promo_global_quota SET used_pages = CASE WHEN used_pages > 0 THEN used_pages - 1 ELSE 0 END, updated_at = ? WHERE id = 1',
      )
        .bind(nowIso)
        .run()
    }
    await env.DB.prepare(
      `UPDATE promo_device_usage
       SET used_pages = CASE WHEN used_pages > 0 THEN used_pages - 1 ELSE 0 END,
           day_count = CASE WHEN last_day_bucket = ? AND day_count > 0 THEN day_count - 1 ELSE day_count END
       WHERE device_id = ?`,
    )
      .bind(dayBucket, deviceId)
      .run()
  } catch {}
}

async function handleVisionAnalyze(request, env) {
  const cfg = getPromoCfg(env)
  const body = await request.json().catch(() => ({}))
  const deviceId = String(body.device_id || '').trim()
  const licenseToken = String(body.license_token || request.headers.get('X-LearnBox-Token') || '').trim()
  const prompt = String(body.prompt || '')
  const imageB64 = String(body.image_b64 || '')
  const singleQuestion = Boolean(body.single_question)
  const deepThink = Boolean(body.deep_think)
  const isAutoRetry = Boolean(body.is_auto_retry)
  const defaultToks = deepThink ? (singleQuestion ? 6144 : 8192) : (singleQuestion ? 2048 : 8192)
  const maxTokens = Math.min(8192, Math.max(deepThink ? 4096 : 1024, parseInt(body.max_tokens || String(defaultToks), 10) || defaultToks))

  if (!deviceId || !/^LBXD-[0-9A-F]{12,24}$/i.test(deviceId)) {
    return jsonResp({ error: '无效的设备标识，请升级至最新 LearnBox 客户端后重试。', code: 'INVALID_DEVICE' }, 400)
  }
  if (!prompt || prompt.length > 16000 || !imageB64 || imageB64.length > 6_000_000) {
    return jsonResp({ error: '请求体异常或单页图片过大，请重新拍摄后上传。', code: 'INVALID_PAYLOAD' }, 400)
  }
  if (!cfg.enabled) {
    return jsonResp(
      { error: '官方推广免费通道已暂停，请前往「家长与 API」填写您自己的 API 继续使用。', code: 'PROMO_DISABLED' },
      503,
    )
  }
  if (!cfg.configured) {
    return jsonResp(
      { error: '官方推广免费通道尚未完成模型密钥配置，请稍后再试或先填写您自己的 API。', code: 'PROMO_UNCONFIGURED' },
      503,
    )
  }

  const { activated, promoUnlimited } = await getDeviceActivationInfo(env, deviceId, licenseToken)
  const deviceLimit = promoUnlimited ? 999999 : activated ? cfg.activatedLimit : cfg.freeLimit
  const now = new Date()
  const nowIso = now.toISOString().replace(/\.\d{3}Z$/, 'Z')
  const dayBucket = beijingDayBucket(now)
  const minuteBucket = nowIso.slice(0, 16)

  // 1. 先检查单设备每分钟限流（防脚本并发刷爆自建 GPU）
  const devRow = await env.DB.prepare(
    'SELECT used_pages, last_day_bucket, day_count, last_minute_bucket, minute_count, last_used_at FROM promo_device_usage WHERE device_id = ?',
  )
    .bind(deviceId)
    .first()
  if (devRow && devRow.last_minute_bucket === minuteBucket && Number(devRow.minute_count || 0) >= cfg.rpmLimit) {
    return jsonResp(
      { error: `请求过于频繁（单设备每分钟最多识别 ${cfg.rpmLimit} 页），请稍等十几秒后再试。`, code: 'RATE_LIMITED' },
      429,
    )
  }

  // 快慢自适应自动深度重算兜底：若该设备 120 秒内刚识别过 1 页且触发了选项自检自动重算，免重复扣减额度
  const recentAutoRetryFree = Boolean(
    isAutoRetry &&
    devRow &&
    devRow.last_used_at &&
    now.getTime() - Date.parse(String(devRow.last_used_at)) <= 120_000,
  )
  const skipQuotaCharge = promoUnlimited || recentAutoRetryFree

  // 2. 种子内测无限码与 2 分钟内自动深度重算免扣全站总池；普通设备原子扣减全站总池
  if (!skipQuotaCharge) {
    const gRes = await env.DB.prepare(
      'UPDATE promo_global_quota SET used_pages = used_pages + 1, updated_at = ? WHERE id = 1 AND used_pages < ?',
    )
      .bind(nowIso, cfg.globalLimit)
      .run()
    if (!gRes?.meta?.changes) {
      const quota = await readPromoQuotaSnapshot(env, deviceId, licenseToken)
      return jsonResp(
        {
          error: `推广期全站 ${cfg.globalLimit} 页免费体验额度已全部领完！请前往「家长与 API」填入您自己的 API（2 分钟配好，一学期不到 ¥5）即可继续无限识卷。`,
          code: 'GLOBAL_QUOTA_EXCEEDED',
          quota,
        },
        402,
      )
    }
  }

  // 3. 记录使用次数；种子内测码不设单设备累计与单日上限
  await env.DB.prepare(
    'INSERT OR IGNORE INTO promo_device_usage (device_id, used_pages, last_day_bucket, day_count, last_minute_bucket, minute_count, last_used_at) VALUES (?, 0, ?, 0, ?, 0, ?)',
  )
    .bind(deviceId, dayBucket, minuteBucket, nowIso)
    .run()

  if (skipQuotaCharge) {
    await env.DB.prepare(
      `UPDATE promo_device_usage
       SET used_pages = used_pages + 1,
           last_day_bucket = ?,
           day_count = CASE WHEN last_day_bucket = ? THEN day_count + 1 ELSE 1 END,
           last_minute_bucket = ?,
           minute_count = CASE WHEN last_minute_bucket = ? THEN minute_count + 1 ELSE 1 END,
           last_used_at = ?
       WHERE device_id = ?`,
    )
      .bind(dayBucket, dayBucket, minuteBucket, minuteBucket, nowIso, deviceId)
      .run()
  } else {
    const dRes = await env.DB.prepare(
      `UPDATE promo_device_usage
       SET used_pages = used_pages + 1,
           last_day_bucket = ?,
           day_count = CASE WHEN last_day_bucket = ? THEN day_count + 1 ELSE 1 END,
           last_minute_bucket = ?,
           minute_count = CASE WHEN last_minute_bucket = ? THEN minute_count + 1 ELSE 1 END,
           last_used_at = ?
       WHERE device_id = ?
         AND used_pages < ?
         AND (last_day_bucket != ? OR day_count < ?)`,
    )
      .bind(dayBucket, dayBucket, minuteBucket, minuteBucket, nowIso, deviceId, deviceLimit, dayBucket, cfg.dailyLimit)
      .run()

    if (!dRes?.meta?.changes) {
      // 单设备累计或今日已超限，立刻退还刚预扣的全站 1 页
      await env.DB.prepare(
        'UPDATE promo_global_quota SET used_pages = CASE WHEN used_pages > 0 THEN used_pages - 1 ELSE 0 END, updated_at = ? WHERE id = 1',
      )
        .bind(nowIso)
        .run()
      const quota = await readPromoQuotaSnapshot(env, deviceId, licenseToken)
      const isDailyHit = quota.device_remaining > 0 && quota.daily_remaining <= 0
      return jsonResp(
        {
          error: isDailyHit
            ? `本设备今日免费识别已达上限（${cfg.dailyLimit} 页/天），明日 0 点自动恢复（本机累计仍剩 ${quota.device_remaining} 页）；如需立刻继续，可前往「家长与 API」填写您自己的 API。`
            : activated
              ? `本设备已用完推广期累计赠送的 ${cfg.activatedLimit} 页免费识卷额度！请前往「家长与 API」填写您自己的 API（2 分钟配好）继续无限使用。`
              : `未激活体验版已用完累计赠送的 ${cfg.freeLimit} 页免配置识卷额度！激活内测版可提升至累计 ${cfg.activatedLimit} 页，或直接填写您自己的 API 无限使用。`,
          code: isDailyHit ? 'DAILY_QUOTA_EXCEEDED' : 'DEVICE_QUOTA_EXCEEDED',
          quota,
        },
        isDailyHit ? 429 : 402,
      )
    }
  }

  // 4. 转发至作者隐藏在 Cloudflare Secrets 中的 Qwen4 视觉服务（上游失败自动退还额度！）
  const upstreamHeaders = { 'Content-Type': 'application/json' }
  if (cfg.apiKey && cfg.apiKey.toLowerCase() !== 'none') {
    upstreamHeaders.Authorization = `Bearer ${cfg.apiKey}`
  }

  const basePayload = {
    model: cfg.model,
    messages: [
      {
        role: 'user',
        content: [
          { type: 'text', text: prompt },
          { type: 'image_url', image_url: { url: `data:image/jpeg;base64,${imageB64}` } },
        ],
      },
    ],
    temperature: 0.15,
    max_tokens: maxTokens,
  }

  const attempts = deepThink
    ? [
        { ...basePayload, enable_thinking: true, chat_template_kwargs: { enable_thinking: true } },
        { ...basePayload, chat_template_kwargs: { enable_thinking: true } },
        basePayload,
      ]
    : [
        { ...basePayload, enable_thinking: false, chat_template_kwargs: { enable_thinking: false } },
        { ...basePayload, chat_template_kwargs: { enable_thinking: false } },
        basePayload,
      ]

  let upstreamData = null
  let lastErrMsg = '官方体验识别服务暂时繁忙，请稍后重试。'
  let lastStatus = 502

  for (let i = 0; i < attempts.length; i++) {
    const ac = new AbortController()
    const timer = setTimeout(() => ac.abort(), 85_000)
    try {
      const resp = await fetch(`${cfg.baseUrl}/chat/completions`, {
        method: 'POST',
        headers: upstreamHeaders,
        body: JSON.stringify(attempts[i]),
        signal: ac.signal,
      })
      clearTimeout(timer)
      if (!resp.ok) {
        const errTxt = (await resp.text().catch(() => '')).slice(0, 260)
        if (i < attempts.length - 1 && (resp.status === 400 || resp.status === 422)) {
          continue
        }
        lastStatus = resp.status >= 500 ? 502 : resp.status
        lastErrMsg =
          resp.status === 429
            ? '官方体验服务器当前并发排队较多，请 15 秒后重试（本次未扣减您的额度）。'
            : `官方体验识别服务暂时异常（上游 HTTP ${resp.status}，本次未扣减您的额度），请稍后重试或切换自备 API。${errTxt ? '' : ''}`
        break
      }
      upstreamData = await resp.json()
      break
    } catch (err) {
      clearTimeout(timer)
      const isTimeout = err && (err.name === 'AbortError' || String(err).includes('abort'))
      lastStatus = isTimeout ? 504 : 502
      lastErrMsg = isTimeout
        ? '官方体验模型单页识别超时（本次未扣减您的额度），建议稍后重试或将试卷拆成上下两半重拍。'
        : '官方体验识别服务器暂时离线或维护中（本次未扣减您的额度），请稍后重试或前往「家长与 API」填入您自己的 API。'
      break
    }
  }

  if (!upstreamData) {
    await refundPromoQuota(env, deviceId, nowIso, dayBucket, skipQuotaCharge)
    return jsonResp({ error: lastErrMsg, code: 'UPSTREAM_ERROR' }, lastStatus)
  }

  const ch0 = (upstreamData.choices || [{}])[0] || {}
  const msg = ch0.message || {}
  const content = String(msg.content || '')
  const reasoning = String(msg.reasoning_content || msg.reasoning || '')
  const finishReason = String(ch0.finish_reason || '')

  if (!content.trim() && !reasoning.trim()) {
    await refundPromoQuota(env, deviceId, nowIso, dayBucket, skipQuotaCharge)
    return jsonResp(
      { error: '官方体验模型返回空内容（本次未扣减您的额度），请重试或拆成半页重拍。', code: 'UPSTREAM_EMPTY' },
      502,
    )
  }

  const quota = await readPromoQuotaSnapshot(env, deviceId, licenseToken)
  return jsonResp({
    ok: true,
    content,
    reasoning,
    finish_reason: finishReason,
    quota,
  })
}

async function handleAdminPromoStats(request, env) {
  const auth = request.headers.get('Authorization') || ''
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) {
    return jsonResp({ error: 'Unauthorized' }, 401)
  }
  const cfg = getPromoCfg(env)
  const gRow = await env.DB.prepare('SELECT used_pages, updated_at FROM promo_global_quota WHERE id = 1').first()
  const devRes = await env.DB.prepare(
    'SELECT device_id, used_pages, last_used_at FROM promo_device_usage ORDER BY used_pages DESC, last_used_at DESC LIMIT 100',
  ).all()
  const devices = devRes.results || []
  const totalDevicesRow = await env.DB.prepare('SELECT COUNT(*) AS cnt FROM promo_device_usage').first()
  return jsonResp({
    ok: true,
    enabled: cfg.enabled,
    configured: cfg.configured,
    global_used: Number(gRow?.used_pages || 0),
    global_limit: cfg.globalLimit,
    global_remaining: Math.max(0, cfg.globalLimit - Number(gRow?.used_pages || 0)),
    free_limit: cfg.freeLimit,
    activated_limit: cfg.activatedLimit,
    daily_limit: cfg.dailyLimit,
    total_devices: Number(totalDevicesRow?.cnt || 0),
    updated_at: gRow?.updated_at || '',
    top_devices: devices,
  })
}

async function handleAdminPromoPing(request, env) {
  const auth = request.headers.get('Authorization') || ''
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) {
    return jsonResp({ error: 'Unauthorized' }, 401)
  }
  const cfg = getPromoCfg(env)
  let parsed = null
  try {
    parsed = new URL(cfg.baseUrl)
  } catch {}
  const host = parsed ? parsed.hostname : ''
  const isPrivateHost =
    host === 'localhost' ||
    /^127\./.test(host) ||
    /^10\./.test(host) ||
    /^192\.168\./.test(host) ||
    /^172\.(1[6-9]|2\d|3[0-1])\./.test(host)
  const isRawIp = /^\d{1,3}(\.\d{1,3}){3}$/.test(host)
  const info = {
    configured: cfg.configured,
    scheme: parsed ? parsed.protocol : 'invalid',
    has_port: Boolean(parsed && parsed.port),
    path_suffix: parsed ? parsed.pathname : '',
    is_private_host: isPrivateHost,
    is_raw_ip: isRawIp,
    model_name: cfg.model,
    has_api_key: Boolean(cfg.apiKey && cfg.apiKey.toLowerCase() !== 'none'),
  }
  const headers = { 'Content-Type': 'application/json' }
  if (info.has_api_key) headers.Authorization = `Bearer ${cfg.apiKey}`

  async function probe(name, targetUrl, init) {
    const t0 = Date.now()
    try {
      const r = await fetch(targetUrl, init)
      const txt = (await r.text().catch(() => '')).slice(0, 320)
      return {
        name,
        status: r.status,
        latency_ms: Date.now() - t0,
        server_hdr: r.headers.get('server') || '',
        cf_ray: r.headers.get('cf-ray') || '',
        body_snippet: txt,
      }
    } catch (e) {
      return { name, error: String(e).slice(0, 220), latency_ms: Date.now() - t0 }
    }
  }

  const modelsRes = await probe('GET /models', `${cfg.baseUrl}/models`, { method: 'GET', headers })
  const chatRes = await probe('POST /chat/completions', `${cfg.baseUrl}/chat/completions`, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      model: cfg.model,
      messages: [{ role: 'user', content: '回复OK' }],
      max_tokens: 16,
      temperature: 0,
      enable_thinking: false,
    }),
  })
  return jsonResp({ ok: true, info, modelsRes, chatRes })
}

async function handleAdminOverview(request, env) {
  const auth = request.headers.get('Authorization') || ''
  if (!env.ADMIN_TOKEN || auth !== `Bearer ${env.ADMIN_TOKEN}`) {
    return jsonResp({ error: 'Unauthorized' }, 401)
  }

  // 今日起止按北京时间（UTC+8）换算为 UTC ISO
  const nowMs = Date.now()
  const bjNow = new Date(nowMs + 8 * 3600 * 1000)
  const bjDateStr = bjNow.toISOString().slice(0, 10)
  const bjTodayStartUtc = new Date(`${bjDateStr}T00:00:00+08:00`).toISOString().replace(/\.\d{3}Z$/, 'Z')

  // 1. 下载统计
  let downloads = {
    total: 0,
    unique_downloaders: 0,
    today: 0,
    today_unique: 0,
    by_version: [],
    by_city: [],
    recent: [],
  }
  try {
    const dlSummary = await env.DB.prepare(
      `SELECT COUNT(*) AS total,
              COUNT(DISTINCT ip_hash) AS uniq,
              SUM(CASE WHEN created_at >= ? THEN 1 ELSE 0 END) AS today_cnt
       FROM download_events`,
    )
      .bind(bjTodayStartUtc)
      .first()
    const dlTodayUniq = await env.DB.prepare(
      'SELECT COUNT(DISTINCT ip_hash) AS cnt FROM download_events WHERE created_at >= ?',
    )
      .bind(bjTodayStartUtc)
      .first()
    const byVer = await env.DB.prepare(
      'SELECT version, COUNT(*) AS cnt, COUNT(DISTINCT ip_hash) AS uniq FROM download_events GROUP BY version ORDER BY cnt DESC',
    ).all()
    const byCity = await env.DB.prepare(
      "SELECT COALESCE(NULLIF(city, ''), country, 'Unknown') AS loc, COUNT(*) AS cnt, COUNT(DISTINCT ip_hash) AS uniq FROM download_events GROUP BY loc ORDER BY cnt DESC LIMIT 15",
    ).all()
    const recentDl = await env.DB.prepare(
      'SELECT version, source, ip_hash, country, city, created_at FROM download_events ORDER BY id DESC LIMIT 20',
    ).all()
    downloads = {
      total: Number(dlSummary?.total || 0),
      unique_downloaders: Number(dlSummary?.uniq || 0),
      today: Number(dlSummary?.today_cnt || 0),
      today_unique: Number(dlTodayUniq?.cnt || 0),
      by_version: byVer.results || [],
      by_city: byCity.results || [],
      recent: recentDl.results || [],
    }
  } catch {}

  // 2. 激活码与绑定设备
  const licRows = (
    await env.DB.prepare(
      'SELECT code, status, max_devices, note, created_at FROM licenses ORDER BY created_at DESC',
    ).all()
  ).results || []
  const bindRows = (
    await env.DB.prepare(
      'SELECT code, device_id, app_version, first_seen, last_seen FROM device_bindings ORDER BY last_seen DESC',
    ).all()
  ).results || []
  const bindsByCode = {}
  for (const b of bindRows) {
    if (!bindsByCode[b.code]) bindsByCode[b.code] = []
    bindsByCode[b.code].push(b)
  }
  const byBatch = {}
  const activeDetails = []
  for (const l of licRows) {
    const batch = l.note || 'default'
    if (!byBatch[batch]) byBatch[batch] = { total: 0, activated_codes: 0, bound_devices: 0 }
    byBatch[batch].total += 1
    const bs = bindsByCode[l.code] || []
    if (bs.length > 0) {
      byBatch[batch].activated_codes += 1
      byBatch[batch].bound_devices += bs.length
      activeDetails.push({
        code: l.code,
        note: batch,
        status: l.status,
        max_devices: l.max_devices,
        devices: bs,
      })
    }
  }

  // 3. 官方免费拍照识卷通道
  const cfg = getPromoCfg(env)
  const gRow = await env.DB.prepare('SELECT used_pages, updated_at FROM promo_global_quota WHERE id = 1').first()
  const devRows = (
    await env.DB.prepare(
      'SELECT device_id, used_pages, day_count, last_day_bucket, last_used_at FROM promo_device_usage ORDER BY last_used_at DESC LIMIT 50',
    ).all()
  ).results || []

  // 4. 官网早鸟留资
  const wlRows = (
    await env.DB.prepare(
      'SELECT contact, grade, platform, source, note, created_at FROM waitlist ORDER BY id DESC LIMIT 30',
    ).all()
  ).results || []
  const wlTotalRow = await env.DB.prepare('SELECT COUNT(*) AS cnt FROM waitlist').first()

  return jsonResp({
    ok: true,
    bj_date: bjDateStr,
    generated_at: new Date().toISOString().replace(/\.\d{3}Z$/, 'Z'),
    downloads,
    licenses: {
      total_codes: licRows.length,
      activated_codes: activeDetails.length,
      total_bound_devices: bindRows.length,
      by_batch: byBatch,
      activated_list: activeDetails,
    },
    promo_vision: {
      global_used: Number(gRow?.used_pages || 0),
      global_limit: cfg.globalLimit,
      global_remaining: Math.max(0, cfg.globalLimit - Number(gRow?.used_pages || 0)),
      active_devices: devRows.length,
      devices: devRows,
    },
    waitlist: {
      total: Number(wlTotalRow?.cnt || 0),
      recent: wlRows,
    },
  })
}

export default {
  async fetch(request, env, ctx) {
    if (request.method === 'OPTIONS') return jsonResp({ ok: true })
    const url = new URL(request.url)

    if (url.pathname === '/health') {
      return jsonResp({ ok: true, service: 'learnbox-license-api' })
    }
    if ((request.method === 'GET' || request.method === 'HEAD') && (url.pathname === '/download/LearnBox-win64.zip' || url.pathname === '/download/latest')) {
      return handleDownload(request, env, ctx, url)
    }
    if (request.method === 'GET' && url.pathname === '/v1/admin/overview') {
      return handleAdminOverview(request, env)
    }
    if (request.method === 'POST' && url.pathname === '/v1/activate') {
      return handleActivateOrRenew(request, env, false)
    }
    if (request.method === 'POST' && url.pathname === '/v1/renew') {
      return handleActivateOrRenew(request, env, true)
    }
    if (request.method === 'POST' && url.pathname === '/v1/admin/mint') {
      return handleAdminMint(request, env)
    }
    if (request.method === 'POST' && url.pathname === '/v1/admin/revoke') {
      return handleAdminRevoke(request, env)
    }
    if (request.method === 'POST' && url.pathname === '/v1/waitlist') {
      return handleWaitlistSubmit(request, env)
    }
    if (request.method === 'GET' && url.pathname === '/v1/admin/waitlist') {
      return handleAdminWaitlist(request, env, url)
    }
    if (request.method === 'GET' && url.pathname === '/v1/vision/quota') {
      return handleVisionQuota(request, env, url)
    }
    if (request.method === 'POST' && url.pathname === '/v1/vision/analyze') {
      return handleVisionAnalyze(request, env)
    }
    if (request.method === 'GET' && url.pathname === '/v1/admin/promo-stats') {
      return handleAdminPromoStats(request, env)
    }
    if (request.method === 'GET' && url.pathname === '/v1/admin/promo-ping') {
      return handleAdminPromoPing(request, env)
    }
    return jsonResp({ error: 'Not Found' }, 404)
  },
}
