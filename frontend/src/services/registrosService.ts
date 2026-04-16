import { PAGE_LIMIT_MAX } from '@/domain/constants';
import { parseApi } from '@/domain/parse';
import type { Evento } from '@/domain/schemas/entities.schema';
import { eventoSchema } from '@/domain/schemas/entities.schema';
import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import { createPaginatedSchema } from '@/domain/schemas/pagination.schema';
import {
  cancelarRegistroResponseSchema,
  registrarEventoResponseSchema,
} from '@/domain/schemas/responses.schema';

import api from './api';

const paginatedEventos = createPaginatedSchema(eventoSchema);

export interface MisEventosParams {
  page?: number;
  /** Debe ser ≤ {@link PAGE_LIMIT_MAX}. */
  limit?: number;
  nombre?: string;
}

/** GET /api/mis-eventos — mismos datos que inscritos. */
export async function listarMisInscripciones(
  params: MisEventosParams = {}
): Promise<PaginatedResponse<Evento>> {
  const { data } = await api.get<unknown>('/api/mis-eventos', { params });
  return parseApi(paginatedEventos, data, 'GET /api/mis-eventos');
}

/**
 * Indica si el usuario actual figura inscrito en el evento dado.
 * Pagina con `limit` máximo permitido hasta encontrar el id o agotar resultados.
 */
export async function estaInscritoEnEvento(eventoId: number): Promise<boolean> {
  const limit = PAGE_LIMIT_MAX;
  let page = 1;
  for (;;) {
    const r = await listarMisInscripciones({ page, limit });
    if (r.items.some((e) => e.id === eventoId)) return true;
    if (!r.has_next || r.items.length === 0) return false;
    page += 1;
  }
}

export async function registrarEnEvento(eventoId: number) {
  const { data } = await api.post<unknown>(`/api/eventos/${eventoId}/registrar`);
  return parseApi(registrarEventoResponseSchema, data, 'POST .../registrar');
}

export async function cancelarRegistroEnEvento(eventoId: number) {
  const { data } = await api.delete<unknown>(`/api/eventos/${eventoId}/registrar`);
  return parseApi(cancelarRegistroResponseSchema, data, 'DELETE .../registrar');
}
