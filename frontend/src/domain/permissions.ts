import type { Evento } from './schemas/entities.schema';
import type { RolUsuario } from './constants';

/**
 * Puede crear/editar/finalizar eventos o gestionar sesiones (backend: organizador o admin).
 */
export function esOrganizadorOAdmin(rol: RolUsuario): boolean {
  return rol === 'ORGANIZADOR' || rol === 'ADMIN';
}

export function esAdmin(rol: RolUsuario): boolean {
  return rol === 'ADMIN';
}

/**
 * El usuario autenticado puede editar el evento si es el organizador o admin.
 */
export function puedeGestionarEvento(
  usuarioId: number,
  rol: RolUsuario,
  evento: Pick<Evento, 'organizador_id'>
): boolean {
  if (rol === 'ADMIN') return true;
  return rol === 'ORGANIZADOR' && evento.organizador_id === usuarioId;
}
