"""
DTOs para eventos.

Incluye DTOs de entrada y salida para operaciones CRUD y listados.
"""

from dataclasses import dataclass
from datetime import datetime

from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


@dataclass(frozen=True)
class CrearEventoInputDTO:
    nombre: str
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    organizador_id: int
    descripcion: str | None = None
    estado: EstadoEvento | None = None


@dataclass
class CrearEventoOutputDTO:
    id: int
    nombre: str
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    message: str
    descripcion: str | None = None


@dataclass
class EventoOutputDTO:
    """DTO de salida para un evento individual."""

    id: int
    nombre: str
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    descripcion: str | None = None
    asistentes_registrados: int = 0


@dataclass(frozen=True)
class EliminarEventoInputDTO:
    evento_id: int
    usuario_id: int


@dataclass
class EliminarEventoOutputDTO:
    message: str
    evento_id: int


@dataclass(frozen=True)
class ActualizarEventoInputDTO:
    """Campos opcionales: solo se aplican los que no son None."""

    evento_id: int
    nombre: str | None = None
    descripcion: str | None = None
    fecha_inicio: datetime | None = None
    fecha_fin: datetime | None = None
    capacidad_maxima: int | None = None


@dataclass
class ActualizarEventoOutputDTO:
    id: int
    nombre: str
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    message: str
    descripcion: str | None = None
    asistentes_registrados: int = 0


@dataclass(frozen=True)
class FinalizarEventoInputDTO:
    evento_id: int
    usuario_id: int


@dataclass
class FinalizarEventoOutputDTO:
    message: str
    evento_id: int
    nombre: str
    estado: EstadoEvento


@dataclass(frozen=True)
class CancelarEventoInputDTO:
    evento_id: int
    usuario_id: int


@dataclass
class CancelarEventoOutputDTO:
    message: str
    evento_id: int
    nombre: str
    estado: EstadoEvento


@dataclass(frozen=True)
class PublicarEventoInputDTO:
    evento_id: int
    usuario_id: int


@dataclass
class PublicarEventoOutputDTO:
    message: str
    evento_id: int
    nombre: str
    estado: EstadoEvento