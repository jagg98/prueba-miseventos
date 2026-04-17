"""
Caso de uso: Publicar un evento.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede publicarlo
  - El evento debe existir
  - El evento debe estar en estado BORRADOR para poder publicarse
  - Transición válida: BORRADOR → PUBLICADO
"""

from mis_eventos.application.dtos.evento_dtos import (
    PublicarEventoInputDTO,
    PublicarEventoOutputDTO,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoNoEncontradoException,
    TransicionEstadoInvalidaException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class PublicarEventoUseCase:
    """
    Publica un evento cambiando su estado de BORRADOR a PUBLICADO.

    Validaciones:
      - El evento debe existir
      - Solo el organizador del evento o un ADMIN puede publicarlo
      - El evento debe estar en estado BORRADOR (única transición válida a PUBLICADO)
    """

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(
        self, dto: PublicarEventoInputDTO, usuario: Usuario
    ) -> PublicarEventoOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene evento_id y usuario_id
            usuario: Entidad Usuario con la info del token

        Returns:
            DTO de salida con el evento publicado

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            PermisoInsuficienteException: Si el usuario no tiene permisos
            TransicionEstadoInvalidaException: Si el evento no puede publicarse
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        puede_publicar = (
            usuario.es_admin() or evento.organizador_id == usuario.id
        )
        if not puede_publicar:
            raise PermisoInsuficienteException(
                "No tienes permisos para publicar este evento"
            )

        if not evento.puede_transicionar_a(EstadoEvento.PUBLICADO):
            raise TransicionEstadoInvalidaException(
                evento.estado.value, EstadoEvento.PUBLICADO.value
            )

        evento.estado = EstadoEvento.PUBLICADO
        evento_actualizado = self._evento_repo.update(evento)

        return PublicarEventoOutputDTO(
            message=f"Evento '{evento_actualizado.nombre}' publicado correctamente",
            evento_id=evento_actualizado.id,  # type: ignore[arg-type]
            nombre=evento_actualizado.nombre,
            estado=evento_actualizado.estado,
        )
