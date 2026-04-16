/**
 * Instancia de Axios configurada para comunicarse con el backend.
 * Intercepta requests para agregar el token JWT y responses para manejar errores 401.
 */
import axios from 'axios';

import { notifySessionInvalidated } from '@/lib/authSessionBridge';
import { isNetworkOrServerUnreachableError } from '@/lib/httpErrors';
import { clearSessionStorage, getToken } from '@/lib/storage';
import { useUiStore } from '@/store/uiStore';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => {
    useUiStore.getState().setApiReachable(true);
    return response;
  },
  (error) => {
    if (isNetworkOrServerUnreachableError(error)) {
      useUiStore.getState().setApiReachable(false);
    }
    if (error.response?.status === 401) {
      clearSessionStorage();
      notifySessionInvalidated();
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
