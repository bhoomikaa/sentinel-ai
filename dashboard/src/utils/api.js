const API_BASE = import.meta.env.VITE_API_URL || ''

export async function fetchApi(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

export const api = {
  getHealth: () => fetchApi('/api/health'),
  getServers: () => fetchApi('/api/metrics/servers'),
  getServerMetrics: (id, limit = 200) => fetchApi(`/api/metrics/${id}?limit=${limit}`),
  getAnomalies: (params = {}) => {
    const qs = new URLSearchParams(params).toString()
    return fetchApi(`/api/anomalies${qs ? '?' + qs : ''}`)
  },
  getRootCause: (id) => fetchApi(`/api/anomalies/${id}/root-cause`),
  postForecast: (body) => fetchApi('/api/forecast', { method: 'POST', body: JSON.stringify(body) }),
  postSearch: (body) => fetchApi('/api/search', { method: 'POST', body: JSON.stringify(body) }),
  getSimilar: (id) => fetchApi(`/api/search/similar/${id}`),
  getModels: () => fetchApi('/api/models'),
  getPipeline: () => fetchApi('/api/pipeline'),
}
