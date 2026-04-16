"""
Adaptador: Servicio de hashing de contraseñas con bcrypt.

Implementa PasswordServiceInterface del dominio.
Usa bcrypt directamente (en vez de passlib) para compatibilidad
con bcrypt 5.x.

bcrypt agrega un "salt" aleatorio a cada contraseña,
así dos usuarios con la misma contraseña tienen hashes DIFERENTES.
"""

import bcrypt

from mis_eventos.domain.services.auth_service import PasswordServiceInterface


class BcryptPasswordService(PasswordServiceInterface):

    def hash_password(self, plain_password: str) -> str:
        password_bytes = plain_password.encode("utf-8")
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        password_bytes = plain_password.encode("utf-8")
        hashed_bytes = hashed_password.encode("utf-8")
        return bcrypt.checkpw(password_bytes, hashed_bytes)
