"""
Punto de entrada de todos los modelos SQLAlchemy.

Alembic importa este módulo para descubrir todas las tablas
y poder autogenerar migraciones. Si creás un modelo nuevo,
importalo aquí.
"""

from mis_eventos.infrastructure.database.models.evento_model import EventoModel
from mis_eventos.infrastructure.database.models.registro_model import RegistroModel
from mis_eventos.infrastructure.database.models.sesion_model import SesionModel
from mis_eventos.infrastructure.database.models.usuario_model import UsuarioModel
from mis_eventos.infrastructure.database.models.asistencia_sesion_model import AsistenciaSesionModel

__all__ = [
    "UsuarioModel",
    "EventoModel",
    "SesionModel",
    "RegistroModel",
    "AsistenciaSesionModel",
]
