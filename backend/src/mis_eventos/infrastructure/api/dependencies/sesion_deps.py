"""
Factories de use cases de sesiones (charlas dentro de un evento).
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from mis_eventos.application.use_cases.sesiones.cancelar_asistencia_sesion import (
    CancelarAsistenciaSesionUseCase,
)
from mis_eventos.application.use_cases.sesiones.crear_sesion import CrearSesionUseCase
from mis_eventos.application.use_cases.sesiones.eliminar_sesion import (
    EliminarSesionUseCase,
)
from mis_eventos.application.use_cases.sesiones.listar_sesiones import (
    ListarSesionesPorEventoUseCase,
)
from mis_eventos.application.use_cases.sesiones.obtener_sesion import (
    ObtenerSesionUseCase,
)
from mis_eventos.application.use_cases.sesiones.registrar_asistencia_sesion import (
    RegistrarAsistenciaSesionUseCase,
)
from mis_eventos.infrastructure.api.dependencies.common import get_db
from mis_eventos.infrastructure.database.repositories.asistencia_sesion_repository_impl import (
    PostgresAsistenciaSesionRepository,
)
from mis_eventos.infrastructure.database.repositories.evento_repository_impl import (
    PostgresEventosRepository,
)
from mis_eventos.infrastructure.database.repositories.registro_repository_impl import (
    PostgresRegistroRepository,
)
from mis_eventos.infrastructure.database.repositories.sesion_repository_impl import (
    PostgresSesionesRepository,
)


def get_crear_sesion_uc(
    db: Session = Depends(get_db),
) -> CrearSesionUseCase:
    """Ensambla el use case de crear sesión."""
    sesion_repo = PostgresSesionesRepository(db)
    evento_repo = PostgresEventosRepository(db)
    return CrearSesionUseCase(
        sesion_repo=sesion_repo,
        evento_repo=evento_repo,
    )


def get_listar_sesiones_uc(
    db: Session = Depends(get_db),
) -> ListarSesionesPorEventoUseCase:
    """Ensambla el use case de listar sesiones de un evento."""
    sesion_repo = PostgresSesionesRepository(db)
    evento_repo = PostgresEventosRepository(db)
    return ListarSesionesPorEventoUseCase(
        sesion_repo=sesion_repo,
        evento_repo=evento_repo,
    )


def get_obtener_sesion_uc(
    db: Session = Depends(get_db),
) -> ObtenerSesionUseCase:
    """Ensambla el use case de obtener sesión por ID."""
    sesion_repo = PostgresSesionesRepository(db)
    return ObtenerSesionUseCase(sesion_repo=sesion_repo)


def get_eliminar_sesion_uc(
    db: Session = Depends(get_db),
) -> EliminarSesionUseCase:
    """Ensambla el use case de eliminar sesión."""
    sesion_repo = PostgresSesionesRepository(db)
    evento_repo = PostgresEventosRepository(db)
    return EliminarSesionUseCase(
        sesion_repo=sesion_repo,
        evento_repo=evento_repo,
    )


def get_registrar_asistencia_sesion_uc(
    db: Session = Depends(get_db),
) -> RegistrarAsistenciaSesionUseCase:
    """Ensambla el use case de registrar asistencia a sesión."""
    asistencia_repo = PostgresAsistenciaSesionRepository(db)
    sesion_repo = PostgresSesionesRepository(db)
    evento_repo = PostgresEventosRepository(db)
    registro_repo = PostgresRegistroRepository(db)
    return RegistrarAsistenciaSesionUseCase(
        asistencia_repo=asistencia_repo,
        sesion_repo=sesion_repo,
        evento_repo=evento_repo,
        registro_repo=registro_repo,
    )


def get_cancelar_asistencia_sesion_uc(
    db: Session = Depends(get_db),
) -> CancelarAsistenciaSesionUseCase:
    """Ensambla el use case de cancelar asistencia a sesión."""
    asistencia_repo = PostgresAsistenciaSesionRepository(db)
    sesion_repo = PostgresSesionesRepository(db)
    return CancelarAsistenciaSesionUseCase(
        asistencia_repo=asistencia_repo,
        sesion_repo=sesion_repo,
    )
