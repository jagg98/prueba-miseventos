import { useEffect, useState } from 'react';

import { Button } from '@/components/ui/Button/Button';
import { Card } from '@/components/ui/Card/Card';
import { ErrorMessage } from '@/components/ui/ErrorMessage/ErrorMessage';
import { Pagination } from '@/components/ui/Pagination/Pagination';
import { Select } from '@/components/ui/Select/Select';
import { Spinner } from '@/components/ui/Spinner/Spinner';
import type { RolUsuario } from '@/domain/constants';
import { getErrorMessage } from '@/lib/httpErrors';
import { useUsuariosAdmin } from '@/hooks/useUsuariosAdmin';
import { useAuth } from '@/hooks/useAuth';

import styles from './AdminUsuariosContent.module.css';

const ROLES: RolUsuario[] = ['ASISTENTE', 'ORGANIZADOR', 'ADMIN'];

export function AdminUsuariosContent() {
  const { user } = useAuth();
  const { data, loading, error, fetchUsuarios, cambiarRol, inactivar } = useUsuariosAdmin();
  const [localError, setLocalError] = useState<string | null>(null);

  useEffect(() => {
    void (async () => {
      try {
        setLocalError(null);
        await fetchUsuarios({ page: 1, limit: 20 });
      } catch (e) {
        setLocalError(getErrorMessage(e));
      }
    })();
  }, [fetchUsuarios]);

  const err = localError || error;

  return (
    <div className={styles.wrap}>
      <h1 className={styles.title}>Usuarios</h1>
      <p className={styles.lead}>Solo administradores. No podés cambiar rol ni inactivar tu propia cuenta desde aquí (backend).</p>
      <ErrorMessage message={err} />

      {loading && !data ? (
        <div className={styles.loading}>
          <Spinner size="lg" />
        </div>
      ) : data?.items.length ? (
        <>
          <ul className={styles.list}>
            {data.items.map((u) => (
              <li key={u.id}>
                <Card padding="md">
                  <div className={styles.row}>
                    <div>
                      <strong className={styles.name}>{u.nombre}</strong>
                      <span className={styles.email}>{u.email}</span>
                      <span className={styles.meta}>
                        Rol: {u.rol} · {u.activo ? 'Activo' : 'Inactivo'}
                      </span>
                    </div>
                    <div className={styles.actions}>
                      <Select
                        key={`${u.id}-${u.rol}`}
                        aria-label={`Rol de ${u.nombre}`}
                        defaultValue={u.rol}
                        disabled={u.id === user?.id || loading}
                        onChange={async (e) => {
                          const rol = e.target.value as RolUsuario;
                          if (rol === u.rol) return;
                          try {
                            setLocalError(null);
                            await cambiarRol(u.id, rol);
                          } catch (err) {
                            setLocalError(getErrorMessage(err));
                          }
                        }}
                      >
                        {ROLES.map((r) => (
                          <option key={r} value={r}>
                            {r}
                          </option>
                        ))}
                      </Select>
                      <Button
                        type="button"
                        variant="danger"
                        size="sm"
                        disabled={u.id === user?.id || loading}
                        onClick={async () => {
                          if (!window.confirm(`¿Inactivar a ${u.nombre}?`)) return;
                          try {
                            setLocalError(null);
                            await inactivar(u.id);
                          } catch (err) {
                            setLocalError(getErrorMessage(err));
                          }
                        }}
                      >
                        Inactivar
                      </Button>
                    </div>
                  </div>
                </Card>
              </li>
            ))}
          </ul>
          {data.pages > 1 ? (
            <Pagination
              page={data.page}
              pages={data.pages}
              total={data.total}
              onPageChange={(p) => void fetchUsuarios({ page: p, limit: data.limit })}
            />
          ) : null}
        </>
      ) : (
        <p className={styles.empty}>No hay usuarios.</p>
      )}
    </div>
  );
}
