import { useCallback, useState } from 'react';

import * as sesionesService from '@/services/sesionesService';

interface UseAsistenciaSesionOptions {
  /** Tras mutación (p. ej. refrescar lista de sesiones). */
  onSuccess?: () => void;
}

export function useAsistenciaSesion(options: UseAsistenciaSesionOptions = {}) {
  const { onSuccess } = options;
  const [loading, setLoading] = useState(false);

  const registrar = useCallback(
    async (sesionId: number) => {
      setLoading(true);
      try {
        const res = await sesionesService.registrarAsistencia(sesionId);
        onSuccess?.();
        return res;
      } finally {
        setLoading(false);
      }
    },
    [onSuccess]
  );

  const cancelar = useCallback(
    async (sesionId: number) => {
      setLoading(true);
      try {
        const res = await sesionesService.cancelarAsistencia(sesionId);
        onSuccess?.();
        return res;
      } finally {
        setLoading(false);
      }
    },
    [onSuccess]
  );

  return { registrar, cancelar, loading };
}
