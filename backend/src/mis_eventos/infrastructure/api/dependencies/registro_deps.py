"""
Factories de use cases de registros (inscripciones a eventos).
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from mis_eventos.application.use_cases.registros.cancelar_registro import (
    CancelarRegistroUseCase,
)
from mis_eventos.application.use_cases.registros.listar_mis_eventos import (
    ListarMisEventosUseCase,
)
from mis_eventos.application.use_cases.registros.registrar_usuario_evento import (
    RegistrarUsuarioEventoUseCase,
)
from mis_eventos.infrastructure.api.dependencies.common import get_db
from mis_eventos.infrastructure.database.repositories.evento_repository_impl import (
    PostgresEventosRepository,
)
from mis_eventos.infrastructure.database.repositories.registro_repository_impl import (
    PostgresRegistroRepository,
)


def get_registrar_usuario_evento_uc(
    db: Session = Depends(get_db),
) -> RegistrarUsuarioEventoUseCase:
    """Ensambla el use case de registrar usuario en evento."""
    registro_repo = PostgresRegistroRepository(db)
    evento_repo = PostgresEventosRepository(db)
    return RegistrarUsuarioEventoUseCase(
        registro_repo=registro_repo,
        evento_repo=evento_repo,
    )


def get_cancelar_registro_uc(
    db: Session = Depends(get_db),
) -> CancelarRegistroUseCase:
    """Ensambla el use case de cancelar registro."""
    registro_repo = PostgresRegistroRepository(db)
    evento_repo = PostgresEventosRepository(db)
    return CancelarRegistroUseCase(
        registro_repo=registro_repo,
        evento_repo=evento_repo,
    )


def get_listar_mis_eventos_uc(
    db: Session = Depends(get_db),
) -> ListarMisEventosUseCase:
    """Ensambla el use case de listar eventos donde el usuario está inscrito."""
    evento_repo = PostgresEventosRepository(db)
    return ListarMisEventosUseCase(evento_repo=evento_repo)
