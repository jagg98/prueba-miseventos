import { z } from 'zod';

/**
 * Parsea datos de API con Zod; en fallo lanza Error con mensaje legible (útil en desarrollo).
 */
export function parseApi<T>(
  schema: z.ZodType<T>,
  data: unknown,
  context = 'Respuesta API'
): T {
  const result = schema.safeParse(data);
  if (!result.success) {
    const msg = result.error.issues.map((i) => i.message).join('; ');
    console.error(`[${context}]`, result.error.format(), data);
    throw new Error(`${context}: ${msg}`);
  }
  return result.data;
}
