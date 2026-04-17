"""
Schemas Pydantic para eventos.

Definen la validación de entrada y la forma de las respuestas JSON
para todos los endpoints relacionados con eventos.
"""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, Field, model_validator

from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class EventoResponse(BaseModel):
    """Schema de respuesta para un evento individual."""

    id: int
    nombre: str
    descripcion: str | None = None
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    asistentes_registrados: int = 0

    class Config:
        from_attributes = True


class EventoCreateRequest(BaseModel):
    """Schema de entrada para crear un evento."""

    nombre: str = Field(min_length=3, max_length=200)
    descripcion: str | None = Field(default=None, max_length=2000)
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int = Field(ge=1, description="Capacidad mínima de 1")
    estado: EstadoEvento | None = Field(default=None, description="Estado inicial (BORRADOR o PUBLICADO). Por defecto PUBLICADO")


class EventoCreateResponse(BaseModel):
    """Schema de respuesta para evento creado."""

    id: int
    nombre: str
    descripcion: str | None = None
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    message: str


class EventoUpdateRequest(BaseModel):
    """Schema de entrada para actualizar un evento (al menos un campo)."""

    nombre: str | None = Field(default=None, min_length=3, max_length=200)
    descripcion: str | None = Field(default=None, max_length=2000)
    fecha_inicio: datetime | None = None
    fecha_fin: datetime | None = None
    capacidad_maxima: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def al_menos_un_campo(self) -> Self:
        if all(
            v is None
            for v in (
                self.nombre,
                self.descripcion,
                self.fecha_inicio,
                self.fecha_fin,
                self.capacidad_maxima,
            )
        ):
            raise ValueError("Debes enviar al menos un campo para actualizar")
        return self


class EventoUpdateResponse(BaseModel):
    """Respuesta tras actualizar un evento."""

    id: int
    nombre: str
    descripcion: str | None = None
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    asistentes_registrados: int = 0
    message: str


class EventoDeleteResponse(BaseModel):
    """Schema de respuesta para eliminar un evento."""

    message: str
    evento_id: int


class EventoFinalizarResponse(BaseModel):
    """Schema de respuesta para finalizar un evento."""

    message: str
    evento_id: int
    nombre: str
    estado: EstadoEvento


class EventoCancelarResponse(BaseModel):
    """Schema de respuesta para cancelar un evento."""

    message: str
    evento_id: int
    nombre: str
    estado: EstadoEvento


class EventoPublicarResponse(BaseModel):
    """Schema de respuesta para publicar un evento."""

    message: str
    evento_id: int
    nombre: str
    estado: EstadoEvento
