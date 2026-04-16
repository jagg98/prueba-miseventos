"""
DTOs para autenticación.

"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RegistrarUsuarioInputDTO:
    email: str
    password: str
    nombre: str


@dataclass(frozen=True)
class AutenticarUsuarioInputDTO:
    email: str
    password: str


@dataclass(frozen=True)
class AuthOutputDTO:
    access_token: str
    token_type: str
    user_id: int
    email: str
    nombre: str
    rol: str
