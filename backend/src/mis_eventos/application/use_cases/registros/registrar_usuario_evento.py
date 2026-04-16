"""
Caso de uso: Registrar usuario en un evento.

Un usuario se registra a sí mismo en un evento publicado.

Reglas de negocio (validaciones usando la entidad Evento):
  - El evento debe existir
  - El evento debe estar PUBLICADO (acepta_registros)
  - El evento no debe estar lleno (tiene_capacidad)
  - El usuario no debe estar ya registrado
"""

from mis_eventos.application.dtos.registro_dtos import (
    RegistrarUsuarioEventoInputDTO,
    RegistrarUsuarioEventoOutputDTO,
)
from mis_eventos.domain.entities.registro_entity import Registro
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoCanceladoFinalizadoException,
    EventoLlenoException,
    EventoNoEncontradoException,
)
from mis_eventos.domain.exceptions.registro_exceptions import (
    UsuarioYaRegistradoException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.registro_repository import RegistroRepositoryInterface


class RegistrarUsuarioEventoUseCase:
    """
    Registra un usuario en un evento.

    El usuario puede registrarse a sí mismo en eventos PUBLICADOS
    que tengan capacidad disponible.
    """

    def __init__(
        self,
        registro_repo: RegistroRepositoryInterface,
        evento_repo: EventosRepositoryInterface,
    ) -> None:
        self._registro_repo = registro_repo
        self._evento_repo = evento_repo

    def execute(
        self, dto: RegistrarUsuarioEventoInputDTO
    ) -> RegistrarUsuarioEventoOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene evento_id y usuario_id

        Returns:
            DTO con información del registro creado

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            EventoCanceladoFinalizadoException: Si el evento no acepta registros
            EventoLlenoException: Si el evento está lleno
            UsuarioYaRegistradoException: Si el usuario ya está registrado
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        if not evento.acepta_registros():
            raise EventoCanceladoFinalizadoException(dto.evento_id)

        if not evento.tiene_capacidad():
            raise EventoLlenoException(dto.evento_id)

        if self._registro_repo.existe_registro(dto.usuario_id, dto.evento_id):
            raise UsuarioYaRegistradoException(
                nombre_usuario=str(dto.usuario_id),
                nombre_evento=evento.nombre,
            )

        registro = Registro(
            usuario_id=dto.usuario_id,
            evento_id=dto.evento_id,
        )
        registro_creado = self._registro_repo.create(registro)
        self._evento_repo.increment_capacidad_actual(dto.evento_id)

        return RegistrarUsuarioEventoOutputDTO(
            message=f"Te has registrado exitosamente en '{evento.nombre}'",
            registro_id=registro_creado.id,  # type: ignore[arg-type]
            evento_id=evento.id,  # type: ignore[arg-type]
            evento_nombre=evento.nombre,
            usuario_id=dto.usuario_id,
            fecha_registro=registro_creado.fecha_registro,
        )
