import axios from 'axios';
import { useAuthStore } from '@/store/useAuthStore';

export const api = axios.create({
  // Domyślny adres lokalnego serwera FastAPI
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
  // To ustawienie usuwa nawiasy [] z parametrów wysyłanych jako tablice
  paramsSerializer: {
    indexes: null,
  },
});

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const requestUrl = error?.config?.url || '';
    const isAuthRequest =
      requestUrl.includes('/auth/login') ||
      requestUrl.includes('/auth/register');

    if (error?.response?.status === 401 && !isAuthRequest) {
      useAuthStore.getState().logout();
    }

    return Promise.reject(error);
  }
);