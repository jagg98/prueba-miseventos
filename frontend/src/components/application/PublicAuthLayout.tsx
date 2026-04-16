import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

import styles from './PublicAuthLayout.module.css';

export function PublicAuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className={styles.wrap}>
      <div className={styles.brand}>
        <Link to="/login" className={styles.brandLink}>
          Mis Eventos
        </Link>
      </div>
      {children}
    </div>
  );
}
