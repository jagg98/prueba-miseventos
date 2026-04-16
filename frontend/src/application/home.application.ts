import { useEventosStore } from '@/store/eventosStore';

/**
 * Orquesta las tres cargas del hub Home (catálogo, organizo, inscritos).
 */
export async function cargarHomeDatos(): Promise<void> {
  const { loadCatalogo, loadOrganizo, loadInscritos } = useEventosStore.getState();
  await Promise.all([loadCatalogo(), loadOrganizo(), loadInscritos()]);
}
