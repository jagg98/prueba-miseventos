import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { RouterProvider } from 'react-router-dom';

import { setSessionInvalidatedHandler } from '@/lib/authSessionBridge';
import { useAuthStore } from '@/store/authStore';

import router from './router';
import './index.css';

setSessionInvalidatedHandler(() => {
  useAuthStore.getState().clearSession();
});

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>
);
