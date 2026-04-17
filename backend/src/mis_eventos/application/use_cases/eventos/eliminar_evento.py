"""
Caso de uso: Eliminar un evento.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede eliminarlo
  - El evento debe existir
  - El evento no debe tener sesiones asociadas
  - El evento no debe tener registros (inscripciones) asociados
"""

from mis_eventos.application.dtos.evento_dtos import (
    EliminarEventoInputDTO,
    EliminarEventoOutputDTO,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoNoEncontradoException,
    EventoTieneRegistrosException,
    EventoTieneSesionesException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.registro_repository import RegistroRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class EliminarEventoUseCase:
    """
    Elimina un evento del sistema.

    Validaciones:
      - El evento debe existir
      - Solo el organizador del evento o un ADMIN puede eliminarlo
      - El evento no debe tener sesiones asociadas
      - El evento no debe tener registros (inscripciones) asociados
    """

    def __init__(
        self,
        evento_repo: EventosRepositoryInterface,
        sesion_repo: SesionesRepositoryInterface,
        registro_repo: RegistroRepositoryInterface,
    ) -> None:
        self._evento_repo = evento_repo
        self._sesion_repo = sesion_repo
        self._registro_repo = registro_repo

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
            EventoTieneSesionesException: Si el evento tiene sesiones asociadas
            EventoTieneRegistrosException: Si el evento tiene registros asociados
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

        if self._sesion_repo.count_by_evento(dto.evento_id) > 0:
            raise EventoTieneSesionesException(dto.evento_id)

        if self._registro_repo.count_by_evento(dto.evento_id) > 0:
            raise EventoTieneRegistrosException(dto.evento_id)

        self._evento_repo.delete(dto.evento_id)

        return EliminarEventoOutputDTO(
            message=f"Evento '{evento.nombre}' eliminado correctamente",
            evento_id=dto.evento_id,
        )
