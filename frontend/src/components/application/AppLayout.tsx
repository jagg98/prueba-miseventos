import { Link, Outlet } from 'react-router-dom';

import { esAdmin, esOrganizadorOAdmin } from '@/domain/permissions';
import { useAuth } from '@/hooks/useAuth';

import styles from './AppLayout.module.css';

export function AppLayout() {
  const { user, logout } = useAuth();

  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <Link to="/" className={styles.brand}>
          Mis Eventos
        </Link>
        <nav className={styles.nav}>
          {user && esOrganizadorOAdmin(user.rol) ? (
            <Link to="/eventos/nuevo" className={styles.link}>
              Nuevo evento
            </Link>
          ) : null}
          {user && esAdmin(user.rol) ? (
            <Link to="/admin/usuarios" className={styles.link}>
              Usuarios
            </Link>
          ) : null}
          <Link to="/perfil" className={styles.link}>
            Perfil
          </Link>
          <span className={styles.user}>
            {user?.nombre} · <span className={styles.rol}>{user?.rol}</span>
          </span>
          <button type="button" className={styles.logout} onClick={() => logout()}>
            Salir
          </button>
        </nav>
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}
