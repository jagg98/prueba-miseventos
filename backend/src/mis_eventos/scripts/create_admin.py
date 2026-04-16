"""
Script de seed: Crear usuario administrador inicial.

Se ejecuta UNA vez al desplegar la app por primera vez.
Las credenciales se leen de las variables de entorno (.env).

Uso:
  poetry run python -m mis_eventos.scripts.create_admin

Si el admin ya existe (mismo email), no hace nada.
"""

from __future__ import annotations

import sys

from mis_eventos.domain.value_objects.rol_usuario import RolUsuario
from mis_eventos.infrastructure.auth.password_service import BcryptPasswordService
from mis_eventos.infrastructure.config import Settings
from mis_eventos.infrastructure.database.models.usuario_model import UsuarioModel
from mis_eventos.infrastructure.database.session import Database
from mis_eventos.infrastructure.logging import get_logger

logger = get_logger("seed.admin")


def create_admin() -> bool:
    """
    Crea el usuario administrador inicial.

    Returns:
        True si el admin se creó o ya existía, False si hubo error
    """
    settings = Settings()
    db = Database(
        db_url=settings.database_url,
        echo=False,
        pool_size=1,
        max_overflow=0,
    )

    password_service = BcryptPasswordService()

    session_gen = db.session()
    session = next(session_gen)

    try:
        existing = (
            session.query(UsuarioModel)
            .filter(UsuarioModel.email == settings.admin_email)
            .first()
        )

        if existing:
            logger.info(f"Admin '{settings.admin_email}' ya existe. No se creó nada.")
            return True

        hashed = password_service.hash_password(settings.admin_password)

        admin = UsuarioModel(
            email=settings.admin_email,
            nombre=settings.admin_nombre,
            hashed_password=hashed,
            rol=RolUsuario.ADMIN,
            activo=True,
        )

        session.add(admin)
        session.commit()
        logger.info(f"Admin creado exitosamente: {settings.admin_email}")
        return True

    except Exception as e:
        session.rollback()
        logger.error(f"Error al crear admin: {e}")
        return False
    finally:
        session.close()
        db.dispose()


if __name__ == "__main__":
    from mis_eventos.infrastructure.logging import setup_logging

    settings = Settings()
    setup_logging(settings)

    success = create_admin()
    sys.exit(0 if success else 1)
