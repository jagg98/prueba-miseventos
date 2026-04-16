"""
Puertos (interfaces) de servicios de autenticación.

Estas interfaces definen QUÉ operaciones necesita el dominio
para autenticación, sin decir CÓMO se implementan.

PasswordServiceInterface → la implementación usa bcrypt
AuthTokenServiceInterface → la implementación usa JWT

Si mañana querés cambiar de JWT a otro sistema de tokens,
solo cambiás la implementación, no los casos de uso.
"""

from abc import ABC, abstractmethod


class PasswordServiceInterface(ABC):
    """Contrato para hashing y verificación de contraseñas."""

    @abstractmethod
    def hash_password(self, plain_password: str) -> str:
        """Recibe contraseña en texto plano, devuelve el hash."""
        ...

    @abstractmethod
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Compara una contraseña en texto plano contra su hash."""
        ...


class AuthTokenServiceInterface(ABC):
    """Contrato para creación y validación de tokens de autenticación."""

    @abstractmethod
    def create_access_token(self, user_id: int, email: str, rol: str) -> str:
        """Crea un token de acceso con los datos del usuario."""
        ...

    @abstractmethod
    def decode_token(self, token: str) -> dict:
        """
        Decodifica y valida un token.
        Devuelve el payload (dict con user_id, email, rol).
        Lanza excepción si el token es inválido o expirado.
        """
        ...
