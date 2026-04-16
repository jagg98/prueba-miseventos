import styles from './ErrorMessage.module.css';

export interface ErrorMessageProps {
  message: string | null | undefined;
  className?: string;
}

export function ErrorMessage({ message, className = '' }: ErrorMessageProps) {
  if (!message) return null;
  return (
    <div className={`${styles.box} ${className}`} role="alert">
      {message}
    </div>
  );
}
