import { useEventosStore } from '@/store/eventosStore';
import type { ListadoEventosParams } from '@/services/eventosService';

export function useMisEventosOrganizo() {
  const organizo = useEventosStore((s) => s.organizo);
  const loadOrganizo = useEventosStore((s) => s.loadOrganizo);
  const lastParams = useEventosStore((s) => s.lastOrganizoParams);

  const refetch = (params?: ListadoEventosParams) => loadOrganizo(params ?? lastParams);

  return { data: organizo, refetch, lastParams };
}
