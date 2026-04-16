"""
Caso de uso: Listar todos los eventos.

Reglas de negocio:
  - ADMIN y ORGANIZADOR: Pueden ver todos los eventos (cualquier estado)
  - ASISTENTE: Solo puede ver eventos con estado PUBLICADO

La verificación del rol se hace usando la entidad Usuario que viene del token.
"""

from mis_eventos.application.dtos.evento_dtos import EventoOutputDTO
from mis_eventos.application.dtos.pagination_dtos import (
    PaginatedOutputDTO,
    PaginationInputDTO,
    create_paginated_response,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface


class ListarEventosUseCase:
    """
    Lista todos los eventos con paginación.

    El filtro de eventos depende del rol del usuario:
      - ADMIN/ORGANIZADOR: Ve todos los eventos
      - ASISTENTE: Solo ve eventos PUBLICADOS
    """

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(
        self,
        pagination: PaginationInputDTO,
        usuario: Usuario,
        nombre_contiene: str | None = None,
    ) -> PaginatedOutputDTO[EventoOutputDTO]:
        """
        Ejecuta el caso de uso.

        Args:
            pagination: Parámetros de paginación (page, limit)
            usuario: Entidad Usuario con la info del token (incluye rol)
            nombre_contiene: Texto para filtrar por nombre del evento (parcial, opcional)

        Returns:
            Respuesta paginada con los eventos según el rol del usuario
        """
        solo_publicados = not usuario.puede_crear_eventos()

        eventos = self._evento_repo.list_paginated(
            limit=pagination.limit,
            offset=pagination.offset,
            solo_publicados=solo_publicados,
            nombre_contiene=nombre_contiene,
        )
        total = self._evento_repo.count(
            solo_publicados=solo_publicados,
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