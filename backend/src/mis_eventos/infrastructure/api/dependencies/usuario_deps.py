"""
Factories de use cases de administración de usuarios (listado, rol, inactivar).
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from mis_eventos.application.use_cases.usuarios.cambio_rol_usuario import (
    CambioRolUsuarioUseCase,
)
from mis_eventos.application.use_cases.usuarios.inactivar_usuario import (
    InactivarUsuarioUseCase,
)
from mis_eventos.application.use_cases.usuarios.listar_usuarios import (
    ListarUsuariosUseCase,
)
from mis_eventos.infrastructure.api.dependencies.common import get_db
from mis_eventos.infrastructure.database.repositories.usuario_repository_impl import (
    PostgresUsuarioRepository,
)


def get_listar_usuarios_uc(
    db: Session = Depends(get_db),
) -> ListarUsuariosUseCase:
    """Ensambla el caso de uso de listar usuarios con paginación."""
    repo = PostgresUsuarioRepository(db)
    return ListarUsuariosUseCase(usuario_repo=repo)


def get_cambio_rol_usuario_uc(
    db: Session = Depends(get_db),
) -> CambioRolUsuarioUseCase:
    """Ensambla el caso de uso de cambio de rol."""
    repo = PostgresUsuarioRepository(db)
    return CambioRolUsuarioUseCase(usuario_repo=repo)


def get_inactivar_usuario_uc(
    db: Session = Depends(get_db),
) -> InactivarUsuarioUseCase:
    """Ensambla el caso de uso de inactivar usuario."""
    repo = PostgresUsuarioRepository(db)
    return InactivarUsuarioUseCase(usuario_repo=repo)
