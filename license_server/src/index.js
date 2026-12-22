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
const FALLBACK_VERSION = '1.3.0'

function jsonResp(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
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

async function handleActivateOrRenew(request, env, isRenew = false) {
  const body = await request.json().catch(() => ({}))
  const code = String(body.code || '').trim().toUpperCase()
  const deviceId = String(body.device_id || '').trim()
  const appVersion = String(body.app_version || '').trim()

  if (!code || !deviceId) {
    return jsonResp({ error: '缺少激活码或设备标识' }, 400)
  }

  const lic = await env.DB.prepare('SELECT * FROM licenses WHERE code = ?').bind(code).first()
  if (!lic) {
    return jsonResp({ error: '激活码不存在，请检查是否输入有误（注意区分大小写与连字符）' }, 404)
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

async function handleDownload(request, url) {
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

  return new Response(isHead ? null : upstream.body, {
    status: 200,
    headers,
  })
}

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') return jsonResp({ ok: true })
    const url = new URL(request.url)

    if (url.pathname === '/health') {
      return jsonResp({ ok: true, service: 'learnbox-license-api' })
    }
    if ((request.method === 'GET' || request.method === 'HEAD') && (url.pathname === '/download/LearnBox-win64.zip' || url.pathname === '/download/latest')) {
      return handleDownload(request, url)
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
    return jsonResp({ error: 'Not Found' }, 404)
  },
}
