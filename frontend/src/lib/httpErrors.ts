import axios, { type AxiosError } from 'axios';

export function isAxiosForbidden(error: unknown): boolean {
  return axios.isAxiosError(error) && error.response?.status === 403;
}

/**
 * Error típico cuando el backend no está levantado, hay cortafuegos, o timeout sin respuesta HTTP.
 * No incluye 401/403/500: en esos casos el servidor sí respondió.
 */
export function isNetworkOrServerUnreachableError(error: unknown): boolean {
  if (!axios.isAxiosError(error)) {
    return false;
  }
  const ax = error as AxiosError;
  if (ax.response) {
    return false;
  }
  const code = ax.code;
  if (code === 'ERR_NETWORK' || code === 'ECONNABORTED' || code === 'ETIMEDOUT') {
    return true;
  }
  if (ax.request && !ax.response) {
    return true;
  }
  return false;
}

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const ax = error as AxiosError<{ detail?: unknown }>;
    if (isNetworkOrServerUnreachableError(error)) {
      return 'No se pudo conectar con el servidor. Comprobá que el API esté en marcha.';
    }
    const d = ax.response?.data?.detail;
    if (typeof d === 'string') return d;
    if (Array.isArray(d)) {
      return d.map((x) => (typeof x === 'object' && x && 'msg' in x ? String((x as { msg: string }).msg) : String(x))).join('. ');
    }
    if (ax.message) return ax.message;
  }
  if (error instanceof Error) return error.message;
  return 'Ocurrió un error inesperado.';
}
