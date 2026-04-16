"""
Value Object: RolUsuario

Define los roles de usuario en el sistema.
"""

from enum import Enum


class RolUsuario(str, Enum):
    ORGANIZADOR = "ORGANIZADOR"
    ASISTENTE = "ASISTENTE"
    ADMIN = "ADMIN"
