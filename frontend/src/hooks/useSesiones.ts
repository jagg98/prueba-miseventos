import { useCallback, useEffect, useState } from 'react';

import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import type { Sesion } from '@/domain/schemas/entities.schema';
import * as sesionesService from '@/services/sesionesService';

export function useSesiones(eventoId: number | undefined) {
  const [data, setData] = useState<PaginatedResponse<Sesion> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchSesiones = useCallback(
    async (params?: sesionesService.ListarSesionesParams) => {
      if (eventoId == null || Number.isNaN(eventoId)) {
        setData(null);
        return;
      }
      setLoading(true);
      setError(null);
      try {
        const res = await sesionesService.listarSesionesPorEvento(eventoId, params);
        setData(res);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Error al cargar sesiones');
        setData(null);
      } finally {
        setLoading(false);
      }
    },
    [eventoId]
  );

  useEffect(() => {
    void fetchSesiones({ page: 1, limit: 50 });
  }, [fetchSesiones]);

  return { data, loading, error, refetch: fetchSesiones };
}
