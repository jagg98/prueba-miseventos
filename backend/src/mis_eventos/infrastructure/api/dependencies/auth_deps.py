"""
Factories de use cases de autenticación (registro y login).
"""

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from mis_eventos.application.use_cases.usuarios.autenticar_usuario import (
    AutenticarUsuarioUseCase,
)
from mis_eventos.application.use_cases.usuarios.registrar_usuario import (
    RegistrarUsuarioUseCase,
)
from mis_eventos.infrastructure.api.dependencies.common import get_db
from mis_eventos.infrastructure.database.repositories.usuario_repository_impl import (
    PostgresUsuarioRepository,
)


def get_registrar_usuario_uc(
    request: Request,
    db: Session = Depends(get_db),
) -> RegistrarUsuarioUseCase:
    """Ensambla el use case de registro con la sesión de DB del request."""
    container = request.app.container  # type: ignore[union-attr]
    repo = PostgresUsuarioRepository(db)
    return RegistrarUsuarioUseCase(
        usuario_repo=repo,
        password_service=container.password_service(),
        auth_token_service=container.auth_token_service(),
    )


def get_autenticar_usuario_uc(
    request: Request,
    db: Session = Depends(get_db),
) -> AutenticarUsuarioUseCase:
    """Ensambla el use case de login con la sesión de DB del request."""
    container = request.app.container  # type: ignore[union-attr]
    repo = PostgresUsuarioRepository(db)
    return AutenticarUsuarioUseCase(
        usuario_repo=repo,
        password_service=container.password_service(),
        auth_token_service=container.auth_token_service(),
    )
