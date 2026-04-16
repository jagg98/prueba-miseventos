import { create } from 'zustand';

import { mapAuthResponseToUsuario } from '@/domain/authMappers';
import type { Usuario } from '@/domain/schemas/entities.schema';
import * as authService from '@/services/authService';
import {
  clearSessionStorage,
  getToken,
  getUserSnapshotJson,
  setToken,
  setUserSnapshotJson,
} from '@/lib/storage';
import { useEventosStore } from '@/store/eventosStore';

function readUserFromStorage(): Usuario | null {
  const raw = getUserSnapshotJson();
  if (!raw) return null;
  try {
    return JSON.parse(raw) as Usuario;
  } catch {
    return null;
  }
}

function persistSession(user: Usuario, token: string): void {
  setToken(token);
  setUserSnapshotJson(JSON.stringify(user));
}

function computeInitialAuth(): { user: Usuario | null; isAuthenticated: boolean } {
  const token = getToken();
  const user = readUserFromStorage();
  if (token && user?.id) {
    return { user, isAuthenticated: true };
  }
  if (token || user) {
    clearSessionStorage();
  }
  return { user: null, isAuthenticated: false };
}

const initial = computeInitialAuth();

function resetEventosDelUsuarioAnterior(): void {
  useEventosStore.getState().resetListadosEventos();
}

export interface AuthStoreState {
  user: Usuario | null;
  isAuthenticated: boolean;
  /** Limpia estado en memoria (el 401 ya borró storage vía api). */
  clearSession: () => void;
  login: (body: authService.LoginBody) => Promise<void>;
  register: (body: authService.RegisterBody) => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthStoreState>((set) => ({
  user: initial.user,
  isAuthenticated: initial.isAuthenticated,

  clearSession: () => {
    resetEventosDelUsuarioAnterior();
    set({ user: null, isAuthenticated: false });
  },

  login: async (body) => {
    const auth = await authService.login(body);
    const user = mapAuthResponseToUsuario(auth);
    resetEventosDelUsuarioAnterior();
    persistSession(user, auth.access_token);
    set({ user, isAuthenticated: true });
  },

  register: async (body) => {
    const auth = await authService.register(body);
    const user = mapAuthResponseToUsuario(auth);
    resetEventosDelUsuarioAnterior();
    persistSession(user, auth.access_token);
    set({ user, isAuthenticated: true });
  },

  logout: () => {
    clearSessionStorage();
    resetEventosDelUsuarioAnterior();
    set({ user: null, isAuthenticated: false });
  },
}));
