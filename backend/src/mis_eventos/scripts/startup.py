"""
Script de inicio para el contenedor Docker.

Orquesta:
1. Esperar a que la DB esté disponible
2. Ejecutar migraciones (opcional)
3. Crear usuario admin (opcional)
4. Iniciar el servidor

Uso:
  python -m mis_eventos.scripts.startup
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from mis_eventos.infrastructure.config import Settings
from mis_eventos.infrastructure.database.session import Database
from mis_eventos.infrastructure.logging import get_logger, setup_logging

settings = Settings()
logger = setup_logging(settings)
startup_logger = get_logger("startup")


def wait_for_database(max_retries: int = 30, delay: int = 2) -> bool:
    """
    Espera a que la base de datos esté disponible.

    Args:
        max_retries: Número máximo de intentos
        delay: Segundos entre intentos

    Returns:
        True si la conexión es exitosa, False si se agotaron los intentos
    """
    startup_logger.info("Esperando a que la base de datos esté disponible...")

    db = Database(
        db_url=settings.database_url,
        echo=False,
        pool_size=1,
        max_overflow=0,
    )

    for attempt in range(1, max_retries + 1):
        startup_logger.info(f"Intento {attempt}/{max_retries}...")

        if db.check_connection():
            startup_logger.info("Base de datos lista")
            db.dispose()
            return True

        if attempt < max_retries:
            startup_logger.warning(f"Reintentando en {delay} segundos...")
            time.sleep(delay)

    startup_logger.error("No se pudo conectar a la base de datos")
    db.dispose()
    return False


def run_migrations() -> bool:
    """
    Ejecuta las migraciones con Alembic.

    Returns:
        True si las migraciones fueron exitosas
    """
    startup_logger.info("Ejecutando migraciones de base de datos...")

    backend_dir = Path(__file__).resolve().parent.parent.parent.parent
    alembic_ini = backend_dir / "alembic.ini"

    if not alembic_ini.exists():
        startup_logger.warning(f"No se encontró alembic.ini en {alembic_ini}")
        startup_logger.warning("Saltando migraciones")
        return True

    try:
        result = subprocess.run(
            ["alembic", "upgrade", "head"],
            cwd=backend_dir,
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode == 0:
            startup_logger.info("Migraciones completadas exitosamente")
            if result.stdout:
                for line in result.stdout.strip().split("\n"):
                    startup_logger.debug(f"  {line}")
            return True
        else:
            startup_logger.error(f"Error en migraciones: {result.stderr}")
            return False

    except FileNotFoundError:
        startup_logger.error("Alembic no está instalado")
        return False
    except Exception as e:
        startup_logger.error(f"Error ejecutando migraciones: {e}")
        return False


def create_admin_user() -> bool:
    """
    Crea el usuario administrador inicial.

    Returns:
        True si el admin se creó o ya existía
    """
    startup_logger.info("Verificando usuario administrador...")

    try:
        from mis_eventos.scripts.create_admin import create_admin

        create_admin()
        return True

    except Exception as e:
        startup_logger.error(f"Error creando usuario admin: {e}")
        return False


def start_server() -> None:
    """Inicia el servidor uvicorn."""
    import uvicorn

    startup_logger.info("=" * 50)
    startup_logger.info(f"Iniciando {settings.app_name} v{settings.app_version}")
    startup_logger.info(f"Debug: {settings.debug}")
    startup_logger.info("=" * 50)

    uvicorn.run(
        "mis_eventos.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="debug" if settings.debug else "info",
    )


def main() -> None:
    """Punto de entrada principal del startup."""
    startup_logger.info("=" * 50)
    startup_logger.info("INICIANDO MIS EVENTOS BACKEND")
    startup_logger.info("=" * 50)

    if not wait_for_database():
        startup_logger.critical("Abortando: No se pudo conectar a la base de datos")
        sys.exit(1)

    if settings.run_migrations:
        if not run_migrations():
            startup_logger.critical("Abortando: Falló la ejecución de migraciones")
            sys.exit(1)
    else:
        startup_logger.info("Saltando migraciones (RUN_MIGRATIONS=False)")

    if settings.create_admin_on_startup:
        if not create_admin_user():
            startup_logger.warning("No se pudo crear el usuario admin")
    else:
        startup_logger.info("Saltando creación de admin (CREATE_ADMIN_ON_STARTUP=False)")

    start_server()


if __name__ == "__main__":
    main()
