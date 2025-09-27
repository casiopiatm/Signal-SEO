import axios from 'axios';
import { LoginRequest, RegisterRequest, TokenResponse, Project, Crawl, CrawlReport, Issue, PageDetail } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8080';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: async (data: LoginRequest): Promise<TokenResponse> => {
    const response = await api.post('/api/auth/login', data);
    return response.data;
  },
  register: async (data: RegisterRequest): Promise<any> => {
    const response = await api.post('/api/auth/register', data);
    return response.data;
  },
};

export const projectsAPI = {
  getAll: async (): Promise<Project[]> => {
    const response = await api.get('/api/projects');
    return response.data;
  },
  getById: async (id: number): Promise<Project> => {
    const response = await api.get(`/api/projects/${id}`);
    return response.data;
  },
  create: async (data: Partial<Project>): Promise<Project> => {
    const response = await api.post('/api/projects', data);
    return response.data;
  },
  update: async (id: number, data: Partial<Project>): Promise<Project> => {
    const response = await api.put(`/api/projects/${id}`, data);
    return response.data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/api/projects/${id}`);
  },
  startCrawl: async (id: number): Promise<Crawl> => {
    const response = await api.post(`/api/projects/${id}/crawl`);
    return response.data;
  },
  getLatestCrawl: async (id: number): Promise<Crawl> => {
    const response = await api.get(`/api/projects/${id}/latest-crawl`);
    return response.data;
  },
};

export const crawlsAPI = {
  getStatus: async (id: number): Promise<Crawl> => {
    const response = await api.get(`/api/crawls/${id}`);
    return response.data;
  },
  getReport: async (id: number): Promise<CrawlReport> => {
    const response = await api.get(`/api/crawls/${id}/report`);
    return response.data;
  },
  getIssues: async (id: number, severity?: string): Promise<Issue[]> => {
    const params = severity ? { severity } : {};
    const response = await api.get(`/api/crawls/${id}/issues`, { params });
    return response.data;
  },
  getPages: async (id: number): Promise<PageDetail[]> => {
    const response = await api.get(`/api/crawls/${id}/pages`);
    return response.data;
  },
  getStatistics: async (id: number): Promise<any> => {
    const response = await api.get(`/api/crawls/${id}/statistics`);
    return response.data;
  },
};

export default api;