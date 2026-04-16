import { z } from 'zod';

/**
 * Respuesta paginada tal como la serializa FastAPI (pagination_schemas.PaginatedResponse).
 */
export function createPaginatedSchema<T extends z.ZodTypeAny>(itemSchema: T) {
  return z.object({
    items: z.array(itemSchema),
    total: z.number().int().nonnegative(),
    page: z.number().int().positive(),
    limit: z.number().int().positive(),
    pages: z.number().int().positive(),
    has_previous: z.boolean(),
    has_next: z.boolean(),
  });
}

export type PaginatedResponse<T> = {
  items: T[];
  total: number;
  page: number;
  limit: number;
  pages: number;
  has_previous: boolean;
  has_next: boolean;
};
