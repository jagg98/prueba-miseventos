"""
Caso de uso: Inactivar Usuario.

Flujo:
  1. Rechazar si el ejecutor intenta inactivarse a sí mismo
  2. Verificar que el usuario objetivo existe
  3. Cambiar activo a False y persistir
  4. Devolver DTO con mensaje de éxito
"""


from mis_eventos.application.dtos.usuario_dtos import (
    InactivarUsuarioInputDTO,
    InactivarUsuarioOutputDTO,
)
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.usuario_exceptions import UsuarioNoEncontradoException
from mis_eventos.domain.repositories.usuario_repository import UsuarioRepositoryInterface


class InactivarUsuarioUseCase:
    def __init__(self, usuario_repo: UsuarioRepositoryInterface) -> None:
        self._usuario_repo = usuario_repo

    def execute(self, dto: InactivarUsuarioInputDTO) -> InactivarUsuarioOutputDTO:
        if dto.ejecutor_id == dto.usuario_id:
            raise PermisoInsuficienteException(
                "No puedes inactivar tu propia cuenta desde esta operación"
            )

        if not self._usuario_repo.id_exists(dto.usuario_id):
            raise UsuarioNoEncontradoException(dto.usuario_id)

        usuario = self._usuario_repo.inactivar(dto.usuario_id)

        if usuario is None:
            raise UsuarioNoEncontradoException(dto.usuario_id)

        return InactivarUsuarioOutputDTO(
            message="Usuario inactivado correctamente",
            usuario_id=dto.usuario_id,
            nombre=usuario.nombre,
        )