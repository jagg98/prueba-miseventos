"""
Adaptador: Servicio de tokens JWT.

Implementa AuthTokenServiceInterface del dominio.
Usa python-jose para crear y decodificar tokens.

JWT (JSON Web Token) tiene 3 partes separadas por puntos:
  header.payload.signature

El payload lleva los datos del usuario (user_id, email, rol)
y una fecha de expiración (exp). La signature se genera con
la SECRET_KEY, así el servidor puede verificar que el token
no fue alterado sin consultar la base de datos.
"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from mis_eventos.domain.exceptions.auth_exceptions import CredencialesInvalidasException
from mis_eventos.domain.services.auth_service import AuthTokenServiceInterface


class JWTAuthService(AuthTokenServiceInterface):

    def __init__(
        self,
        secret_key: str,
        algorithm: str,
        expire_minutes: int,
    ) -> None:
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._expire_minutes = expire_minutes

    def create_access_token(self, user_id: int, email: str, rol: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(minutes=self._expire_minutes)
        payload = {
            "sub": str(user_id),
            "email": email,
            "rol": rol,
            "exp": expire,
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    def decode_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, self._secret_key, algorithms=[self._algorithm])
            user_id = payload.get("sub")
            if user_id is None:
                raise CredencialesInvalidasException()
            return {
                "user_id": int(user_id),
                "email": payload.get("email", ""),
                "rol": payload.get("rol", ""),
            }
        except JWTError:
            raise CredencialesInvalidasException()
