"""
Caso de uso: Autenticar Usuario (Login).

Flujo:
  1. Buscar usuario por email
  2. Verificar que existe y está activo
  3. Verificar contraseña contra el hash
  4. Generar token JWT
  5. Devolver DTO con token y datos del usuario
"""

from mis_eventos.application.dtos.auth_dtos import AuthOutputDTO, AutenticarUsuarioInputDTO
from mis_eventos.domain.exceptions.auth_exceptions import CredencialesInvalidasException
from mis_eventos.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from mis_eventos.domain.services.auth_service import (
    AuthTokenServiceInterface,
    PasswordServiceInterface,
)


class AutenticarUsuarioUseCase:

    def __init__(
        self,
        usuario_repo: UsuarioRepositoryInterface,
        password_service: PasswordServiceInterface,
        auth_token_service: AuthTokenServiceInterface,
    ) -> None:
        self._usuario_repo = usuario_repo
        self._password_service = password_service
        self._auth_token_service = auth_token_service

    def execute(self, dto: AutenticarUsuarioInputDTO) -> AuthOutputDTO:
        usuario = self._usuario_repo.get_by_email(dto.email)

        if usuario is None:
            raise CredencialesInvalidasException()

        if not usuario.activo:
            raise CredencialesInvalidasException()

        if not self._password_service.verify_password(dto.password, usuario.hashed_password):
            raise CredencialesInvalidasException()

        assert usuario.id is not None

        token = self._auth_token_service.create_access_token(
            user_id=usuario.id,
            email=usuario.email,
            rol=usuario.rol.value,
        )

        return AuthOutputDTO(
            access_token=token,
            token_type="bearer",
            user_id=usuario.id,
            email=usuario.email,
            nombre=usuario.nombre,
            rol=usuario.rol.value,
        )
