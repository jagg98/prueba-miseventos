"""
Caso de uso: Registrar asistencia de un usuario a una sesión.

Reglas de negocio:
  - La sesión debe existir
  - El evento de la sesión debe estar PUBLICADO
  - La sesión debe tener capacidad disponible
  - El usuario no debe estar ya registrado en la sesión
  - El usuario debe estar inscrito en el evento (tabla registros)
"""

from mis_eventos.application.dtos.sesion_dtos import (
    RegistrarAsistenciaSesionInputDTO,
    RegistrarAsistenciaSesionOutputDTO,
)
from mis_eventos.domain.entities.asistencia_sesion_entity import AsistenciaSesion
from mis_eventos.domain.exceptions.evento_exceptions import EventoCanceladoFinalizadoException
from mis_eventos.domain.exceptions.registro_exceptions import UsuarioNoInscritoEnEventoException
from mis_eventos.domain.exceptions.sesion_exceptions import (
    SesionLlenaException,
    SesionNoEncontradaException,
    UsuarioYaRegistradoEnSesionException,
)
from mis_eventos.domain.repositories.asistencia_sesion_repository import (
    AsistenciaSesionRepositoryInterface,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.registro_repository import RegistroRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class RegistrarAsistenciaSesionUseCase:
    """
    Registra la asistencia de un usuario a una sesión.

    Validaciones:
      - La sesión debe existir
      - El evento debe aceptar registros (PUBLICADO)
      - La sesión debe tener capacidad
      - El usuario no debe estar ya registrado en la sesión
      - El usuario debe estar inscrito en el evento
    """

    def __init__(
        self,
        asistencia_repo: AsistenciaSesionRepositoryInterface,
        sesion_repo: SesionesRepositoryInterface,
        evento_repo: EventosRepositoryInterface,
        registro_repo: RegistroRepositoryInterface,
    ) -> None:
        self._asistencia_repo = asistencia_repo
        self._sesion_repo = sesion_repo
        self._evento_repo = evento_repo
        self._registro_repo = registro_repo

    def execute(
        self, dto: RegistrarAsistenciaSesionInputDTO
    ) -> RegistrarAsistenciaSesionOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene sesion_id y usuario_id

        Returns:
            DTO con información del registro

        Raises:
            SesionNoEncontradaException: Si la sesión no existe
            EventoCanceladoFinalizadoException: Si el evento no acepta registros
            SesionLlenaException: Si la sesión está llena
            UsuarioYaRegistradoEnSesionException: Si ya está registrado
            UsuarioNoInscritoEnEventoException: Si no está inscrito en el evento
        """
        sesion = self._sesion_repo.get_by_id(dto.sesion_id)
        if sesion is None:
            raise SesionNoEncontradaException(dto.sesion_id)

        evento = self._evento_repo.get_by_id(sesion.evento_id)
        if evento is None or not evento.acepta_registros():
            raise EventoCanceladoFinalizadoException(sesion.evento_id)

        if not self._registro_repo.existe_registro(dto.usuario_id, sesion.evento_id):
            raise UsuarioNoInscritoEnEventoException()

        if not sesion.tiene_capacidad():
            raise SesionLlenaException(dto.sesion_id)

        if self._asistencia_repo.existe_asistencia(dto.usuario_id, dto.sesion_id):
            raise UsuarioYaRegistradoEnSesionException(dto.usuario_id, dto.sesion_id)

        asistencia = AsistenciaSesion(
            usuario_id=dto.usuario_id,
            sesion_id=dto.sesion_id,
        )
        asistencia_creada = self._asistencia_repo.create(asistencia)
        self._sesion_repo.increment_capacidad_actual(dto.sesion_id)

        return RegistrarAsistenciaSesionOutputDTO(
            message=f"Te has registrado exitosamente en la sesión '{sesion.nombre}'",
            asistencia_id=asistencia_creada.id,  # type: ignore[arg-type]
            sesion_id=sesion.id,  # type: ignore[arg-type]
            sesion_nombre=sesion.nombre,
            usuario_id=dto.usuario_id,
            fecha_registro=asistencia_creada.fecha_registro,
        )
