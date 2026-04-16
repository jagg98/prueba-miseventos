"""
Schemas Pydantic para registros (inscripciones a eventos).

Definen la forma de las respuestas JSON para los endpoints de registro.
"""

from datetime import datetime

from pydantic import BaseModel


class RegistroResponse(BaseModel):
    """Schema de respuesta para un registro individual."""

    id: int
    evento_id: int
    usuario_id: int
    fecha_registro: datetime

    class Config:
        from_attributes = True


class RegistrarEventoResponse(BaseModel):
    """Schema de respuesta para registro exitoso en un evento."""

    message: str
    registro_id: int
    evento_id: int
    evento_nombre: str
    usuario_id: int
    fecha_registro: datetime


class CancelarRegistroResponse(BaseModel):
    """Schema de respuesta para cancelación de registro."""

    message: str
    evento_id: int
    evento_nombre: str
    usuario_id: int
