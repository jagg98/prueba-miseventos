"""
Caso de uso: Listar eventos donde el usuario está inscrito.

Usa la tabla `registros` vía repositorio de eventos (JOIN en BD) para paginar
en la base, sin cargar todos los registros en memoria.
"""

from mis_eventos.application.dtos.evento_dtos import EventoOutputDTO
from mis_eventos.application.dtos.pagination_dtos import (
    PaginatedOutputDTO,
    PaginationInputDTO,
    create_paginated_response,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface


class ListarMisEventosUseCase:
    """Lista eventos en los que el usuario tiene fila en `registros`."""

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(
        self,
        usuario_id: int,
        pagination: PaginationInputDTO,
        nombre_contiene: str | None = None,
    ) -> PaginatedOutputDTO[EventoOutputDTO]:
        total = self._evento_repo.count_inscritos_por_usuario(
            usuario_id, nombre_contiene=nombre_contiene
        )
        eventos = self._evento_repo.list_inscritos_paginated(
            usuario_id=usuario_id,
            limit=pagination.limit,
            offset=pagination.offset,
            nombre_contiene=nombre_contiene,
        )

        eventos_dto = [
            EventoOutputDTO(
                id=evento.id,  # type: ignore[arg-type]
                nombre=evento.nombre,
                descripcion=evento.descripcion,
                fecha_inicio=evento.fecha_inicio,
                fecha_fin=evento.fecha_fin,
                capacidad_maxima=evento.capacidad_maxima,
                estado=evento.estado,
                organizador_id=evento.organizador_id,
                asistentes_registrados=evento.asistentes_registrados,
            )
            for evento in eventos
        ]

        return create_paginated_response(eventos_dto, total, pagination)
