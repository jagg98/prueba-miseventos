import type { FieldErrors, UseFormRegister } from 'react-hook-form';

import { Input } from '@/components/ui/Input/Input';
import type { SesionCreateFormValues } from '@/domain/schemas/forms.schema';

import styles from './SesionFormFields.module.css';

export interface SesionFormFieldsProps {
  register: UseFormRegister<SesionCreateFormValues>;
  errors: FieldErrors<SesionCreateFormValues>;
  /** Rango del evento (solo lectura) para orientar horarios de la sesión. */
  rangoEventoGuiado?: { inicio: string; fin: string };
}

export function SesionFormFields({ register, errors, rangoEventoGuiado }: SesionFormFieldsProps) {
  return (
    <>
      <Input label="Nombre de la sesión" {...register('nombre')} error={errors.nombre?.message} />
      <Input label="Ponente" {...register('ponente')} error={errors.ponente?.message} />
      {rangoEventoGuiado ? (
        <div className={styles.eventoRef} role="note">
          <p className={styles.eventoRefTitle}>Ventana del evento (referencia)</p>
          <p className={styles.eventoRefLine}>
            <span className={styles.eventoRefLabel}>Inicio</span> {rangoEventoGuiado.inicio}
          </p>
          <p className={styles.eventoRefLine}>
            <span className={styles.eventoRefLabel}>Fin</span> {rangoEventoGuiado.fin}
          </p>
          <p className={styles.eventoRefHint}>Las horas de la sesión pueden estar dentro de este intervalo.</p>
        </div>
      ) : null}
      <Input label="Inicio" type="datetime-local" {...register('hora_inicio')} error={errors.hora_inicio?.message} />
      <Input label="Fin" type="datetime-local" {...register('hora_fin')} error={errors.hora_fin?.message} />
      <Input
        label="Capacidad"
        type="number"
        min={1}
        {...register('capacidad_maxima', { valueAsNumber: true })}
        error={errors.capacidad_maxima?.message}
      />
      <Input label="Sala" {...register('sala')} error={errors.sala?.message} />
    </>
  );
}
