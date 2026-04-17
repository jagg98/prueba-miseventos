import { zodResolver } from '@hookform/resolvers/zod';
import { useCallback, useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate, useParams } from 'react-router-dom';

import { EventoBadge } from '@/components/domain/EventoBadge';
import { SesionFormFields } from '@/components/domain/SesionFormFields';
import { SesionItem } from '@/components/domain/SesionItem';
import { Button } from '@/components/ui/Button/Button';
import { CapacidadBar } from '@/components/domain/CapacidadBar';
import { ErrorMessage } from '@/components/ui/ErrorMessage/ErrorMessage';
import { Modal } from '@/components/ui/Modal/Modal';
import { Spinner } from '@/components/ui/Spinner/Spinner';
import { puedeGestionarEvento } from '@/domain/permissions';
import { sesionCreateFormSchema, type SesionCreateFormValues } from '@/domain/schemas/forms.schema';
import { getErrorMessage } from '@/lib/httpErrors';
import { datetimeLocalToIso, formatDateTime, sesionDatetimeDefaultsDesdeEvento } from '@/lib/dateFormat';
import { useAuth } from '@/hooks/useAuth';
import { useAsistenciaSesion } from '@/hooks/useAsistenciaSesion';
import { useEvento } from '@/hooks/useEvento';
import { useRegistroEvento } from '@/hooks/useRegistroEvento';
import { useSesiones } from '@/hooks/useSesiones';
import * as eventosService from '@/services/eventosService';
import * as registrosService from '@/services/registrosService';
import * as sesionesService from '@/services/sesionesService';
import { useEventosStore } from '@/store/eventosStore';

import styles from './EventoDetalleContent.module.css';

