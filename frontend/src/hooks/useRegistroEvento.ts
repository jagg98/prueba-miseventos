import { useCallback, useState } from 'react';

import * as registrosService from '@/services/registrosService';
import { useEventosStore } from '@/store/eventosStore';

export function useRegistroEvento() {
  const [loading, setLoading] = useState(false);
  const invalidateListados = useEventosStore((s) => s.invalidateListados);
  const loadEventoDetalle = useEventosStore((s) => s.loadEventoDetalle);

  const inscribir = useCallback(
    async (eventoId: number) => {
      setLoading(true);
      try {
        const res = await registrosService.registrarEnEvento(eventoId);
        invalidateListados();
        await loadEventoDetalle(eventoId);
        return res;
      } finally {
        setLoading(false);
      }
    },
    [invalidateListados, loadEventoDetalle]
  );

  const cancelar = useCallback(
    async (eventoId: number) => {
      setLoading(true);
      try {
        const res = await registrosService.cancelarRegistroEnEvento(eventoId);
        invalidateListados();
        await loadEventoDetalle(eventoId);
        return res;
      } finally {
        setLoading(false);
      }
    },
    [invalidateListados, loadEventoDetalle]
  );

  return { inscribir, cancelar, loading };
}
