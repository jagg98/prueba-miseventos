import { zodResolver } from '@hookform/resolvers/zod';
import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate, useParams } from 'react-router-dom';

import { EventoEditFormFields } from '@/components/domain/EventoEditFormFields';
import { Button } from '@/components/ui/Button/Button';
import { ErrorMessage } from '@/components/ui/ErrorMessage/ErrorMessage';
import { Spinner } from '@/components/ui/Spinner/Spinner';
import { eventoUpdateFormSchema, type EventoUpdateFormValues } from '@/domain/schemas/forms.schema';
import { getErrorMessage } from '@/lib/httpErrors';
import { datetimeLocalToIso, isoToDatetimeLocal } from '@/lib/dateFormat';
import { useEvento } from '@/hooks/useEvento';
import type { ActualizarEventoBody } from '@/services/eventosService';
import * as eventosService from '@/services/eventosService';

import styles from './CrearEventoForm.module.css';

export function EditarEventoForm() {
  const { id } = useParams<{ id: string }>();
  const eventoId = Number(id);
  const navigate = useNavigate();
  const { evento, loading, error } = useEvento(Number.isFinite(eventoId) ? eventoId : undefined);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<EventoUpdateFormValues>({
    resolver: zodResolver(eventoUpdateFormSchema),
    defaultValues: {},
  });

  useEffect(() => {
    if (!evento) return;
    reset({
      nombre: evento.nombre,
      descripcion: evento.descripcion ?? '',
      fecha_inicio: isoToDatetimeLocal(String(evento.fecha_inicio)),
      fecha_fin: isoToDatetimeLocal(String(evento.fecha_fin)),
      capacidad_maxima: evento.capacidad_maxima,
    });
  }, [evento, reset]);

  const onSubmit = handleSubmit(async (data) => {
    if (!Number.isFinite(eventoId)) return;
    setSubmitError(null);
    const body: ActualizarEventoBody = {};
    if (data.nombre?.trim()) body.nombre = data.nombre.trim();
    if (data.descripcion !== undefined) {
      body.descripcion = data.descripcion?.trim() ? data.descripcion.trim() : null;
    }
    if (data.fecha_inicio) body.fecha_inicio = datetimeLocalToIso(data.fecha_inicio);
    if (data.fecha_fin) body.fecha_fin = datetimeLocalToIso(data.fecha_fin);
    if (data.capacidad_maxima != null) body.capacidad_maxima = data.capacidad_maxima;

    if (Object.keys(body).length === 0) {
      setSubmitError('Indicá al menos un campo para actualizar.');
      return;
    }

    try {
      await eventosService.actualizarEvento(eventoId, body);
      navigate(`/eventos/${eventoId}`);
    } catch (e) {
      setSubmitError(getErrorMessage(e));
    }
  });

  if (!Number.isFinite(eventoId)) {
    return <p>ID inválido.</p>;
  }

  if (loading) {
    return (
      <div className={styles.form}>
        <Spinner size="lg" />
      </div>
    );
  }

  if (error || !evento) {
    return <ErrorMessage message={error || 'Evento no encontrado.'} />;
  }

  return (
    <form className={styles.form} onSubmit={onSubmit} noValidate>
      <h1 className={styles.title}>Editar evento</h1>
      <p className={styles.hint}>Dejá en blanco lo que no quieras cambiar (el backend exige al menos un campo).</p>
      <ErrorMessage message={submitError} />
      <EventoEditFormFields register={register} errors={errors} />
      <Button type="submit" variant="primary" loading={isSubmitting} className={styles.submit}>
        Guardar cambios
      </Button>
    </form>
  );
}
