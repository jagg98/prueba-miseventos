"""
Schemas Pydantic para autenticación.

Los schemas de entrada validan el request del cliente (FastAPI
los valida automáticamente y devuelve 422 si algo está mal).

Los schemas de salida definen la forma de la respuesta JSON.
"""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, description="Mínimo 6 caracteres")
    nombre: str = Field(min_length=2, max_length=150)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Respuesta completa de autenticación (para frontend)."""

    access_token: str
    token_type: str
    user_id: int
    email: str
    nombre: str
    rol: str


class TokenResponse(BaseModel):
    """Respuesta OAuth2 estándar (para Swagger UI)."""

    access_token: str
    token_type: str = "bearer"


class UsuarioResponse(BaseModel):
    id: int
    email: str
    nombre: str
    rol: str
    activo: bool
