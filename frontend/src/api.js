async function req(url, opts = {}) {
  const res = await fetch(url, opts)
  const text = await res.text()
  let data = {}
  try {
    data = text ? JSON.parse(text) : {}
  } catch {
    data = { detail: text }
  }
  if (!res.ok) {
    throw new Error(data.detail || data.message || `HTTP ${res.status}`)
  }
  return data
}

export const api = {
  bootstrap: (studentId) =>
    req(`/api/bootstrap${studentId ? `?student_id=${studentId}` : ''}`),
  listKnowledge: (ck, studentId) =>
    req(`/api/knowledge?curriculum_key=${encodeURIComponent(ck)}&student_id=${studentId}`),
  getKnowledge: (kp, ck, studentId) =>
    req(`/api/knowledge/${encodeURIComponent(kp)}?curriculum_key=${encodeURIComponent(ck)}&student_id=${studentId}`),
  listModels: (ck) =>
    req(`/api/models?curriculum_key=${encodeURIComponent(ck)}`),
  searchQuestions: (params) => {
    const qs = new URLSearchParams(params).toString()
    return req(`/api/questions?${qs}`)
  },
  listMistakes: (studentId) =>
    req(`/api/mistakes?student_id=${studentId}`),
  getExamMap: (studentId) =>
    req(`/api/exam-map?student_id=${studentId}`),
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
  getLanInfo: (studentId, port = 8000) =>
    req(`/api/network/lan?student_id=${studentId}&port=${port}`),
  getLatestUpload: (studentId, after = '') =>
    req(`/api/uploads/latest?student_id=${studentId}&after=${encodeURIComponent(after)}`),
  analyzeUpload: (uploadId, page = null) =>
    req(
      `/api/uploads/${encodeURIComponent(uploadId)}/analyze${page != null ? `?page=${encodeURIComponent(page)}` : ''}`,
      { method: 'POST' },
    ),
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
  getDailyPlan: (studentId, refresh = false) =>
    req(`/api/daily-plan?student_id=${studentId}${refresh ? '&refresh=1' : ''}`),
  toggleDailyPlan: (studentId, itemId, done = null) =>
    req('/api/daily-plan/toggle', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student_id: studentId, item_id: itemId, done }),
    }),
  updateExamDate: (studentId, examDate) =>
    req(`/api/students/${studentId}/exam-date`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ exam_date: examDate }),
    }),
  getWeeklyReport: (studentId) =>
    req(`/api/weekly-report?student_id=${studentId}`),
  exportBackupUrl: (includeKey = true) =>
    `/api/backup/export?include_key=${includeKey ? 1 : 0}`,
  importBackup: (formData) =>
    req('/api/backup/import', { method: 'POST', body: formData }),
}
