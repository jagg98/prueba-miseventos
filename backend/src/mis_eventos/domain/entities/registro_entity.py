"""
Entidad de dominio: Registro

Representa la inscripción de un usuario a un evento.
Es la relación entre Usuario y Evento.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Registro:
    usuario_id: int
    evento_id: int
    id: int | None = field(default=None)
    fecha_registro: datetime = field(default_factory=datetime.now)
