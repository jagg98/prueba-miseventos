import type { ReactNode } from 'react';
import { Navigate } from 'react-router-dom';

import { esOrganizadorOAdmin } from '@/domain/permissions';
import { useAuthStore } from '@/store/authStore';

/**
 * Contenedor para una sola ruta que exige ORGANIZADOR o ADMIN (sin sub-rutas).
 */
export function OrganizadorRoute({ children }: { children: ReactNode }) {
  const rol = useAuthStore((s) => s.user?.rol);

  if (!rol || !esOrganizadorOAdmin(rol)) {
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
}
