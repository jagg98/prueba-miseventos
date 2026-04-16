import { parseApi } from '@/domain/parse';
import {
  cambioRolUsuarioResponseSchema,
  inactivarUsuarioResponseSchema,
  usuarioResponseSchema,
} from '@/domain/schemas/responses.schema';
import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import { createPaginatedSchema } from '@/domain/schemas/pagination.schema';
import type { Usuario } from '@/domain/schemas/entities.schema';

import api from './api';

const paginatedUsuarios = createPaginatedSchema(usuarioResponseSchema);

export interface ListarUsuariosParams {
  page?: number;
  /** Ítems por página (máximo del API: `PAGE_LIMIT_MAX` en `@/domain/constants`). */
  limit?: number;
}

export async function listarUsuarios(
  params: ListarUsuariosParams = {}
): Promise<PaginatedResponse<Usuario>> {
  const { data } = await api.get<unknown>('/api/usuarios', { params });
  return parseApi(paginatedUsuarios, data, 'GET /api/usuarios');
}

export async function cambiarRol(usuarioId: number, rol: Usuario['rol']) {
  const { data } = await api.put<unknown>(`/api/usuarios/${usuarioId}/rol`, { rol });
  return parseApi(cambioRolUsuarioResponseSchema, data, 'PUT /api/usuarios/.../rol');
}

export async function inactivarUsuario(usuarioId: number) {
  const { data } = await api.put<unknown>(`/api/usuarios/${usuarioId}/inactivar`);
  return parseApi(inactivarUsuarioResponseSchema, data, 'PUT /api/usuarios/.../inactivar');
}
