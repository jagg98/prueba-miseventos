import { z } from 'zod';

import { ESTADOS_EVENTO, ROLES } from '../constants';

/** ISO-8601 u otro string de fecha del backend. */
const isoDateTime = z.string();

export const usuarioSchema = z.object({
  id: z.number().int().positive(),
  email: z.string().email(),
  nombre: z.string(),
  rol: z.enum(ROLES),
  activo: z.boolean(),
});

export const eventoSchema = z.object({
  id: z.number().int().positive(),
  nombre: z.string(),
  descripcion: z.string().nullable(),
  fecha_inicio: isoDateTime,
  fecha_fin: isoDateTime,
  capacidad_maxima: z.number().int().nonnegative(),
  estado: z.enum(ESTADOS_EVENTO),
  organizador_id: z.number().int().positive(),
  asistentes_registrados: z.number().int().nonnegative(),
});

export const sesionSchema = z.object({
  id: z.number().int().positive(),
  evento_id: z.number().int().positive(),
  nombre: z.string(),
  ponente: z.string(),
  hora_inicio: isoDateTime,
  hora_fin: isoDateTime,
  capacidad_maxima: z.number().int().nonnegative(),
  sala: z.string(),
  asistentes_registrados: z.number().int().nonnegative(),
});

export const registroSchema = z.object({
  id: z.number().int().positive(),
  usuario_id: z.number().int().positive(),
  evento_id: z.number().int().positive(),
  fecha_registro: isoDateTime,
});

export type Usuario = z.infer<typeof usuarioSchema>;
export type Evento = z.infer<typeof eventoSchema>;
export type Sesion = z.infer<typeof sesionSchema>;
export type Registro = z.infer<typeof registroSchema>;
