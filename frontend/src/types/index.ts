/**
 * Reexportación desde el dominio para imports `@/types` existentes.
 */
export type {
  AuthResponse,
  CambioRolFormValues,
  EstadoEvento,
  Evento,
  EventoCreateFormValues,
  EventoUpdateFormValues,
  LoginFormValues,
  PaginatedResponse,
  Registro,
  RegistroFormValues,
  RolUsuario,
  Sesion,
  SesionCreateFormValues,
  SesionUpdateFormValues,
  Usuario,
} from '@/domain';

/** Forma típica de error FastAPI. */
export interface ApiError {
  detail: string | unknown;
}
