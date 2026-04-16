import styles from './CapacidadBar.module.css';

export interface CapacidadBarProps {
  ocupados: number;
  maximo: number;
  label?: string;
}

export function CapacidadBar({ ocupados, maximo, label = 'Ocupación' }: CapacidadBarProps) {
  const pct = maximo > 0 ? Math.min(100, Math.round((ocupados / maximo) * 100)) : 0;
  return (
    <div className={styles.wrap}>
      <div className={styles.row}>
        <span className={styles.label}>{label}</span>
        <span className={styles.meta}>
          {ocupados} / {maximo}
        </span>
      </div>
      <div className={styles.track} role="progressbar" aria-valuenow={ocupados} aria-valuemin={0} aria-valuemax={maximo}>
        <div className={styles.fill} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
