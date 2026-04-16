import { useCallback, useState } from 'react';

import { Button } from '@/components/ui/Button/Button';
import api from '@/services/api';
import { useUiStore } from '@/store/uiStore';

import styles from './ApiStatusBanner.module.css';

/**
 * Banner global cuando Axios detecta fallo de red (API caído o inalcanzable).
 * Un 401 u otro HTTP con cuerpo no activa este estado.
 */
export function ApiStatusBanner() {
  const apiReachable = useUiStore((s) => s.apiReachable);
  const setApiReachable = useUiStore((s) => s.setApiReachable);
  const [retrying, setRetrying] = useState(false);

  const retry = useCallback(async () => {
    setRetrying(true);
    try {
      await api.get('/docs', {
        validateStatus: (status) => status >= 200 && status < 500,
        timeout: 8000,
      });
      setApiReachable(true);
    } catch {
      setApiReachable(false);
    } finally {
      setRetrying(false);
    }
  }, [setApiReachable]);

  if (apiReachable) {
    return null;
  }

  return (
    <div className={styles.banner} role="alert">
      <span className={styles.text}>
        No hay conexión con el servidor API. Comprobá que el backend esté en marcha (
        <code className={styles.code}>{import.meta.env.VITE_API_URL || 'http://localhost:8000'}</code>
        ).
      </span>
      <Button type="button" variant="secondary" size="sm" loading={retrying} onClick={() => void retry()}>
        Reintentar
      </Button>
    </div>
  );
}
