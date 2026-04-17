"""
Caso de uso: Cancelar un evento.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede cancelarlo
  - El evento debe existir
  - El evento debe estar en un estado que permita la transición a CANCELADO
  - El evento no debe tener sesiones asociadas
  - El evento no debe tener registros (inscripciones) asociados
"""

from mis_eventos.application.dtos.evento_dtos import (
    CancelarEventoInputDTO,
    CancelarEventoOutputDTO,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoNoEncontradoException,
    EventoTieneRegistrosException,
    EventoTieneSesionesException,
    TransicionEstadoInvalidaException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.registro_repository import RegistroRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class CancelarEventoUseCase:
    """
    Cancela un evento cambiando su estado a CANCELADO.

    Validaciones:
      - El evento debe existir
      - Solo el organizador del evento o un ADMIN puede cancelarlo
      - El evento debe estar en un estado que permita transición a CANCELADO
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
        self, dto: CancelarEventoInputDTO, usuario: Usuario
    ) -> CancelarEventoOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene evento_id y usuario_id
            usuario: Entidad Usuario con la info del token

        Returns:
            DTO de salida con el evento cancelado

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            PermisoInsuficienteException: Si el usuario no tiene permisos
            TransicionEstadoInvalidaException: Si el evento no puede cancelarse
            EventoTieneSesionesException: Si el evento tiene sesiones asociadas
            EventoTieneRegistrosException: Si el evento tiene registros asociados
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        puede_cancelar = (
            usuario.es_admin() or evento.organizador_id == usuario.id
        )
        if not puede_cancelar:
            raise PermisoInsuficienteException(
                "No tienes permisos para cancelar este evento"
            )

        if not evento.puede_transicionar_a(EstadoEvento.CANCELADO):
            raise TransicionEstadoInvalidaException(
                evento.estado.value, EstadoEvento.CANCELADO.value
            )

        if self._sesion_repo.count_by_evento(dto.evento_id) > 0:
            raise EventoTieneSesionesException(dto.evento_id)

        if self._registro_repo.count_by_evento(dto.evento_id) > 0:
            raise EventoTieneRegistrosException(dto.evento_id)

        evento.estado = EstadoEvento.CANCELADO
        evento_actualizado = self._evento_repo.update(evento)

        return CancelarEventoOutputDTO(
            message=f"Evento '{evento_actualizado.nombre}' cancelado correctamente",
            evento_id=evento_actualizado.id,  # type: ignore[arg-type]
            nombre=evento_actualizado.nombre,
            estado=evento_actualizado.estado,
        )
