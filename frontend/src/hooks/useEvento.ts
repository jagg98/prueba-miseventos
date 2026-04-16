import { useEffect } from 'react';

import { useEventosStore } from '@/store/eventosStore';

export function useEvento(eventoId: number | undefined) {
  const eventoDetalle = useEventosStore((s) => s.eventoDetalle);
  const loadingDetalle = useEventosStore((s) => s.loadingDetalle);
  const error = useEventosStore((s) => s.error);
  const loadEventoDetalle = useEventosStore((s) => s.loadEventoDetalle);
  const clearEventoDetalle = useEventosStore((s) => s.clearEventoDetalle);

  useEffect(() => {
    if (eventoId == null || Number.isNaN(eventoId)) {
      clearEventoDetalle();
      return;
    }
    void loadEventoDetalle(eventoId);
    return () => {
      clearEventoDetalle();
    };
  }, [eventoId, loadEventoDetalle, clearEventoDetalle]);

  return { evento: eventoDetalle, loading: loadingDetalle, error };
}
