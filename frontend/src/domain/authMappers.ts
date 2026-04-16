import type { AuthResponse } from './schemas/auth.schema';
import type { Usuario } from './schemas/entities.schema';

/**
 * Construye el modelo de usuario de la app a partir del JWT payload en login/registro.
 * El backend no envía `activo` en AuthResponse; asumimos sesión válida.
 */
export function mapAuthResponseToUsuario(r: AuthResponse): Usuario {
  return {
    id: r.user_id,
    email: r.email,
    nombre: r.nombre,
    rol: r.rol,
    activo: true,
  };
}
