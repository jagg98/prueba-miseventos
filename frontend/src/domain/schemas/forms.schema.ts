import { z } from 'zod';

/** Login — alineado con LoginRequest (backend). */
export const loginFormSchema = z.object({
  email: z.string().email('Email inválido'),
  password: z.string().min(1, 'La contraseña es obligatoria'),
});

/** Registro — RegisterRequest + confirmación en cliente. */
export const registroFormSchema = z
  .object({
    email: z.string().email('Email inválido'),
    password: z.string().min(6, 'Mínimo 6 caracteres'),
    confirmPassword: z.string(),
    nombre: z
      .string()
      .min(2, 'Mínimo 2 caracteres')
      .max(150, 'Máximo 150 caracteres'),
  })
  .refine((d) => d.password === d.confirmPassword, {
    message: 'Las contraseñas no coinciden',
    path: ['confirmPassword'],
  });

const fechaCoherente = z
  .object({
    fecha_inicio: z.string().min(1),
    fecha_fin: z.string().min(1),
  })
  .refine(
    (d) => new Date(d.fecha_fin).getTime() >= new Date(d.fecha_inicio).getTime(),
    { message: 'La fecha de fin debe ser posterior o igual al inicio', path: ['fecha_fin'] }
  );

/** Crear evento — EventoCreateRequest. */
export const eventoCreateFormSchema = z
  .object({
    nombre: z.string().min(3).max(200),
    descripcion: z.string().max(2000).nullable().optional(),
    fecha_inicio: z.string().min(1),
    fecha_fin: z.string().min(1),
    capacidad_maxima: z.number().int().min(1),
  })
  .and(fechaCoherente);

/** Actualizar evento — todos opcionales pero al menos uno en backend; aquí validamos campos presentes. */
export const eventoUpdateFormSchema = z
  .object({
    nombre: z.string().min(3).max(200).optional(),
    descripcion: z.string().max(2000).nullable().optional(),
    fecha_inicio: z.string().optional(),
    fecha_fin: z.string().optional(),
    capacidad_maxima: z.number().int().min(1).optional(),
  })
  .refine(
    (d) =>
      d.nombre !== undefined ||
      d.descripcion !== undefined ||
      d.fecha_inicio !== undefined ||
      d.fecha_fin !== undefined ||
      d.capacidad_maxima !== undefined,
    { message: 'Debes enviar al menos un campo' }
  )
  .superRefine((d, ctx) => {
    if (d.fecha_inicio && d.fecha_fin) {
      if (new Date(d.fecha_fin).getTime() < new Date(d.fecha_inicio).getTime()) {
        ctx.addIssue({
          code: z.ZodIssueCode.custom,
          message: 'La fecha de fin debe ser posterior o igual al inicio',
          path: ['fecha_fin'],
        });
      }
    }
  });

/** Crear sesión — SesionCreateRequest. */
export const sesionCreateFormSchema = z
  .object({
    nombre: z.string().min(3).max(200),
    ponente: z.string().min(2).max(150),
    hora_inicio: z.string().min(1),
    hora_fin: z.string().min(1),
    capacidad_maxima: z.number().int().min(1),
    sala: z.string().min(1).max(100),
  })
  .refine(
    (d) => new Date(d.hora_fin).getTime() > new Date(d.hora_inicio).getTime(),
    { message: 'La hora de fin debe ser posterior al inicio', path: ['hora_fin'] }
  );

export const sesionUpdateFormSchema = z.object({
  nombre: z.string().min(3).max(200).optional(),
  ponente: z.string().min(2).max(150).optional(),
  hora_inicio: z.string().optional(),
  hora_fin: z.string().optional(),
  capacidad_maxima: z.number().int().min(1).optional(),
  sala: z.string().min(1).max(100).optional(),
});

export const cambioRolFormSchema = z.object({
  rol: z.enum(['ORGANIZADOR', 'ASISTENTE', 'ADMIN']),
});

export type LoginFormValues = z.infer<typeof loginFormSchema>;
export type RegistroFormValues = z.infer<typeof registroFormSchema>;
export type EventoCreateFormValues = z.infer<typeof eventoCreateFormSchema>;
export type EventoUpdateFormValues = z.infer<typeof eventoUpdateFormSchema>;
export type SesionCreateFormValues = z.infer<typeof sesionCreateFormSchema>;
export type SesionUpdateFormValues = z.infer<typeof sesionUpdateFormSchema>;
export type CambioRolFormValues = z.infer<typeof cambioRolFormSchema>;
