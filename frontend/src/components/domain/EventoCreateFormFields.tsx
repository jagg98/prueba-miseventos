import type { FieldErrors, UseFormRegister } from 'react-hook-form';

import { Input } from '@/components/ui/Input/Input';
import { Textarea } from '@/components/ui/Textarea/Textarea';
import type { EventoCreateFormValues } from '@/domain/schemas/forms.schema';

export interface EventoCreateFormFieldsProps {
  register: UseFormRegister<EventoCreateFormValues>;
  errors: FieldErrors<EventoCreateFormValues>;
}

/**
 * Campos de creación de evento (presentación); el submit lo arma la capa aplicación.
 */
export function EventoCreateFormFields({ register, errors }: EventoCreateFormFieldsProps) {
  return (
    <>
      <Input label="Nombre" {...register('nombre')} error={errors.nombre?.message} />
      <Textarea label="Descripción (opcional)" {...register('descripcion')} error={errors.descripcion?.message as string | undefined} />
      <Input
        label="Inicio"
        type="datetime-local"
        {...register('fecha_inicio')}
        error={errors.fecha_inicio?.message}
      />
      <Input label="Fin" type="datetime-local" {...register('fecha_fin')} error={errors.fecha_fin?.message} />
      <Input
        label="Capacidad máxima"
        type="number"
        min={1}
        {...register('capacidad_maxima', { valueAsNumber: true })}
        error={errors.capacidad_maxima?.message}
      />
    </>
  );
}
