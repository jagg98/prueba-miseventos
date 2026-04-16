"""
Caso de uso: Cambio de rol de usuario.

Flujo:
  1. Rechazar si el ejecutor intenta cambiar su propio rol
  2. Verificar que el usuario objetivo existe
  3. Cambiar el rol y persistir
  4. Devolver DTO con mensaje de éxito
"""

from mis_eventos.application.dtos.usuario_dtos import (
    CambioRolUsuarioInputDTO,
    CambioRolUsuarioOutputDTO,
)
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.usuario_exceptions import UsuarioNoEncontradoException
from mis_eventos.domain.repositories.usuario_repository import UsuarioRepositoryInterface


class CambioRolUsuarioUseCase:
    def __init__(self, usuario_repo: UsuarioRepositoryInterface) -> None:
        self._usuario_repo = usuario_repo

    def execute(self, dto: CambioRolUsuarioInputDTO) -> CambioRolUsuarioOutputDTO:
        if dto.ejecutor_id == dto.usuario_id:
            raise PermisoInsuficienteException(
                "No puedes cambiar tu propio rol desde esta operación"
            )

        if not self._usuario_repo.id_exists(dto.usuario_id):
            raise UsuarioNoEncontradoException(dto.usuario_id)

        usuario = self._usuario_repo.cambiar_rol(dto.usuario_id, dto.rol.value)

        if usuario is None:
            raise UsuarioNoEncontradoException(dto.usuario_id)

        return CambioRolUsuarioOutputDTO(
            message="Rol cambiado correctamente",
            usuario_id=usuario.id,  # type: ignore[arg-type]
            nombre=usuario.nombre,
            rol=usuario.rol,
        )
