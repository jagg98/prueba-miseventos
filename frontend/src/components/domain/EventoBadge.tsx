import type { EstadoEvento } from '@/domain/constants';

import styles from './EventoBadge.module.css';

const LABELS: Record<EstadoEvento, string> = {
  BORRADOR: 'Borrador',
  PUBLICADO: 'Publicado',
  CANCELADO: 'Cancelado',
  FINALIZADO: 'Finalizado',
};

export interface EventoBadgeProps {
  estado: EstadoEvento;
}

export function EventoBadge({ estado }: EventoBadgeProps) {
  return <span className={`${styles.badge} ${styles[estado]}`}>{LABELS[estado]}</span>;
}
