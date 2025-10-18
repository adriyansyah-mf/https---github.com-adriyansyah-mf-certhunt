import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: (data: { email: string; username: string; password: string }) =>
    api.post('/auth/register', data),

  login: (data: { email: string; password: string }) =>
    api.post('/auth/login/json', data),

  getMe: () => api.get('/auth/me'),
};

// Search API
export const searchAPI = {
  search: (query: {
    query: string;
    page?: number;
    page_size?: number;
    sort_by?: string;
    sort_order?: string;
  }) => api.post('/search', query),

  getHistory: (limit?: number) => api.get(`/search/history?limit=${limit || 20}`),
};

// Certificates API
export const certificatesAPI = {
  getLatest: (limit?: number) =>
    api.get(`/certificates/latest?limit=${limit || 50}`),

  getStats: () => api.get('/certificates/stats'),

  getById: (id: number) => api.get(`/certificates/${id}`),
};
