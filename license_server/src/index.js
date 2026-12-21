/**
 * 学径 LearnBox · 轻量授权服务端（Cloudflare Workers + D1 + 原生 Web Crypto Ed25519）
 *
 * 零账号体系、零第三方依赖、免费额度即可承载数万家长：
 * - POST /v1/activate    校验激活码 → 自动回收超 30 天未续期设备 → 校验 ≤ 2 台 → 签发 30 天 Ed25519 离线凭证
 * - POST /v1/renew       客户端静默续签下一个 30 天离线窗口
 * - POST /v1/admin/mint  批量生成激活码（需 Authorization: Bearer <ADMIN_TOKEN>）
 * - GET  /health         健康检查
 */

const OFFLINE_DAYS = 30
const ALPHABET = '23456789ABCDEFGHJKMNPQRSTUVWXYZ'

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

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') return jsonResp({ ok: true })
    const url = new URL(request.url)

    if (url.pathname === '/health') {
      return jsonResp({ ok: true, service: 'learnbox-license-api' })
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
    return jsonResp({ error: 'Not Found' }, 404)
  },
}
