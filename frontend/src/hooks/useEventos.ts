import { useEventosStore } from '@/store/eventosStore';

export function useEventos() {
  const catalogo = useEventosStore((s) => s.catalogo);
  const organizo = useEventosStore((s) => s.organizo);
  const inscritos = useEventosStore((s) => s.inscritos);
  const loadingHome = useEventosStore((s) => s.loadingHome);
  const error = useEventosStore((s) => s.error);
  const loadHome = useEventosStore((s) => s.loadHome);
  const loadCatalogo = useEventosStore((s) => s.loadCatalogo);
  const loadOrganizo = useEventosStore((s) => s.loadOrganizo);
  const loadInscritos = useEventosStore((s) => s.loadInscritos);
  const invalidateListados = useEventosStore((s) => s.invalidateListados);

  return {
    catalogo,
    organizo,
    inscritos,
    loadingHome,
    error,
    loadHome,
    loadCatalogo,
    loadOrganizo,
    loadInscritos,
    invalidateListados,
  };
}
