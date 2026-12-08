import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const BACKEND_ORIGIN = API_URL.replace(/\/api\/v1\/?$/, '');

export function resolveAssetUrl(path) {
  if (!path) return '';
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:')) {
    return path;
  }
  return `${BACKEND_ORIGIN}${path.startsWith('/') ? '' : '/'}${path}`;
}

const api = axios.create({
  baseURL: API_URL,
  timeout: 25000,
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('oryza_access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      const currentPath = window.location.pathname;
      if (!currentPath.startsWith('/login') && !currentPath.startsWith('/recover-password')) {
        localStorage.removeItem('oryza_access_token');
        localStorage.removeItem('oryza_refresh_token');
        localStorage.removeItem('oryza_user');
        window.dispatchEvent(new Event('oryza:unauthorized'));
      }
    }
    const message =
      error?.response?.data?.detail ||
      error?.message ||
      'Ocurrió un error al comunicarse con el servidor.';
    return Promise.reject({ ...error, friendlyMessage: message });
  }
);

export const authApi = {
  login: (payload) => api.post('/auth/login', payload),
  me: () => api.get('/auth/me'),
  recoverPassword: (payload) => api.post('/auth/recover-password', payload),
  resetPassword: (payload) => api.post('/auth/reset-password', payload),
};

export const dashboardApi = {
  admin: (params) => api.get('/dashboard/admin', { params }),
  farmer: (params) => api.get('/dashboard/farmer', { params }),
};

export const farmersApi = {
  list: (params) => api.get('/farmers', { params }),
  create: (payload) => api.post('/farmers', payload),
  update: (id, payload) => api.put(`/farmers/${id}`, payload),
  remove: (id) => api.delete(`/farmers/${id}`),
};

export const plotsApi = {
  list: (params) => api.get('/plots', { params }),
  create: (payload) => api.post('/plots', payload),
  update: (id, payload) => api.put(`/plots/${id}`, payload),
  remove: (id) => api.delete(`/plots/${id}`),
};

export const cropsApi = {
  list: (params) => api.get('/crops', { params }),
  create: (payload) => api.post('/crops', payload),
  update: (id, payload) => api.put(`/crops/${id}`, payload),
  remove: (id) => api.delete(`/crops/${id}`),
};

export const devicesApi = {
  list: (params) => api.get('/devices', { params }),
  create: (payload) => api.post('/devices', payload),
  update: (id, payload) => api.put(`/devices/${id}`, payload),
  updateSensor: (sensorId, payload) => api.put(`/devices/sensors/${sensorId}`, payload),
  remove: (id) => api.delete(`/devices/${id}`),
};

export const telemetryApi = {
  readings: (params) => api.get('/telemetry/readings', { params }),
  simulate: (payload) => api.post('/telemetry/simulate', payload),
};

export const diagnosisApi = {
  demoSamples: () => api.get('/diagnosis/demo-samples'),
  inspections: (params) => api.get('/diagnosis/inspections', { params }),
  inspect: (formData) =>
    api.post('/diagnosis/inspect', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
};

export const catalogApi = {
  diseases: (params) => api.get('/catalog/diseases', { params }),
  createDisease: (payload) => api.post('/catalog/diseases', payload),
  updateDisease: (id, payload) => api.put(`/catalog/diseases/${id}`, payload),
  deleteDisease: (id) => api.delete(`/catalog/diseases/${id}`),
  pests: (params) => api.get('/catalog/pests', { params }),
  createPest: (payload) => api.post('/catalog/pests', payload),
  updatePest: (id, payload) => api.put(`/catalog/pests/${id}`, payload),
  deletePest: (id) => api.delete(`/catalog/pests/${id}`),
};

export const alertsApi = {
  list: (params) => api.get('/alerts', { params }),
  markRead: (id) => api.patch(`/alerts/${id}/read`),
  resolve: (id) => api.patch(`/alerts/${id}/resolve`),
};

export const reportsApi = {
  list: (params) => api.get('/reports', { params }),
  generate: (payload) => api.post('/reports/generate', payload),
  downloadBlob: (id) => api.get(`/reports/${id}/download`, { responseType: 'blob' }),
  remove: (id) => api.delete(`/reports/${id}`),
};

export default api;
