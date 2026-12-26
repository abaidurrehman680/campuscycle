const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function qs(params = {}) {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '' && v !== 'all') sp.set(k, v);
  });
  const s = sp.toString();
  return s ? `?${s}` : '';
}

async function request(path, options = {}, timeoutMs = 20000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_URL}${path}`, { ...options, signal: ctrl.signal });
    if (!res.ok) throw new Error((await res.text()) || res.statusText);
    const type = res.headers.get('content-type') || '';
    if (type.includes('text/csv')) return res.blob();
    return res.json();
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('Server is waking up or taking too long. Please retry in a few seconds.');
    }
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

async function get(path, params) {
  return request(`${path}${qs(params)}`);
}

async function post(path, body) {
  return request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export const api = {
  health: () => get('/api/health'),
  filters: () => get('/api/filters'),
  kpis: (params) => get('/api/kpis', params),
  records: (params) => get('/api/records', params),
  exportUrl: (params) => `${API_URL}/api/export${qs(params)}`,
  chart: (name, params) => get(`/api/charts/${name}`, params),
  insights: (params) => get('/api/insights', params),
  modelOptions: () => get('/api/model/options'),
  modelMetrics: () => get('/api/model/metrics'),
  holdout: () => get('/api/model/holdout'),
  predict: (body) => post('/api/predict', body),
  compare: (scenario_a, scenario_b) => post('/api/predict/compare', { scenario_a, scenario_b }),
  ragAsk: (question) => post('/api/rag/ask', { question }),
  ragStatus: () => get('/api/rag/status'),
};

export { API_URL };
