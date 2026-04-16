"""
Caso de uso: Listar eventos que yo organizo.

Solo eventos con `organizador_id = usuario_id` (sin pasar por `registros`).
Para “eventos donde me inscribí”, usar `ListarMisEventosUseCase` (JOIN registros).
"""

from mis_eventos.application.dtos.evento_dtos import EventoOutputDTO
from mis_eventos.application.dtos.pagination_dtos import (
    PaginatedOutputDTO,
    PaginationInputDTO,
    create_paginated_response,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface


class ListarEventosUsuarioUseCase:
    """
    Eventos cuyo organizador es el usuario (panel del organizador).

    No filtra por estado: el creador ve borradores, publicados, etc.
    """

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(
        self,
        usuario_id: int,
        pagination: PaginationInputDTO,
        nombre_contiene: str | None = None,
    ) -> PaginatedOutputDTO[EventoOutputDTO]:
        """
        Ejecuta el caso de uso.

        Args:
            usuario_id: ID del usuario organizador
            pagination: Parámetros de paginación (page, limit)
            nombre_contiene: Texto para filtrar por nombre del evento (parcial, opcional)

        Returns:
            Respuesta paginada con los eventos del usuario
        """
        eventos = self._evento_repo.list_by_usuario_paginated(
            usuario_id=usuario_id,
            limit=pagination.limit,
            offset=pagination.offset,
            nombre_contiene=nombre_contiene,
        )
        total = self._evento_repo.count_by_usuario(
            usuario_id, nombre_contiene=nombre_contiene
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
