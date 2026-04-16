import type { HTMLAttributes, ReactNode } from 'react';

import styles from './Card.module.css';

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  padding?: 'sm' | 'md' | 'lg';
}

export function Card({ children, padding = 'md', className = '', ...rest }: CardProps) {
  return (
    <div className={`${styles.card} ${styles[`pad_${padding}`]} ${className}`} {...rest}>
      {children}
    </div>
  );
}
