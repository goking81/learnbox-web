async function req(url, opts = {}) {
  const { timeoutMs, retries, ...fetchOpts } = opts
  const method = String(fetchOpts.method || 'GET').toUpperCase()
  const isGet = method === 'GET'
  // 移动端弱网/Wi-Fi↔5G 切换容错：幂等 GET 默认加 15s 超时与最多 2 次自动重试，并禁用浏览器陈旧缓存
  const maxRetries = typeof retries === 'number' ? retries : (isGet ? 2 : 0)
  const effTimeout = typeof timeoutMs === 'number' ? timeoutMs : (isGet ? 15000 : 0)

  let lastErr = null
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    let ac = null
    let timer = null
    if (effTimeout > 0 && typeof AbortController !== 'undefined') {
      ac = new AbortController()
      timer = setTimeout(() => ac.abort(), effTimeout)
    }
    let res
    try {
      res = await fetch(url, {
        credentials: 'same-origin',
        ...(isGet && !fetchOpts.cache ? { cache: 'no-store' } : {}),
        ...fetchOpts,
        ...(ac ? { signal: ac.signal } : {}),
      })
    } catch (err) {
      if (timer) clearTimeout(timer)
      const isAbort = err?.name === 'AbortError'
      lastErr = new Error(isAbort ? '网络响应超时，请稍后重试' : (err?.message || '网络连接波动，请重试'))
      if (attempt < maxRetries) {
        await new Promise((r) => setTimeout(r, 350 * (attempt + 1)))
        continue
      }
      throw lastErr
    } finally {
      if (timer) clearTimeout(timer)
    }

    const text = await res.text()
    let data = {}
    try {
      data = text ? JSON.parse(text) : {}
    } catch {
      data = { detail: text }
    }
    if (!res.ok) {
      if (res.status === 401 && data.cloud_auth_required && typeof window !== 'undefined') {
        window.dispatchEvent(new CustomEvent('lbx-cloud-auth-required'))
      }
      const err = new Error(data.detail || data.message || `HTTP ${res.status}`)
      if (isGet && [502, 503, 504].includes(res.status) && attempt < maxRetries) {
        lastErr = err
        await new Promise((r) => setTimeout(r, 450 * (attempt + 1)))
        continue
      }
      throw err
    }
    return data
  }
  throw lastErr || new Error('网络请求失败，请重试')
}

