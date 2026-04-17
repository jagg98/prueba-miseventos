import { zodResolver } from '@hookform/resolvers/zod';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate } from 'react-router-dom';

import { EventoCreateFormFields } from '@/components/domain/EventoCreateFormFields';
import { Button } from '@/components/ui/Button/Button';
import { ErrorMessage } from '@/components/ui/ErrorMessage/ErrorMessage';
import { eventoCreateFormSchema, type EventoCreateFormValues } from '@/domain/schemas/forms.schema';
import { getErrorMessage } from '@/lib/httpErrors';
import { datetimeLocalToIso } from '@/lib/dateFormat';
import * as eventosService from '@/services/eventosService';

import styles from './CrearEventoForm.module.css';

export function CrearEventoForm() {
  const navigate = useNavigate();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<EventoCreateFormValues>({
    resolver: zodResolver(eventoCreateFormSchema),
    defaultValues: {
      nombre: '',
      descripcion: '',
      fecha_inicio: '',
      fecha_fin: '',
      capacidad_maxima: 50,
    },
  });

  const onSubmit = handleSubmit(async (data) => {
    setSubmitError(null);
    try {
      const res = await eventosService.crearEvento({
        nombre: data.nombre,
        descripcion: data.descripcion?.trim() ? data.descripcion.trim() : null,
        fecha_inicio: datetimeLocalToIso(data.fecha_inicio),
        fecha_fin: datetimeLocalToIso(data.fecha_fin),
        capacidad_maxima: data.capacidad_maxima,
      });
      navigate(`/eventos/${res.id}`);
    } catch (e) {
      setSubmitError(getErrorMessage(e));
    }
  });

  const onSubmitBorrador = handleSubmit(async (data) => {
    setSubmitError(null);
    try {
      const res = await eventosService.crearEvento({
        nombre: data.nombre,
        descripcion: data.descripcion?.trim() ? data.descripcion.trim() : null,
        fecha_inicio: datetimeLocalToIso(data.fecha_inicio),
        fecha_fin: datetimeLocalToIso(data.fecha_fin),
        capacidad_maxima: data.capacidad_maxima,
        estado: 'BORRADOR',
      });
      navigate(`/eventos/${res.id}`);
    } catch (e) {
      setSubmitError(getErrorMessage(e));
    }
  });

  return (
    <form className={styles.form} onSubmit={onSubmit} noValidate>
      <h1 className={styles.title}>Nuevo evento</h1>
      <ErrorMessage message={submitError} />
      <EventoCreateFormFields register={register} errors={errors} />
      <div className={styles.actions}>
        <Button type="submit" variant="primary" loading={isSubmitting} className={styles.submit}>
          Crear evento
        </Button>
        <Button type="button" variant="secondary" loading={isSubmitting} onClick={() => void onSubmitBorrador()}>
          Guardar como borrador
        </Button>
      </div>
    </form>
  );
}
