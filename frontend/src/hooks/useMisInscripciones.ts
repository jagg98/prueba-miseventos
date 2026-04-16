import { useEventosStore } from '@/store/eventosStore';
import type { ListadoEventosParams } from '@/services/eventosService';

/**
 * Eventos donde el usuario tiene inscripción (GET /api/eventos/inscritos).
 */
export function useMisInscripciones() {
  const inscritos = useEventosStore((s) => s.inscritos);
  const loadInscritos = useEventosStore((s) => s.loadInscritos);
  const lastParams = useEventosStore((s) => s.lastInscritosParams);

  const refetch = (params?: ListadoEventosParams) => loadInscritos(params ?? lastParams);

  return { data: inscritos, refetch, lastParams };
}
