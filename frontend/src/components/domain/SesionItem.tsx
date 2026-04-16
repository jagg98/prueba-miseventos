import type { ReactNode } from 'react';

import { Card } from '@/components/ui/Card/Card';
import type { Sesion } from '@/domain/schemas/entities.schema';
import { formatDateTime } from '@/lib/dateFormat';

import { CapacidadBar } from './CapacidadBar';
import styles from './SesionItem.module.css';

export interface SesionItemProps {
  sesion: Sesion;
  /** Botones / acciones (capa aplicación según rol). */
  actions?: ReactNode;
}

export function SesionItem({ sesion, actions }: SesionItemProps) {
  return (
    <Card padding="sm" className={styles.card}>
      <div className={styles.head}>
        <div>
          <h3 className={styles.name}>{sesion.nombre}</h3>
          <p className={styles.meta}>
            {sesion.ponente} · Sala {sesion.sala}
          </p>
          <p className={styles.time}>
            {formatDateTime(String(sesion.hora_inicio))} – {formatDateTime(String(sesion.hora_fin))}
          </p>
        </div>
        {actions ? <div className={styles.actions}>{actions}</div> : null}
      </div>
      <CapacidadBar
        label="Asistencia"
        ocupados={sesion.asistentes_registrados}
        maximo={sesion.capacidad_maxima}
      />
    </Card>
  );
}
