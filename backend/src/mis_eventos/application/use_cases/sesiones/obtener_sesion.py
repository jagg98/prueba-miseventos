"""
Caso de uso: Obtener una sesión por ID.
"""

from mis_eventos.application.dtos.sesion_dtos import SesionOutputDTO
from mis_eventos.domain.exceptions.sesion_exceptions import SesionNoEncontradaException
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class ObtenerSesionUseCase:
    """
    Obtiene una sesión por su ID.
    """

    def __init__(self, sesion_repo: SesionesRepositoryInterface) -> None:
        self._sesion_repo = sesion_repo

    def execute(self, sesion_id: int) -> SesionOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            sesion_id: ID de la sesión

        Returns:
            DTO con la información de la sesión

        Raises:
            SesionNoEncontradaException: Si la sesión no existe
        """
        sesion = self._sesion_repo.get_by_id(sesion_id)
        if sesion is None:
            raise SesionNoEncontradaException(sesion_id)

        return SesionOutputDTO(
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
