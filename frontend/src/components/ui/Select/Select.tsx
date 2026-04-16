import { forwardRef, type SelectHTMLAttributes } from 'react';

import styles from './Select.module.css';

export interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  error?: string;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(function Select(
  { label, error, id, className = '', children, ...rest },
  ref
) {
  const selectId = id ?? rest.name;
  return (
    <div className={styles.wrap}>
      {label ? (
        <label className={styles.label} htmlFor={selectId}>
          {label}
        </label>
      ) : null}
      <select ref={ref} id={selectId} className={`${styles.select} ${error ? styles.selectError : ''} ${className}`} {...rest}>
        {children}
      </select>
      {error ? <p className={styles.error}>{error}</p> : null}
    </div>
  );
});
