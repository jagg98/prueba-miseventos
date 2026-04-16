"""
DTOs para sesiones.

Incluye DTOs de entrada y salida para operaciones CRUD y listados de sesiones.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class CrearSesionInputDTO:
    """DTO de entrada para crear una sesión."""

    evento_id: int
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str


@dataclass
class CrearSesionOutputDTO:
    """DTO de salida para sesión creada."""

    id: int
    evento_id: int
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str
    message: str


@dataclass
class SesionOutputDTO:
    """DTO de salida para una sesión individual."""

    id: int
    evento_id: int
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str
    asistentes_registrados: int = 0


@dataclass(frozen=True)
class ActualizarSesionInputDTO:
    """DTO de entrada para actualizar una sesión."""

    sesion_id: int
    nombre: str | None = None
    ponente: str | None = None
    hora_inicio: datetime | None = None
    hora_fin: datetime | None = None
    capacidad_maxima: int | None = None
    sala: str | None = None


@dataclass
class ActualizarSesionOutputDTO:
    """DTO de salida para sesión actualizada."""

    id: int
    evento_id: int
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str
    message: str


@dataclass(frozen=True)
class EliminarSesionInputDTO:
    """DTO de entrada para eliminar una sesión."""

    sesion_id: int


@dataclass
class EliminarSesionOutputDTO:
    """DTO de salida para sesión eliminada."""

    message: str
    sesion_id: int


@dataclass(frozen=True)
class RegistrarAsistenciaSesionInputDTO:
    """DTO de entrada para registrar asistencia a una sesión."""

    sesion_id: int
    usuario_id: int


@dataclass
class RegistrarAsistenciaSesionOutputDTO:
    """DTO de salida para registro de asistencia."""

    message: str
    asistencia_id: int
    sesion_id: int
    sesion_nombre: str
    usuario_id: int
    fecha_registro: datetime


@dataclass(frozen=True)
class CancelarAsistenciaSesionInputDTO:
    """DTO de entrada para cancelar asistencia a una sesión."""

    sesion_id: int
    usuario_id: int


@dataclass
class CancelarAsistenciaSesionOutputDTO:
    """DTO de salida para cancelación de asistencia."""

    message: str
    sesion_id: int
    sesion_nombre: str
    usuario_id: int