export const api = {
  cloudStatus: () => req('/api/cloud/status'),
  cloudLogin: (passcode) =>
    req('/api/cloud/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ passcode }),
    }),
  cloudQrLogin: (token) =>
    req('/api/cloud/qr-login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token }),
    }),
  cloudLogout: () => req('/api/cloud/logout', { method: 'POST' }),
  bootstrap: (studentId, subject = '数学') => {
    const qs = new URLSearchParams()
    if (studentId) qs.set('student_id', String(studentId))
    qs.set('subject', subject)
    return req(`/api/bootstrap?${qs.toString()}`)
  },
  listKnowledge: (ck, studentId, subject = '数学') =>
    req(`/api/knowledge?curriculum_key=${encodeURIComponent(ck)}&student_id=${studentId}&subject=${encodeURIComponent(subject)}`),
  getKnowledge: (kp, ck, studentId, subject = '数学') =>
    req(`/api/knowledge/${encodeURIComponent(kp)}?curriculum_key=${encodeURIComponent(ck)}&student_id=${studentId}&subject=${encodeURIComponent(subject)}`),
  listModels: (ck, subject = '数学') =>
    req(`/api/models?curriculum_key=${encodeURIComponent(ck)}&subject=${encodeURIComponent(subject)}`),
  searchQuestions: (params) => {
    const qs = new URLSearchParams(params).toString()
    return req(`/api/questions?${qs}`)
  },
  listMistakes: (studentId, subject = '数学') =>
    req(`/api/mistakes?student_id=${studentId}&subject=${encodeURIComponent(subject)}`),
  getExamMap: (studentId, subject = '数学') =>
    req(`/api/exam-map?student_id=${studentId}&subject=${encodeURIComponent(subject)}`),
  getMistakePool: (mid, page = 1, source = 'auto') =>
    req(`/api/mistakes/${encodeURIComponent(mid)}/pool?page=${page}&page_size=6&source=${encodeURIComponent(source)}`),
  saveAttempt: (payload) =>
    req('/api/attempts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  addMistakeFromQuestion: (studentId, qid) =>
    req('/api/mistakes/from-question', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student_id: studentId, qid }),
    }),
  updateMistake: (mid, payload) =>
    req(`/api/mistakes/${encodeURIComponent(mid)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  recropMistake: (mid, payload) =>
    req(`/api/mistakes/${encodeURIComponent(mid)}/recrop`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  deleteMistake: (mid) =>
    req(`/api/mistakes/${encodeURIComponent(mid)}`, { method: 'DELETE' }),
  getAiSettings: () => req('/api/settings/ai'),
  getPromoQuota: () => req('/api/settings/ai/promo-quota'),
  saveAiSettings: (payload) =>
    req('/api/settings/ai', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  testAiSettings: (payload) =>
    req('/api/settings/ai/test', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  fetchAiModels: (payload) =>
    req('/api/settings/ai/models', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  updateStudent: (id, payload) =>
    req(`/api/students/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  uploadPhotos: (formData) =>
    req('/api/uploads', { method: 'POST', body: formData }),
  rotateUpload: (uploadId, page = 0, angle = 90) =>
    req(`/api/uploads/${encodeURIComponent(uploadId)}/rotate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ page, angle }),
    }),
  getLanInfo: (studentId, port = 8000) =>
    req(`/api/network/lan?student_id=${studentId}&port=${port}`),
  getLatestUpload: (studentId, after = '', subject = '数学') =>
    req(`/api/uploads/latest?student_id=${studentId}&after=${encodeURIComponent(after)}&subject=${encodeURIComponent(subject)}`),
  analyzeUpload: (uploadId, page = null, single = false, deep = false) => {
    const qs = new URLSearchParams()
    if (page != null) qs.set('page', String(page))
    if (single) qs.set('single', 'true')
    if (deep) qs.set('deep', 'true')
    const qstr = qs.toString()
    return req(`/api/uploads/${encodeURIComponent(uploadId)}/analyze${qstr ? `?${qstr}` : ''}`, {
      method: 'POST',
    })
  },
  startAnalyzeUpload: (uploadId, page = null, single = false, deep = false) => {
    const qs = new URLSearchParams()
    if (page != null) qs.set('page', String(page))
    if (single) qs.set('single', 'true')
    if (deep) qs.set('deep', 'true')
    const qstr = qs.toString()
    return req(`/api/uploads/${encodeURIComponent(uploadId)}/analyze-start${qstr ? `?${qstr}` : ''}`, {
      method: 'POST',
      timeoutMs: 15000,
    })
  },
  getUploadStatus: (uploadId) =>
    req(`/api/uploads/${encodeURIComponent(uploadId)}/status`, {
      cache: 'no-store',
      timeoutMs: 12000,
    }),
  confirmUpload: (uploadId, payload) =>
    req(`/api/uploads/${encodeURIComponent(uploadId)}/confirm`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getLicenseStatus: () => req('/api/license/status'),
  activateLicense: (code_or_token, server_url = undefined) =>
    req('/api/license/activate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(server_url ? { code_or_token, server_url } : { code_or_token }),
    }),
  renewLicense: () => req('/api/license/renew', { method: 'POST' }),
  deactivateLicense: () => req('/api/license/deactivate', { method: 'POST' }),
  checkUpdate: () => req('/api/update/check'),
  getUpdateStatus: () => req('/api/update/status'),
  startUpdateDownload: (payload) =>
    req('/api/update/download', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  applyStagedUpdate: () => req('/api/update/apply', { method: 'POST' }),
  importPack: (formData) =>
    req('/api/packs/import', { method: 'POST', body: formData }),
  generatePractice: (kp) =>
    req(`/api/practice/generate?kp=${encodeURIComponent(kp)}`),
  getDailyPlan: (studentId, refresh = false, subject = '数学') =>
    req(`/api/daily-plan?student_id=${studentId}&subject=${encodeURIComponent(subject)}${refresh ? '&refresh=1' : ''}`),
  toggleDailyPlan: (studentId, itemId, done = null, subject = '数学') =>
    req('/api/daily-plan/toggle', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student_id: studentId, item_id: itemId, done, subject }),
    }),
  updateExamDate: (studentId, examDate) =>
    req(`/api/students/${studentId}/exam-date`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ exam_date: examDate }),
    }),
  getWeeklyReport: (studentId, subject = '数学') =>
    req(`/api/weekly-report?student_id=${studentId}&subject=${encodeURIComponent(subject)}`),
  exportBackupUrl: (includeKey = true) =>
    `/api/backup/export?include_key=${includeKey ? 1 : 0}`,
  importBackup: (formData) =>
    req('/api/backup/import', { method: 'POST', body: formData }),
}
