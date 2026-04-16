"""
Caso de uso: Cancelar asistencia de un usuario a una sesión.

Reglas de negocio:
  - La sesión debe existir
  - El usuario debe estar registrado en la sesión
"""

from mis_eventos.application.dtos.sesion_dtos import (
    CancelarAsistenciaSesionInputDTO,
    CancelarAsistenciaSesionOutputDTO,
)
from mis_eventos.domain.exceptions.sesion_exceptions import (
    RegistroSesionNoEncontradoException,
    SesionNoEncontradaException,
)
from mis_eventos.domain.repositories.asistencia_sesion_repository import (
    AsistenciaSesionRepositoryInterface,
)
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class CancelarAsistenciaSesionUseCase:
    """
    Cancela la asistencia de un usuario a una sesión.

    Validaciones:
      - La sesión debe existir
      - El usuario debe estar registrado
    """

    def __init__(
        self,
        asistencia_repo: AsistenciaSesionRepositoryInterface,
        sesion_repo: SesionesRepositoryInterface,
    ) -> None:
        self._asistencia_repo = asistencia_repo
        self._sesion_repo = sesion_repo

    def execute(
        self, dto: CancelarAsistenciaSesionInputDTO
    ) -> CancelarAsistenciaSesionOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene sesion_id y usuario_id

        Returns:
            DTO con información de la cancelación

        Raises:
            SesionNoEncontradaException: Si la sesión no existe
            RegistroSesionNoEncontradoException: Si no está registrado
        """
        sesion = self._sesion_repo.get_by_id(dto.sesion_id)
        if sesion is None:
            raise SesionNoEncontradaException(dto.sesion_id)

        if not self._asistencia_repo.existe_asistencia(dto.usuario_id, dto.sesion_id):
            raise RegistroSesionNoEncontradoException()

        self._asistencia_repo.delete_by_usuario_sesion(dto.usuario_id, dto.sesion_id)
        self._sesion_repo.decrement_capacidad_actual(dto.sesion_id)

        return CancelarAsistenciaSesionOutputDTO(
            message=f"Has cancelado tu asistencia a la sesión '{sesion.nombre}'",
            sesion_id=sesion.id,  # type: ignore[arg-type]
            sesion_nombre=sesion.nombre,
            usuario_id=dto.usuario_id,
        )
