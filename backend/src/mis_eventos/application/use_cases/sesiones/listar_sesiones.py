"""
Caso de uso: Listar sesiones de un evento.

Lista todas las sesiones de un evento con paginación.
"""

from mis_eventos.application.dtos.pagination_dtos import (
    PaginatedOutputDTO,
    PaginationInputDTO,
    create_paginated_response,
)
from mis_eventos.application.dtos.sesion_dtos import SesionOutputDTO
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class ListarSesionesPorEventoUseCase:
    """
    Lista las sesiones de un evento con paginación.
    """

    def __init__(
        self,
        sesion_repo: SesionesRepositoryInterface,
        evento_repo: EventosRepositoryInterface,
    ) -> None:
        self._sesion_repo = sesion_repo
        self._evento_repo = evento_repo

    def execute(
        self, evento_id: int, pagination: PaginationInputDTO
    ) -> PaginatedOutputDTO[SesionOutputDTO]:
        """
        Ejecuta el caso de uso.

        Args:
            evento_id: ID del evento
            pagination: Parámetros de paginación

        Returns:
            Respuesta paginada con las sesiones

        Raises:
            EventoNoEncontradoException: Si el evento no existe
        """
        evento = self._evento_repo.get_by_id(evento_id)
        if evento is None:
            raise EventoNoEncontradoException(evento_id)

        sesiones = self._sesion_repo.list_by_evento_paginated(
            evento_id=evento_id,
            limit=pagination.limit,
            offset=pagination.offset,
        )
        total = self._sesion_repo.count_by_evento(evento_id)

        sesiones_dto = [
            SesionOutputDTO(
                id=sesion.id,  # type: ignore[arg-type]
                evento_id=sesion.evento_id,
                nombre=sesion.nombre,
                ponente=sesion.ponente,
                hora_inicio=sesion.hora_inicio,
                hora_fin=sesion.hora_fin,
                capacidad_maxima=sesion.capacidad_maxima,
                sala=sesion.sala,
                asistentes_registrados=sesion.asistentes_registrados,
            )
            for sesion in sesiones
        ]

        return create_paginated_response(sesiones_dto, total, pagination)
