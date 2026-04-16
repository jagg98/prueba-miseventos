import { parseApi } from '@/domain/parse';
import type { Sesion } from '@/domain/schemas/entities.schema';
import { sesionSchema } from '@/domain/schemas/entities.schema';
import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import { createPaginatedSchema } from '@/domain/schemas/pagination.schema';
import {
  asistenciaSesionResponseSchema,
  cancelarAsistenciaSesionResponseSchema,
  sesionCreateResponseSchema,
  sesionDeleteResponseSchema,
} from '@/domain/schemas/responses.schema';

import api from './api';

const paginatedSesiones = createPaginatedSchema(sesionSchema);

export interface ListarSesionesParams {
  page?: number;
  /** Ítems por página (máximo del API: `PAGE_LIMIT_MAX` en `@/domain/constants`). */
  limit?: number;
}

export interface CrearSesionBody {
  nombre: string;
  ponente: string;
  hora_inicio: string;
  hora_fin: string;
  capacidad_maxima: number;
  sala: string;
}

export type ActualizarSesionBody = Partial<CrearSesionBody>;

export async function crearSesion(eventoId: number, body: CrearSesionBody) {
  const { data } = await api.post<unknown>(`/api/eventos/${eventoId}/sesiones`, body);
  return parseApi(sesionCreateResponseSchema, data, 'POST .../sesiones');
}

export async function listarSesionesPorEvento(
  eventoId: number,
  params: ListarSesionesParams = {}
): Promise<PaginatedResponse<Sesion>> {
  const { data } = await api.get<unknown>(`/api/eventos/${eventoId}/sesiones`, { params });
  return parseApi(paginatedSesiones, data, 'GET .../sesiones');
}

export async function obtenerSesion(sesionId: number): Promise<Sesion> {
  const { data } = await api.get<unknown>(`/api/sesiones/${sesionId}`);
  return parseApi(sesionSchema, data, 'GET /api/sesiones/:id');
}

export async function eliminarSesion(sesionId: number) {
  const { data } = await api.delete<unknown>(`/api/sesiones/${sesionId}`);
  return parseApi(sesionDeleteResponseSchema, data, 'DELETE /api/sesiones/:id');
}

export async function registrarAsistencia(sesionId: number) {
  const { data } = await api.post<unknown>(`/api/sesiones/${sesionId}/asistir`);
  return parseApi(asistenciaSesionResponseSchema, data, 'POST .../asistir');
}

export async function cancelarAsistencia(sesionId: number) {
  const { data } = await api.delete<unknown>(`/api/sesiones/${sesionId}/asistir`);
  return parseApi(cancelarAsistenciaSesionResponseSchema, data, 'DELETE .../asistir');
}
