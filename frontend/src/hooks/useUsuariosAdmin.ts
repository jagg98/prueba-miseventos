import { useCallback, useState } from 'react';

import type { Usuario } from '@/domain/schemas/entities.schema';
import type { PaginatedResponse } from '@/domain/schemas/pagination.schema';
import { getErrorMessage } from '@/lib/httpErrors';
import * as usuariosService from '@/services/usuariosService';

export function useUsuariosAdmin() {
  const [data, setData] = useState<PaginatedResponse<Usuario> | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchUsuarios = useCallback(async (params?: usuariosService.ListarUsuariosParams) => {
    setLoading(true);
    setError(null);
    try {
      const res = await usuariosService.listarUsuarios(params);
      setData(res);
      return res;
    } catch (e) {
      const msg = getErrorMessage(e);
      setError(msg);
      throw e;
    } finally {
      setLoading(false);
    }
  }, []);

  const cambiarRol = useCallback(
    async (usuarioId: number, rol: Usuario['rol']) => {
      const res = await usuariosService.cambiarRol(usuarioId, rol);
      await fetchUsuarios();
      return res;
    },
    [fetchUsuarios]
  );

  const inactivar = useCallback(
    async (usuarioId: number) => {
      const res = await usuariosService.inactivarUsuario(usuarioId);
      await fetchUsuarios();
      return res;
    },
    [fetchUsuarios]
  );

  return { data, loading, error, fetchUsuarios, cambiarRol, inactivar };
}
