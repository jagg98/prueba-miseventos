"""
DTOs genéricos de paginación.

Estos DTOs se usan en TODOS los casos de uso que devuelven listas.
Son genéricos gracias a TypeVar, así funcionan con cualquier tipo de item.

Uso en un caso de uso:
    def execute(self, params: PaginationInputDTO) -> PaginatedOutputDTO[EventoOutputDTO]:
        ...
"""

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class PaginationInputDTO:
    """
    Parámetros de paginación de entrada.

    page: número de página (1-indexed, la primera es 1)
    limit: cantidad de items por página (default 10, max 100)
    """

    page: int = 1
    limit: int = 10

    def __post_init__(self) -> None:
        object.__setattr__(self, "page", max(1, self.page))
        object.__setattr__(self, "limit", max(1, min(100, self.limit)))

    @property
    def offset(self) -> int:
        """Calcula el offset para la query SQL."""
        return (self.page - 1) * self.limit


@dataclass
class PaginatedOutputDTO(Generic[T]):
    """
    Resultado paginado genérico.

    items: lista de elementos de la página actual
    total: cantidad TOTAL de elementos (en todas las páginas)
    page: número de página actual
    limit: cantidad de items por página
    pages: número total de páginas
    has_previous: True si hay una página anterior
    has_next: True si hay una página siguiente
    """

    items: list[T]
    total: int
    page: int
    limit: int

    @property
    def pages(self) -> int:
        """Calcula el número total de páginas."""
        if self.total == 0:
            return 1
        return (self.total + self.limit - 1) // self.limit

    @property
    def has_previous(self) -> bool:
        return self.page > 1

    @property
    def has_next(self) -> bool:
        return self.page < self.pages


def create_paginated_response(
    items: list[T],
    total: int,
    pagination: PaginationInputDTO,
) -> PaginatedOutputDTO[T]:
    """
    Helper para crear una respuesta paginada fácilmente.

    Uso en un caso de uso:
        items = repo.list(pagination.limit, pagination.offset)
        total = repo.count()
        return create_paginated_response(items, total, pagination)
    """
    return PaginatedOutputDTO(
        items=items,
        total=total,
        page=pagination.page,
        limit=pagination.limit,
    )
