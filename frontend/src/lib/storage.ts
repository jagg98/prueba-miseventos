/**
 * Claves y acceso al almacenamiento local (misma convención que el interceptor de Axios).
 */
export const STORAGE_KEYS = {
  /** JWT para header Authorization (legado + api.ts). */
  TOKEN: 'token',
  /** Snapshot JSON del usuario autenticado (sesión cliente). */
  USER: 'mis_eventos_user',
} as const;

export function getToken(): string | null {
  return localStorage.getItem(STORAGE_KEYS.TOKEN);
}

export function setToken(token: string): void {
  localStorage.setItem(STORAGE_KEYS.TOKEN, token);
}

export function clearToken(): void {
  localStorage.removeItem(STORAGE_KEYS.TOKEN);
}

export function getUserSnapshotJson(): string | null {
  return localStorage.getItem(STORAGE_KEYS.USER);
}

export function setUserSnapshotJson(json: string): void {
  localStorage.setItem(STORAGE_KEYS.USER, json);
}

export function clearUserSnapshot(): void {
  localStorage.removeItem(STORAGE_KEYS.USER);
}

export function clearSessionStorage(): void {
  clearToken();
  clearUserSnapshot();
}
