"""
Caso de uso: Registrar Usuario.

Flujo:
  1. Verificar que el email no esté registrado
  2. Hashear la contraseña (nunca guardar texto plano)
  3. Crear la entidad de dominio
  4. Persistir en la base de datos
  5. Generar token de acceso
  6. Devolver DTO con token y datos del usuario

"""

from mis_eventos.application.dtos.auth_dtos import AuthOutputDTO, RegistrarUsuarioInputDTO
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.usuario_exceptions import EmailDuplicadoException
from mis_eventos.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from mis_eventos.domain.services.auth_service import (
    AuthTokenServiceInterface,
    PasswordServiceInterface,
)


class RegistrarUsuarioUseCase:

    def __init__(
        self,
        usuario_repo: UsuarioRepositoryInterface,
        password_service: PasswordServiceInterface,
        auth_token_service: AuthTokenServiceInterface,
    ) -> None:
        self._usuario_repo = usuario_repo
        self._password_service = password_service
        self._auth_token_service = auth_token_service

    def execute(self, dto: RegistrarUsuarioInputDTO) -> AuthOutputDTO:
        if self._usuario_repo.email_exists(dto.email):
            raise EmailDuplicadoException(dto.email)

        hashed = self._password_service.hash_password(dto.password)

        usuario = Usuario(
            email=dto.email,
            nombre=dto.nombre,
            hashed_password=hashed,
        )

        usuario_creado = self._usuario_repo.create(usuario)
        assert usuario_creado.id is not None

        token = self._auth_token_service.create_access_token(
            user_id=usuario_creado.id,
            email=usuario_creado.email,
            rol=usuario_creado.rol.value,
        )

        return AuthOutputDTO(
            access_token=token,
            token_type="bearer",
            user_id=usuario_creado.id,
            email=usuario_creado.email,
            nombre=usuario_creado.nombre,
            rol=usuario_creado.rol.value,
        )
