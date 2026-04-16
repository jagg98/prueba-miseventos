"""
Schemas Pydantic para sesiones.

Definen la validación de entrada y la forma de las respuestas JSON
para todos los endpoints relacionados con sesiones.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class SesionResponse(BaseModel):
    """Schema de respuesta para una sesión individual."""

    id: int
    evento_id: int
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str
    asistentes_registrados: int = 0

    class Config:
        from_attributes = True


class SesionCreateRequest(BaseModel):
    """Schema de entrada para crear una sesión."""

    nombre: str = Field(min_length=3, max_length=200)
    ponente: str = Field(min_length=2, max_length=150)
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int = Field(ge=1, description="Capacidad mínima de 1")
    sala: str = Field(min_length=1, max_length=100)


class SesionCreateResponse(BaseModel):
    """Schema de respuesta para sesión creada."""

    id: int
    evento_id: int
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str
    message: str


class SesionUpdateRequest(BaseModel):
    """Schema de entrada para actualizar una sesión."""

    nombre: str | None = Field(default=None, min_length=3, max_length=200)
    ponente: str | None = Field(default=None, min_length=2, max_length=150)
    hora_inicio: datetime | None = None
    hora_fin: datetime | None = None
    capacidad_maxima: int | None = Field(default=None, ge=1)
    sala: str | None = Field(default=None, min_length=1, max_length=100)


class SesionDeleteResponse(BaseModel):
    """Schema de respuesta para sesión eliminada."""

    message: str
    sesion_id: int


class AsistenciaSesionResponse(BaseModel):
    """Schema de respuesta para registro de asistencia a sesión."""

    message: str
    asistencia_id: int
    sesion_id: int
    sesion_nombre: str
    usuario_id: int
    fecha_registro: datetime


class CancelarAsistenciaSesionResponse(BaseModel):
    """Schema de respuesta para cancelación de asistencia."""

    message: str
    sesion_id: int
    sesion_nombre: str
    usuario_id: int
