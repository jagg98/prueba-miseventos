import { Button } from '@/components/ui/Button/Button';

import styles from './Pagination.module.css';

export interface PaginationProps {
  page: number;
  pages: number;
  total: number;
  onPageChange: (page: number) => void;
  disabled?: boolean;
}

export function Pagination({ page, pages, total, onPageChange, disabled }: PaginationProps) {
  const canPrev = page > 1;
  const canNext = page < pages;

  return (
    <div className={styles.wrap}>
      <span className={styles.meta}>
        Página {page} de {pages} ({total} total)
      </span>
      <div className={styles.btns}>
        <Button
          type="button"
          variant="secondary"
          size="sm"
          disabled={disabled || !canPrev}
          onClick={() => onPageChange(page - 1)}
        >
          Anterior
        </Button>
        <Button
          type="button"
          variant="secondary"
          size="sm"
          disabled={disabled || !canNext}
          onClick={() => onPageChange(page + 1)}
        >
          Siguiente
        </Button>
      </div>
    </div>
  );
}
