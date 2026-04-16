import { forwardRef, type TextareaHTMLAttributes } from 'react';

import styles from './Textarea.module.css';

export interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  error?: string;
}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(function Textarea(
  { label, error, id, className = '', rows = 4, ...rest },
  ref
) {
  const tid = id ?? rest.name;
  return (
    <div className={styles.wrap}>
      {label ? (
        <label className={styles.label} htmlFor={tid}>
          {label}
        </label>
      ) : null}
      <textarea
        ref={ref}
        id={tid}
        rows={rows}
        className={`${styles.textarea} ${error ? styles.textareaError : ''} ${className}`}
        {...rest}
      />
      {error ? <p className={styles.error}>{error}</p> : null}
    </div>
  );
});
