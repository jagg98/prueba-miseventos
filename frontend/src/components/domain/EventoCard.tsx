import { Link } from 'react-router-dom';

import { Card } from '@/components/ui/Card/Card';
import type { Evento } from '@/domain/schemas/entities.schema';
import { formatDateTime } from '@/lib/dateFormat';

import { CapacidadBar } from './CapacidadBar';
import { EventoBadge } from './EventoBadge';
import styles from './EventoCard.module.css';

export interface EventoCardProps {
  evento: Evento;
}

export function EventoCard({ evento }: EventoCardProps) {
  return (
    <Card padding="md" className={styles.card}>
      <div className={styles.top}>
        <Link to={`/eventos/${evento.id}`} className={styles.title}>
          {evento.nombre}
        </Link>
        <EventoBadge estado={evento.estado} />
      </div>
      {evento.descripcion ? <p className={styles.desc}>{evento.descripcion}</p> : null}
      <p className={styles.dates}>
        {formatDateTime(String(evento.fecha_inicio))} → {formatDateTime(String(evento.fecha_fin))}
      </p>
      <CapacidadBar ocupados={evento.asistentes_registrados} maximo={evento.capacidad_maxima} />
    </Card>
  );
}
