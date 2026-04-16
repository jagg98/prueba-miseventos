"""
Caso de uso: Eliminar una sesión.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede eliminar sesiones
  - La sesión debe existir
"""

from mis_eventos.application.dtos.sesion_dtos import (
    EliminarSesionInputDTO,
    EliminarSesionOutputDTO,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.sesion_exceptions import SesionNoEncontradaException
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class EliminarSesionUseCase:
    """
    Elimina una sesión de un evento.

    Validaciones:
      - La sesión debe existir
      - Solo el organizador del evento o admin puede eliminar sesiones
    """

    def __init__(
        self,
        sesion_repo: SesionesRepositoryInterface,
        evento_repo: EventosRepositoryInterface,
    ) -> None:
        self._sesion_repo = sesion_repo
        self._evento_repo = evento_repo

    def execute(
        self, dto: EliminarSesionInputDTO, usuario: Usuario
    ) -> EliminarSesionOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Contiene el sesion_id
            usuario: Usuario autenticado

        Returns:
            DTO con mensaje de confirmación

        Raises:
            SesionNoEncontradaException: Si la sesión no existe
            PermisoInsuficienteException: Si el usuario no tiene permisos
        """
        sesion = self._sesion_repo.get_by_id(dto.sesion_id)
        if sesion is None:
            raise SesionNoEncontradaException(dto.sesion_id)

        evento = self._evento_repo.get_by_id(sesion.evento_id)
        puede_eliminar = (
            usuario.es_admin() or (evento and evento.organizador_id == usuario.id)
        )
        if not puede_eliminar:
            raise PermisoInsuficienteException(
                "No tienes permisos para eliminar esta sesión"
            )

        self._sesion_repo.delete(dto.sesion_id)

        return EliminarSesionOutputDTO(
            message=f"Sesión '{sesion.nombre}' eliminada correctamente",
            sesion_id=dto.sesion_id,
        )
