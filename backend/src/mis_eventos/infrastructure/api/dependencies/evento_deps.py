"""
Factories de use cases de eventos.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from mis_eventos.application.use_cases.eventos.actualizar_evento import (
    ActualizarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.cancelar_evento import (
    CancelarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.crear_evento import CrearEventoUseCase
from mis_eventos.application.use_cases.eventos.eliminar_evento import (
    EliminarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.eventos import ListarEventosUseCase
from mis_eventos.application.use_cases.eventos.finalizar_evento import (
    FinalizarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.obtener_evento import (
    ObtenerEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.publicar_evento import (
    PublicarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.usuario_eventos import (
    ListarEventosUsuarioUseCase,
)
from mis_eventos.infrastructure.api.dependencies.common import get_db
from mis_eventos.infrastructure.database.repositories.evento_repository_impl import (
    PostgresEventosRepository,
)
from mis_eventos.infrastructure.database.repositories.registro_repository_impl import (
    PostgresRegistroRepository,
)
from mis_eventos.infrastructure.database.repositories.sesion_repository_impl import (
    PostgresSesionesRepository,
)


def get_listar_eventos_uc(
    db: Session = Depends(get_db),
) -> ListarEventosUseCase:
    """Ensambla el use case de listar eventos."""
    repo = PostgresEventosRepository(db)
    return ListarEventosUseCase(evento_repo=repo)


def get_listar_eventos_usuario_uc(
    db: Session = Depends(get_db),
) -> ListarEventosUsuarioUseCase:
    """Ensambla el use case de listar eventos de un usuario."""
    repo = PostgresEventosRepository(db)
    return ListarEventosUsuarioUseCase(evento_repo=repo)


def get_eliminar_evento_uc(
    db: Session = Depends(get_db),
) -> EliminarEventoUseCase:
    """Ensambla el use case de eliminar evento."""
    evento_repo = PostgresEventosRepository(db)
    sesion_repo = PostgresSesionesRepository(db)
    registro_repo = PostgresRegistroRepository(db)
    return EliminarEventoUseCase(
        evento_repo=evento_repo,
        sesion_repo=sesion_repo,
        registro_repo=registro_repo,
    )


def get_finalizar_evento_uc(
    db: Session = Depends(get_db),
) -> FinalizarEventoUseCase:
    """Ensambla el use case de finalizar evento."""
    repo = PostgresEventosRepository(db)
    return FinalizarEventoUseCase(evento_repo=repo)


def get_crear_evento_uc(
    db: Session = Depends(get_db),
) -> CrearEventoUseCase:
    """Ensambla el use case de crear evento."""
    repo = PostgresEventosRepository(db)
    return CrearEventoUseCase(eventos_repo=repo)


def get_obtener_evento_uc(
    db: Session = Depends(get_db),
) -> ObtenerEventoUseCase:
    """Ensambla el use case de obtener evento por ID."""
    repo = PostgresEventosRepository(db)
    return ObtenerEventoUseCase(evento_repo=repo)


def get_actualizar_evento_uc(
    db: Session = Depends(get_db),
) -> ActualizarEventoUseCase:
    """Ensambla el use case de actualizar evento (valida sesiones)."""
    evento_repo = PostgresEventosRepository(db)
    sesion_repo = PostgresSesionesRepository(db)
    return ActualizarEventoUseCase(
        evento_repo=evento_repo,
        sesion_repo=sesion_repo,
    )


def get_cancelar_evento_uc(
    db: Session = Depends(get_db),
) -> CancelarEventoUseCase:
    """Ensambla el use case de cancelar evento."""
    evento_repo = PostgresEventosRepository(db)
    sesion_repo = PostgresSesionesRepository(db)
    registro_repo = PostgresRegistroRepository(db)
    return CancelarEventoUseCase(
        evento_repo=evento_repo,
        sesion_repo=sesion_repo,
        registro_repo=registro_repo,
    )


def get_publicar_evento_uc(
    db: Session = Depends(get_db),
) -> PublicarEventoUseCase:
    """Ensambla el use case de publicar evento."""
    repo = PostgresEventosRepository(db)
    return PublicarEventoUseCase(evento_repo=repo)
