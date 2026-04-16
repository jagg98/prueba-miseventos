"""
Caso de uso: Finalizar un evento.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede finalizarlo
  - El evento debe existir
  - El evento debe estar en estado PUBLICADO para poder finalizarse
  - Transición válida: PUBLICADO → FINALIZADO
"""

from mis_eventos.application.dtos.evento_dtos import (
    FinalizarEventoInputDTO,
    FinalizarEventoOutputDTO,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoNoEncontradoException,
    TransicionEstadoInvalidaException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class FinalizarEventoUseCase:
    """
    Finaliza un evento cambiando su estado a FINALIZADO.

    Validaciones:
      - El evento debe existir
      - Solo el organizador del evento o un ADMIN puede finalizarlo
      - El evento debe estar PUBLICADO (única transición válida a FINALIZADO)
    """

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(
        self, dto: FinalizarEventoInputDTO, usuario: Usuario
    ) -> FinalizarEventoOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene evento_id y usuario_id
            usuario: Entidad Usuario con la info del token

        Returns:
            DTO de salida con el evento actualizado

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            PermisoInsuficienteException: Si el usuario no tiene permisos
            TransicionEstadoInvalidaException: Si el evento no puede finalizarse
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        puede_finalizar = (
            usuario.es_admin() or evento.organizador_id == usuario.id
        )
        if not puede_finalizar:
            raise PermisoInsuficienteException(
                "No tienes permisos para finalizar este evento"
            )

        if not evento.puede_transicionar_a(EstadoEvento.FINALIZADO):
            raise TransicionEstadoInvalidaException(
                evento.estado.value, EstadoEvento.FINALIZADO.value
            )

        evento.estado = EstadoEvento.FINALIZADO
        evento_actualizado = self._evento_repo.update(evento)

        return FinalizarEventoOutputDTO(
            message=f"Evento '{evento_actualizado.nombre}' finalizado correctamente",
            evento_id=evento_actualizado.id,  # type: ignore[arg-type]
            nombre=evento_actualizado.nombre,
            estado=evento_actualizado.estado,
        )
