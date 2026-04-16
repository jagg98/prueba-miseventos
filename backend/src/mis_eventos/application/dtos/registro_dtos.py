"""
DTOs para registros (inscripciones a eventos).
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RegistrarUsuarioEventoInputDTO:
    """DTO de entrada para registrar un usuario en un evento."""

    evento_id: int
    usuario_id: int


@dataclass
class RegistrarUsuarioEventoOutputDTO:
    """DTO de salida para registro exitoso."""

    message: str
    registro_id: int
    evento_id: int
    evento_nombre: str
    usuario_id: int
    fecha_registro: datetime


@dataclass(frozen=True)
class CancelarRegistroInputDTO:
    """DTO de entrada para cancelar un registro."""

    evento_id: int
    usuario_id: int


@dataclass
class CancelarRegistroOutputDTO:
    """DTO de salida para cancelación de registro."""

    message: str
    evento_id: int
    evento_nombre: str
    usuario_id: int


@dataclass
class RegistroOutputDTO:
    """DTO de salida para un registro individual."""

    id: int
    evento_id: int
    usuario_id: int
    fecha_registro: datetime
