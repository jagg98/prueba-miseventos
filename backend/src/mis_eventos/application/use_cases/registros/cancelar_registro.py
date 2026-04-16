"""
Caso de uso: Cancelar registro (inscripción) de un evento.

Un usuario cancela su propia inscripción a un evento.

Reglas de negocio:
  - El evento debe existir
  - El usuario debe estar registrado en el evento
"""

from mis_eventos.application.dtos.registro_dtos import (
    CancelarRegistroInputDTO,
    CancelarRegistroOutputDTO,
)
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.exceptions.registro_exceptions import (
    RegistroNoEncontradoException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.registro_repository import RegistroRepositoryInterface


class CancelarRegistroUseCase:
    """
    Cancela el registro de un usuario en un evento.

    El usuario puede cancelar su propia inscripción.
    """

    def __init__(
        self,
        registro_repo: RegistroRepositoryInterface,
        evento_repo: EventosRepositoryInterface,
    ) -> None:
        self._registro_repo = registro_repo
        self._evento_repo = evento_repo

    def execute(self, dto: CancelarRegistroInputDTO) -> CancelarRegistroOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene evento_id y usuario_id

        Returns:
            DTO con información de la cancelación

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            RegistroNoEncontradoException: Si el usuario no está registrado
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        if not self._registro_repo.existe_registro(dto.usuario_id, dto.evento_id):
            raise RegistroNoEncontradoException()

        self._registro_repo.delete_by_usuario_evento(dto.usuario_id, dto.evento_id)
        self._evento_repo.decrement_capacidad_actual(dto.evento_id)

        return CancelarRegistroOutputDTO(
            message=f"Has cancelado tu registro en '{evento.nombre}'",
            evento_id=evento.id,  # type: ignore[arg-type]
            evento_nombre=evento.nombre,
            usuario_id=dto.usuario_id,
        )
