"""
Entidad de dominio: AsistenciaSesion

Representa la inscripción de un usuario a una sesión específica.
Es la relación entre Usuario y Sesion.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AsistenciaSesion:
    usuario_id: int
    sesion_id: int
    id: int | None = field(default=None)
    fecha_registro: datetime = field(default_factory=datetime.now)