export function EventoDetalleContent() {
  const { id } = useParams<{ id: string }>();
  const eventoId = Number(id);
  const navigate = useNavigate();
  const { user, isAuthenticated } = useAuth();

  const { evento, loading, error } = useEvento(Number.isFinite(eventoId) ? eventoId : undefined);
  const { data: sesionesPag, loading: loadingSes, refetch: refetchSesiones } = useSesiones(
    Number.isFinite(eventoId) ? eventoId : undefined
  );
  const { inscribir, cancelar, loading: loadingReg } = useRegistroEvento();
  const { registrar: registrarAsistencia, cancelar: cancelarAsistencia, loading: loadingAsist } = useAsistenciaSesion({
    onSuccess: () => void refetchSesiones(),
  });

  /** Por defecto false; el efecto actualiza si figurás en /api/mis-eventos. */
  const [inscrito, setInscrito] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const [modalSesion, setModalSesion] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (!Number.isFinite(eventoId)) return;
    if (!isAuthenticated) {
      setInscrito(false);
      return;
    }
    let cancelled = false;
    void registrosService
      .estaInscritoEnEvento(eventoId)
      .then((ok) => {
        if (!cancelled) setInscrito(ok);
      })
      .catch(() => {
        if (!cancelled) setInscrito(false);
      });
    return () => {
      cancelled = true;
    };
  }, [eventoId, isAuthenticated, user?.id]);

  const puedeEditar =
    user && evento ? puedeGestionarEvento(user.id, user.rol, evento) && evento.estado !== 'FINALIZADO' && evento.estado !== 'CANCELADO' : false;

  const sesionForm = useForm<SesionCreateFormValues>({
    resolver: zodResolver(sesionCreateFormSchema),
    defaultValues: {
      nombre: '',
      ponente: '',
      hora_inicio: '',
      hora_fin: '',
      capacidad_maxima: 10,
      sala: '',
    },
  });

  const abrirModalNuevaSesion = useCallback(() => {
    if (evento) {
      const { hora_inicio, hora_fin } = sesionDatetimeDefaultsDesdeEvento(
        String(evento.fecha_inicio),
        String(evento.fecha_fin)
      );
      sesionForm.reset({
        nombre: '',
        ponente: '',
        hora_inicio,
        hora_fin,
        capacidad_maxima: 10,
        sala: '',
      });
    } else {
      sesionForm.reset({
        nombre: '',
        ponente: '',
        hora_inicio: '',
        hora_fin: '',
        capacidad_maxima: 10,
        sala: '',
      });
    }
    setModalSesion(true);
  }, [evento, sesionForm]);

  const onCrearSesion = sesionForm.handleSubmit(async (data) => {
    if (!eventoId) return;
    setActionError(null);
    setSubmitting(true);
    try {
      await sesionesService.crearSesion(eventoId, {
        ...data,
        hora_inicio: datetimeLocalToIso(data.hora_inicio),
        hora_fin: datetimeLocalToIso(data.hora_fin),
      });
      setModalSesion(false);
      sesionForm.reset();
      await refetchSesiones();
    } catch (e) {
      setActionError(getErrorMessage(e));
    } finally {
      setSubmitting(false);
    }
  });

  const onEliminarSesion = useCallback(
    async (sesionId: number) => {
      if (!window.confirm('¿Eliminar esta sesión?')) return;
      setActionError(null);
      try {
        await sesionesService.eliminarSesion(sesionId);
        await refetchSesiones();
      } catch (e) {
        setActionError(getErrorMessage(e));
      }
    },
    [refetchSesiones]
  );

  const onFinalizar = async () => {
    if (!eventoId || !window.confirm('¿Finalizar este evento?')) return;
    setActionError(null);
    try {
      await eventosService.finalizarEvento(eventoId);
      await useEventosStore.getState().loadEventoDetalle(eventoId);
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  };

  const onCancelarEvento = async () => {
    if (!eventoId || !window.confirm('¿Cancelar este evento?')) return;
    setActionError(null);
    try {
      await eventosService.cancelarEvento(eventoId);
      await useEventosStore.getState().loadEventoDetalle(eventoId);
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  };

  const onPublicarEvento = async () => {
    if (!eventoId || !window.confirm('¿Publicar este evento?')) return;
    setActionError(null);
    try {
      await eventosService.publicarEvento(eventoId);
      await useEventosStore.getState().loadEventoDetalle(eventoId);
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  };

  const onEliminarEvento = async () => {
    if (!eventoId || !window.confirm('¿Eliminar este evento? Esta acción no se puede deshacer.')) return;
    setActionError(null);
    try {
      await eventosService.eliminarEvento(eventoId);
      navigate('/');
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  };

  const onInscribir = async () => {
    if (!eventoId) return;
    setActionError(null);
    try {
      await inscribir(eventoId);
      setInscrito(true);
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  };

  const onCancelarReg = async () => {
    if (!eventoId) return;
    setActionError(null);
    try {
      await cancelar(eventoId);
      setInscrito(false);
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  };

  const onRegistrarAsistencia = useCallback(
    async (sesionId: number) => {
      setActionError(null);
      try {
        await registrarAsistencia(sesionId);
      } catch (e) {
        setActionError(getErrorMessage(e));
      }
    },
    [registrarAsistencia]
  );

  const onCancelarAsistenciaSesion = useCallback(
    async (sesionId: number) => {
      setActionError(null);
      try {
        await cancelarAsistencia(sesionId);
      } catch (e) {
        setActionError(getErrorMessage(e));
      }
    },
    [cancelarAsistencia]
  );

  if (!Number.isFinite(eventoId)) {
    return <p>ID de evento inválido.</p>;
  }

  if ((error || !evento) && !loading) {
    return <ErrorMessage message={error || 'No se encontró el evento.'} />;
  }

  return (
    <div className={styles.wrap}>
      {loading && !evento ? (
        <div className={styles.loadingBanner} role="status">
          <Spinner size="md" />
          <span>Cargando evento…</span>
        </div>
      ) : null}

      <div className={styles.head}>
        <div>
          <h1 className={styles.title}>{evento?.nombre ?? '…'}</h1>
          {evento ? <EventoBadge estado={evento.estado} /> : null}
        </div>
        <div className={styles.actions}>
          {evento && puedeEditar ? (
            <>
              <Link to={`/eventos/${evento.id}/editar`} className={styles.linkButton}>
                Editar evento
              </Link>
              <Button type="button" variant="secondary" onClick={abrirModalNuevaSesion}>
                Nueva sesión
              </Button>
              {evento.estado === 'BORRADOR' ? (
                <Button type="button" variant="primary" onClick={() => void onPublicarEvento()}>
                  Publicar
                </Button>
              ) : null}
              {evento.estado === 'PUBLICADO' ? (
                <Button type="button" variant="secondary" onClick={() => void onFinalizar()}>
                  Finalizar
                </Button>
              ) : null}
              {(evento.estado === 'BORRADOR' || evento.estado === 'PUBLICADO') ? (
                <Button type="button" variant="secondary" onClick={() => void onCancelarEvento()}>
                  Cancelar evento
                </Button>
              ) : null}
              <Button type="button" variant="danger" onClick={() => void onEliminarEvento()}>
                Eliminar evento
              </Button>
            </>
          ) : null}
        </div>
      </div>

      {evento?.descripcion ? <p className={styles.desc}>{evento.descripcion}</p> : null}

      {evento ? (
        <p className={styles.meta}>
          {formatDateTime(String(evento.fecha_inicio))} — {formatDateTime(String(evento.fecha_fin))}
        </p>
      ) : null}

      {evento ? (
        <CapacidadBar ocupados={evento.asistentes_registrados} maximo={evento.capacidad_maxima} label="Inscripciones al evento" />
      ) : null}

      {evento && puedeEditar ? (
        <section className={styles.section}>
          <h2 className={styles.h2}>Inscriptos (organizador / admin)</h2>
          <p className={styles.hint}>
            Total de inscriptos según el servidor: <strong>{evento.asistentes_registrados}</strong> (capacidad {evento.capacidad_maxima}). El API actual no expone el listado de personas por evento; solo este total
            agregado.
          </p>
        </section>
      ) : null}

      <div className={styles.registro}>
        <h2 className={styles.h2}>Tu inscripción</h2>
        {!evento ? (
          <p className={styles.hint}>Cargando datos del evento…</p>
        ) : evento.estado === 'PUBLICADO' ? (
          inscrito ? (
            <Button type="button" variant="secondary" loading={loadingReg} onClick={() => void onCancelarReg()}>
              Cancelar inscripción
            </Button>
          ) : (
            <Button type="button" variant="primary" loading={loadingReg} onClick={() => void onInscribir()}>
              Inscribirme
            </Button>
          )
        ) : (
          <p className={styles.hint}>Solo se puede inscribir con el evento publicado.</p>
        )}
      </div>

      <ErrorMessage message={actionError} />

      <section className={styles.section}>
        <h2 className={styles.h2}>Sesiones</h2>
        {!evento ? (
          <p className={styles.hint}>Cargando…</p>
        ) : loadingSes ? (
          <Spinner />
        ) : sesionesPag?.items.length ? (
          sesionesPag.items.map((s) => (
            <SesionItem
              key={s.id}
              sesion={s}
              actions={
                <div className={styles.sesionActions}>
                  {evento.estado === 'PUBLICADO' ? (
                    <>
                      <Button
                        type="button"
                        size="sm"
                        variant="secondary"
                        loading={loadingAsist}
                        onClick={() => void onRegistrarAsistencia(s.id)}
                      >
                        Asistir
                      </Button>
                      <Button
                        type="button"
                        size="sm"
                        variant="secondary"
                        loading={loadingAsist}
                        onClick={() => void onCancelarAsistenciaSesion(s.id)}
                      >
                        Quitar asistencia
                      </Button>
                    </>
                  ) : null}
                  {puedeEditar ? (
                    <Button type="button" size="sm" variant="danger" onClick={() => void onEliminarSesion(s.id)}>
                      Eliminar
                    </Button>
                  ) : null}
                </div>
              }
            />
          ))
        ) : (
          <p className={styles.hint}>No hay sesiones cargadas.</p>
        )}
      </section>

      <Modal
        open={modalSesion}
        title="Nueva sesión"
        onClose={() => setModalSesion(false)}
        footer={
          <>
            <Button type="button" variant="secondary" onClick={() => setModalSesion(false)}>
              Cancelar
            </Button>
            <Button type="button" variant="primary" loading={submitting} onClick={() => void onCrearSesion()}>
              Crear
            </Button>
          </>
        }
      >
        <div className={styles.formModal}>
          <SesionFormFields
            register={sesionForm.register}
            errors={sesionForm.formState.errors}
            rangoEventoGuiado={
              evento
                ? {
                    inicio: formatDateTime(String(evento.fecha_inicio)),
                    fin: formatDateTime(String(evento.fecha_fin)),
                  }
                : undefined
            }
          />
        </div>
      </Modal>
    </div>
  );
}
