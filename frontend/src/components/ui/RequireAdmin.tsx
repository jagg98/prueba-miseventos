import { Navigate, Outlet } from 'react-router-dom';

import { esAdmin } from '@/domain/permissions';
import { useAuthStore } from '@/store/authStore';

export function RequireAdmin() {
  const rol = useAuthStore((s) => s.user?.rol);

  if (!rol || !esAdmin(rol)) {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}
