import { z } from 'zod';

import { ESTADOS_EVENTO } from '../constants';

import { eventoSchema, sesionSchema, usuarioSchema } from './entities.schema';

/** POST /api/eventos — creación */
export const eventoCreateResponseSchema = z.object({
  id: z.number().int().positive(),
  nombre: z.string(),
  descripcion: z.string().nullable(),
  fecha_inicio: z.string(),
  fecha_fin: z.string(),
  capacidad_maxima: z.number().int().nonnegative(),
  estado: z.enum(ESTADOS_EVENTO),
  organizador_id: z.number().int().positive(),
  message: z.string(),
});

/** PUT /api/eventos/{id} */
export const eventoUpdateResponseSchema = eventoSchema.extend({
  message: z.string(),
});

export const eventoDeleteResponseSchema = z.object({
  message: z.string(),
  evento_id: z.number().int().positive(),
});

export const eventoFinalizarResponseSchema = z.object({
  message: z.string(),
  evento_id: z.number().int().positive(),
  nombre: z.string(),
  estado: z.enum(ESTADOS_EVENTO),
});

export const eventoCancelarResponseSchema = z.object({
  message: z.string(),
  evento_id: z.number().int().positive(),
  nombre: z.string(),
  estado: z.enum(ESTADOS_EVENTO),
});

export const eventoPublicarResponseSchema = z.object({
  message: z.string(),
  evento_id: z.number().int().positive(),
  nombre: z.string(),
  estado: z.enum(ESTADOS_EVENTO),
});

export const sesionCreateResponseSchema = sesionSchema.extend({
  message: z.string(),
});

export const sesionDeleteResponseSchema = z.object({
  message: z.string(),
  sesion_id: z.number().int().positive(),
});

export const registrarEventoResponseSchema = z.object({
  message: z.string(),
  registro_id: z.number().int().positive(),
  evento_id: z.number().int().positive(),
  evento_nombre: z.string(),
  usuario_id: z.number().int().positive(),
  fecha_registro: z.string(),
});

export const cancelarRegistroResponseSchema = z.object({
  message: z.string(),
  evento_id: z.number().int().positive(),
  evento_nombre: z.string(),
  usuario_id: z.number().int().positive(),
});

export const asistenciaSesionResponseSchema = z.object({
  message: z.string(),
  asistencia_id: z.number().int().positive(),
  sesion_id: z.number().int().positive(),
  sesion_nombre: z.string(),
  usuario_id: z.number().int().positive(),
  fecha_registro: z.string(),
});

export const cancelarAsistenciaSesionResponseSchema = z.object({
  message: z.string(),
  sesion_id: z.number().int().positive(),
  sesion_nombre: z.string(),
  usuario_id: z.number().int().positive(),
});

export const cambioRolUsuarioResponseSchema = z.object({
  message: z.string(),
  usuario_id: z.number().int().positive(),
  nombre: z.string(),
  rol: z.enum(['ORGANIZADOR', 'ASISTENTE', 'ADMIN']),
});

export const inactivarUsuarioResponseSchema = z.object({
  message: z.string(),
  usuario_id: z.number().int().positive(),
  nombre: z.string(),
});

export const usuarioResponseSchema = usuarioSchema;
