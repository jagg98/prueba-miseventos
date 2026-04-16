import { Outlet } from 'react-router-dom';

import { ApiStatusBanner } from '@/components/application/ApiStatusBanner';

/**
 * Envuelve toda la app: banner de API caído + rutas.
 */
export function RootShell() {
  return (
    <>
      <ApiStatusBanner />
      <Outlet />
    </>
  );
}
