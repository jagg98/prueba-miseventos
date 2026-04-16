/**
 * Valores alineados con el backend (Pydantic / dominio Python).
 */

/** Máximo `limit` en listados paginados (`Query`/`PaginationInputDTO`, típ. `le=100`). */
export const PAGE_LIMIT_MAX = 100;

export const ROLES = ['ORGANIZADOR', 'ASISTENTE', 'ADMIN'] as const;
export type RolUsuario = (typeof ROLES)[number];

export const ESTADOS_EVENTO = [
  'BORRADOR',
  'PUBLICADO',
  'CANCELADO',
  'FINALIZADO',
] as const;
export type EstadoEvento = (typeof ESTADOS_EVENTO)[number];
