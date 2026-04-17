import { parseApi } from '@/domain/parse';
import type { Evento } from '@/domain/schemas/entities.schema';
import { eventoSchema } from '@/domain/schemas/entities.schema';
import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import { createPaginatedSchema } from '@/domain/schemas/pagination.schema';
import {
  eventoCancelarResponseSchema,
  eventoCreateResponseSchema,
  eventoDeleteResponseSchema,
  eventoFinalizarResponseSchema,
  eventoPublicarResponseSchema,
  eventoUpdateResponseSchema,
} from '@/domain/schemas/responses.schema';

import api from './api';

const paginatedEventos = createPaginatedSchema(eventoSchema);

export interface ListadoEventosParams {
  page?: number;
  /** Ítems por página (máximo del API: `PAGE_LIMIT_MAX` en `@/domain/constants`). */
  limit?: number;
  /** Búsqueda por nombre (coincidencia parcial, backend). */
  nombre?: string;
}

export interface CrearEventoBody {
  nombre: string;
  descripcion?: string | null;
  fecha_inicio: string;
  fecha_fin: string;
  capacidad_maxima: number;
  estado?: string | null;
}

export type ActualizarEventoBody = {
  nombre?: string;
  descripcion?: string | null;
  fecha_inicio?: string;
  fecha_fin?: string;
  capacidad_maxima?: number;
};

export async function crearEvento(body: CrearEventoBody) {
  const { data } = await api.post<unknown>('/api/eventos/', body);
  return parseApi(eventoCreateResponseSchema, data, 'POST /api/eventos');
}

export async function listarEventos(params: ListadoEventosParams = {}): Promise<PaginatedResponse<Evento>> {
  const { data } = await api.get<unknown>('/api/eventos/', { params });
  return parseApi(paginatedEventos, data, 'GET /api/eventos');
}

export async function listarMisEventosOrganizo(
  params: ListadoEventosParams = {}
): Promise<PaginatedResponse<Evento>> {
  const { data } = await api.get<unknown>('/api/eventos/mis', { params });
  return parseApi(paginatedEventos, data, 'GET /api/eventos/mis');
}

export async function listarEventosInscritos(
  params: ListadoEventosParams = {}
): Promise<PaginatedResponse<Evento>> {
  const { data } = await api.get<unknown>('/api/eventos/inscritos', { params });
  return parseApi(paginatedEventos, data, 'GET /api/eventos/inscritos');
}

export async function obtenerEvento(eventoId: number): Promise<Evento> {
  const { data } = await api.get<unknown>(`/api/eventos/${eventoId}`);
  return parseApi(eventoSchema, data, 'GET /api/eventos/:id');
}

export async function actualizarEvento(eventoId: number, body: ActualizarEventoBody) {
  const { data } = await api.put<unknown>(`/api/eventos/${eventoId}`, body);
  return parseApi(eventoUpdateResponseSchema, data, 'PUT /api/eventos/:id');
}

export async function eliminarEvento(eventoId: number) {
  const { data } = await api.delete<unknown>(`/api/eventos/${eventoId}`);
  return parseApi(eventoDeleteResponseSchema, data, 'DELETE /api/eventos/:id');
}

export async function finalizarEvento(eventoId: number) {
  const { data } = await api.post<unknown>(`/api/eventos/${eventoId}/finalizar`);
  return parseApi(eventoFinalizarResponseSchema, data, 'POST /api/eventos/.../finalizar');
}

export async function cancelarEvento(eventoId: number) {
  const { data } = await api.post<unknown>(`/api/eventos/${eventoId}/cancelar`);
  return parseApi(eventoCancelarResponseSchema, data, 'POST /api/eventos/.../cancelar');
}

export async function publicarEvento(eventoId: number) {
  const { data } = await api.post<unknown>(`/api/eventos/${eventoId}/publicar`);
  return parseApi(eventoPublicarResponseSchema, data, 'POST /api/eventos/.../publicar');
}
