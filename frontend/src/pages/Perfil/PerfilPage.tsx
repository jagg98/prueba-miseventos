import { Card } from '@/components/ui/Card/Card';
import { useAuth } from '@/hooks/useAuth';

import styles from './PerfilPage.module.css';

export function PerfilPage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className={styles.wrap}>
      <h1 className={styles.title}>Perfil</h1>
      <Card padding="lg">
        <dl className={styles.dl}>
          <dt>Nombre</dt>
          <dd>{user.nombre}</dd>
          <dt>Email</dt>
          <dd>{user.email}</dd>
          <dt>Rol</dt>
          <dd>{user.rol}</dd>
          <dt>Estado</dt>
          <dd>{user.activo ? 'Activo' : 'Inactivo'}</dd>
        </dl>
      </Card>
    </div>
  );
}
