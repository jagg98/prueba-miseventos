/**
 * Rutas públicas (login/registro) y protegidas (resto).
 * RootShell: banner API; AppLayout: shell autenticado con nav.
 */
import { createBrowserRouter } from 'react-router-dom';

import { AppLayout } from '@/components/application/AppLayout';
import { RootShell } from '@/components/application/RootShell';
import { OrganizadorRoute } from '@/components/ui/OrganizadorRoute';
import { RequireAdmin } from '@/components/ui/RequireAdmin';
import { ProtectedRoute } from '@/components/ui/ProtectedRoute';
import { AdminUsuariosPage } from '@/pages/AdminUsuarios/AdminUsuariosPage';
import { CrearEventoPage } from '@/pages/CrearEvento/CrearEventoPage';
import { EditarEventoPage } from '@/pages/EditarEvento/EditarEventoPage';
import { EventoDetallePage } from '@/pages/EventoDetalle/EventoDetallePage';
import { HomePage } from '@/pages/Home/HomePage';
import { LoginPage } from '@/pages/Login/LoginPage';
import { PerfilPage } from '@/pages/Perfil/PerfilPage';
import { RegistroPage } from '@/pages/Registro/RegistroPage';

const router = createBrowserRouter([
  {
    element: <RootShell />,
    children: [
      { path: '/login', element: <LoginPage /> },
      { path: '/registro', element: <RegistroPage /> },
      {
        path: '/',
        element: <ProtectedRoute />,
        children: [
          {
            element: <AppLayout />,
            children: [
              { index: true, element: <HomePage /> },
              { path: 'perfil', element: <PerfilPage /> },
              {
                path: 'eventos/nuevo',
                element: (
                  <OrganizadorRoute>
                    <CrearEventoPage />
                  </OrganizadorRoute>
                ),
              },
              {
                path: 'eventos/:id/editar',
                element: (
                  <OrganizadorRoute>
                    <EditarEventoPage />
                  </OrganizadorRoute>
                ),
              },
              { path: 'eventos/:id', element: <EventoDetallePage /> },
              {
                path: 'admin',
                element: <RequireAdmin />,
                children: [{ path: 'usuarios', element: <AdminUsuariosPage /> }],
              },
            ],
          },
        ],
      },
    ],
  },
]);

export default router;
