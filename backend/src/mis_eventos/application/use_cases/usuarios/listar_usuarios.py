"""
Caso de uso: Listar usuarios (administración).

Flujo:
  1. Contar el total de usuarios en el sistema
  2. Obtener la página solicitada vía repositorio (limit + offset)
  3. Mapear entidades a DTOs sin datos sensibles (sin contraseña)
  4. Devolver resultado paginado
"""

from mis_eventos.application.dtos.pagination_dtos import (
    PaginatedOutputDTO,
    PaginationInputDTO,
    create_paginated_response,
)
from mis_eventos.application.dtos.usuario_dtos import UsuarioListItemOutputDTO
from mis_eventos.domain.repositories.usuario_repository import UsuarioRepositoryInterface


class ListarUsuariosUseCase:
    """Lista todos los usuarios con paginación (solo metadatos públicos por usuario)."""

    def __init__(self, usuario_repo: UsuarioRepositoryInterface) -> None:
        self._usuario_repo = usuario_repo

    def execute(
        self, pagination: PaginationInputDTO
    ) -> PaginatedOutputDTO[UsuarioListItemOutputDTO]:
        total = self._usuario_repo.count()
        usuarios = self._usuario_repo.list_paginated(
            pagination.limit,
            pagination.offset,
        )
        items = [
            UsuarioListItemOutputDTO(
                id=u.id,  # type: ignore[arg-type]
                email=u.email,
                nombre=u.nombre,
                rol=u.rol,
                activo=u.activo,
            )
            for u in usuarios
        ]
        return create_paginated_response(items, total, pagination)
