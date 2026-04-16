import axios from 'axios';
import { create } from 'zustand';

import type { Evento } from '@/domain/schemas/entities.schema';
import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import { getErrorMessage } from '@/lib/httpErrors';
import * as eventosService from '@/services/eventosService';
import type { ListadoEventosParams } from '@/services/eventosService';

const defaultParams: ListadoEventosParams = { page: 1, limit: 10 };

/** Lista vacía coherente con la paginación del backend (sin datos fantasía de otra sesión). */
function emptyPaginated(page: number, limit: number): PaginatedResponse<Evento> {
  return {
    items: [],
    total: 0,
    page,
    limit,
    pages: 1,
    has_previous: false,
    has_next: false,
  };
}

export interface EventosStoreState {
  catalogo: PaginatedResponse<Evento> | null;
  organizo: PaginatedResponse<Evento> | null;
  inscritos: PaginatedResponse<Evento> | null;
  eventoDetalle: Evento | null;
  loadingHome: boolean;
  loadingDetalle: boolean;
  error: string | null;

  lastCatalogoParams: ListadoEventosParams;
  lastOrganizoParams: ListadoEventosParams;
  lastInscritosParams: ListadoEventosParams;

  loadCatalogo: (params?: ListadoEventosParams) => Promise<void>;
  loadOrganizo: (params?: ListadoEventosParams) => Promise<void>;
  loadInscritos: (params?: ListadoEventosParams) => Promise<void>;
  loadHome: () => Promise<void>;
  loadEventoDetalle: (id: number) => Promise<void>;
  clearEventoDetalle: () => void;
  invalidateListados: () => void;
  /** Llamar al iniciar/cerrar sesión para no mostrar listados de otro usuario. */
  resetListadosEventos: () => void;
}

export const useEventosStore = create<EventosStoreState>((set, get) => ({
  catalogo: null,
  organizo: null,
  inscritos: null,
  eventoDetalle: null,
  loadingHome: false,
  loadingDetalle: false,
  error: null,

  lastCatalogoParams: defaultParams,
  lastOrganizoParams: defaultParams,
  lastInscritosParams: defaultParams,

  loadCatalogo: async (params = defaultParams) => {
    set({ error: null, lastCatalogoParams: { ...defaultParams, ...params } });
    try {
      const catalogo = await eventosService.listarEventos({ ...defaultParams, ...params });
      set({ catalogo });
    } catch (e) {
      const msg = getErrorMessage(e);
      set({ error: msg });
      throw e;
    }
  },

  loadOrganizo: async (params = defaultParams) => {
    const merged = { ...defaultParams, ...params };
    set({ error: null, lastOrganizoParams: merged });
    try {
      const organizo = await eventosService.listarMisEventosOrganizo(merged);
      set({ organizo });
    } catch (e) {
      /** ASISTENTE u otros sin permiso: no dejar datos viejos en pantalla. */
      if (axios.isAxiosError(e) && e.response?.status === 403) {
        set({
          organizo: emptyPaginated(merged.page ?? 1, merged.limit ?? 10),
          error: null,
        });
        return;
      }
      const msg = getErrorMessage(e);
      set({ error: msg });
      throw e;
    }
  },

  loadInscritos: async (params = defaultParams) => {
    set({ error: null, lastInscritosParams: { ...defaultParams, ...params } });
    try {
      const inscritos = await eventosService.listarEventosInscritos({
        ...defaultParams,
        ...params,
      });
      set({ inscritos });
    } catch (e) {
      const msg = getErrorMessage(e);
      set({ error: msg });
      throw e;
    }
  },

  loadHome: async () => {
    set({ loadingHome: true, error: null });
    try {
      const results = await Promise.allSettled([
        get().loadCatalogo(get().lastCatalogoParams),
        get().loadOrganizo(get().lastOrganizoParams),
        get().loadInscritos(get().lastInscritosParams),
      ]);
      const rejected = results.find((r): r is PromiseRejectedResult => r.status === 'rejected');
      if (rejected) {
        set({ error: getErrorMessage(rejected.reason) });
      }
    } finally {
      set({ loadingHome: false });
    }
  },

  loadEventoDetalle: async (id: number) => {
    set({ loadingDetalle: true, error: null });
    try {
      const eventoDetalle = await eventosService.obtenerEvento(id);
      set({ eventoDetalle });
    } catch (e) {
      const msg = getErrorMessage(e);
      set({ error: msg, eventoDetalle: null });
      throw e;
    } finally {
      set({ loadingDetalle: false });
    }
  },

  clearEventoDetalle: () => set({ eventoDetalle: null }),

  invalidateListados: () => {
    const { lastCatalogoParams, lastOrganizoParams, lastInscritosParams } = get();
    void Promise.allSettled([
      get().loadCatalogo(lastCatalogoParams),
      get().loadOrganizo(lastOrganizoParams),
      get().loadInscritos(lastInscritosParams),
    ]);
  },

  resetListadosEventos: () =>
    set({
      catalogo: null,
      organizo: null,
      inscritos: null,
      eventoDetalle: null,
      error: null,
      lastCatalogoParams: defaultParams,
      lastOrganizoParams: defaultParams,
      lastInscritosParams: defaultParams,
    }),
}));
