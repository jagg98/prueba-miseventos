import { z } from 'zod';

import { ROLES } from '../constants';

/**
 * Respuesta de POST /api/auth/register y POST /api/auth/login (AuthResponse en backend).
 * No incluye objeto `user` anidado.
 */
export const authResponseSchema = z.object({
  access_token: z.string(),
  token_type: z.string(),
  user_id: z.number().int().positive(),
  email: z.string().email(),
  nombre: z.string(),
  rol: z.enum(ROLES),
});

export type AuthResponse = z.infer<typeof authResponseSchema>;
