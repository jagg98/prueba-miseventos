"""
Schemas Pydantic para usuarios.

Definen la validación de entrada y la forma de las respuestas JSON
para todos los endpoints relacionados con usuarios.
"""

from pydantic import BaseModel
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario

class UsuarioResponse(BaseModel):
    """Schema de respuesta para un usuario individual."""
    id: int
    email: str
    nombre: str
    rol: str
    activo: bool


class CambioRolUsuarioRequest(BaseModel):
    """Schema de entrada para cambiar el rol de un usuario."""
    rol: RolUsuario

class CambioRolUsuarioResponse(BaseModel):
    """Schema de respuesta para cambiar el rol de un usuario."""
    message: str
    usuario_id: int
    nombre: str
    rol: RolUsuario


class InactivarUsuarioResponse(BaseModel):
    """Schema de respuesta al inactivar un usuario."""
    message: str
    usuario_id: int
    nombre: str