"""
Caso de uso: Eliminar un evento.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede eliminarlo
  - El evento debe existir
"""

from mis_eventos.application.dtos.evento_dtos import (
    EliminarEventoInputDTO,
    EliminarEventoOutputDTO,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface


class EliminarEventoUseCase:
    """
    Elimina un evento del sistema.

    Validaciones:
      - El evento debe existir
      - Solo el organizador del evento o un ADMIN puede eliminarlo
    """

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(
        self, dto: EliminarEventoInputDTO, usuario: Usuario
    ) -> EliminarEventoOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene evento_id y usuario_id
            usuario: Entidad Usuario con la info del token

        Returns:
            DTO de salida con mensaje de confirmación

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            PermisoInsuficienteException: Si el usuario no tiene permisos
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        puede_eliminar = (
            usuario.es_admin() or evento.organizador_id == usuario.id
        )
        if not puede_eliminar:
            raise PermisoInsuficienteException(
                "No tienes permisos para eliminar este evento"
            )

        self._evento_repo.delete(dto.evento_id)

        return EliminarEventoOutputDTO(
            message=f"Evento '{evento.nombre}' eliminado correctamente",
            evento_id=dto.evento_id,
        )
