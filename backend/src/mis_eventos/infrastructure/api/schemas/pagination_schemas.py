"""
Schemas Pydantic genéricos de paginación.

Estos schemas se usan para las respuestas de la API.
Son genéricos para funcionar con cualquier tipo de item.

Uso en un router:
    @router.get("/eventos", response_model=PaginatedResponse[EventoResponse])
    def listar_eventos(
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=100),
    ):
        ...
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field, computed_field

T = TypeVar("T")


class PaginationParams(BaseModel):
    """
    Parámetros de paginación para query params de FastAPI.

    Uso:
        def endpoint(pagination: PaginationParams = Depends()):
            ...
    """

    page: int = Field(1, ge=1, description="Número de página (empieza en 1)")
    limit: int = Field(10, ge=1, le=100, description="Items por página (máx 100)")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Respuesta paginada genérica.

    Ejemplo de respuesta JSON:
    {
        "items": [...],
        "total": 150,
        "page": 2,
        "limit": 10,
        "pages": 15,
        "has_previous": true,
        "has_next": true
    }
    """

    items: list[T]
    total: int = Field(..., description="Total de elementos en todas las páginas")
    page: int = Field(..., description="Página actual")
    limit: int = Field(..., description="Items por página")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def pages(self) -> int:
        """Número total de páginas."""
        if self.total == 0:
            return 1
        return (self.total + self.limit - 1) // self.limit

    @computed_field  # type: ignore[prop-decorator]
    @property
    def has_previous(self) -> bool:
        """True si hay una página anterior."""
        return self.page > 1

    @computed_field  # type: ignore[prop-decorator]
    @property
    def has_next(self) -> bool:
        """True si hay una página siguiente."""
        return self.page < self.pages
