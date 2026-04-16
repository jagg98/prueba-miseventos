"""
Router de autenticación.

Define los endpoints de registro y login.
Cada endpoint convierte el schema Pydantic (request) a un DTO,
llama al caso de uso, y devuelve el resultado como schema (response).

Endpoints:
- POST /register: Registro con JSON (para frontend)
- POST /login: Login con JSON (para frontend)
- POST /token: Login con form-data (para Swagger OAuth2)
"""

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from mis_eventos.application.dtos.auth_dtos import (
    AutenticarUsuarioInputDTO,
    RegistrarUsuarioInputDTO,
)
from mis_eventos.application.use_cases.usuarios.autenticar_usuario import (
    AutenticarUsuarioUseCase,
)
from mis_eventos.application.use_cases.usuarios.registrar_usuario import (
    RegistrarUsuarioUseCase,
)
from mis_eventos.infrastructure.api.dependencies import (
    get_autenticar_usuario_uc,
    get_registrar_usuario_uc,
)
from mis_eventos.infrastructure.api.schemas.auth_schemas import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo usuario",
)
def register(
    body: RegisterRequest,
    use_case: RegistrarUsuarioUseCase = Depends(get_registrar_usuario_uc),
) -> AuthResponse:
    """
    Registra un nuevo usuario y devuelve un token de acceso.
    El usuario se crea con rol ASISTENTE por defecto.
    """
    dto = RegistrarUsuarioInputDTO(
        email=body.email,
        password=body.password,
        nombre=body.nombre,
    )
    result = use_case.execute(dto)
    return AuthResponse(**result.__dict__)


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Iniciar sesión (JSON)",
)
def login(
    body: LoginRequest,
    use_case: AutenticarUsuarioUseCase = Depends(get_autenticar_usuario_uc),
) -> AuthResponse:
    """
    Autentica un usuario con email y contraseña (body JSON).
    Devuelve un token JWT para usar en requests posteriores.

    **Usar este endpoint desde el frontend.**
    """
    dto = AutenticarUsuarioInputDTO(
        email=body.email,
        password=body.password,
    )
    result = use_case.execute(dto)
    return AuthResponse(**result.__dict__)


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Obtener token (OAuth2)",
)
def token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    use_case: AutenticarUsuarioUseCase = Depends(get_autenticar_usuario_uc),
) -> TokenResponse:
    """
    Endpoint OAuth2 compatible con Swagger UI.
    Usa form-data con `username` (que es el email) y `password`.

    **Este endpoint es para el botón "Authorize" de Swagger.**
    """
    dto = AutenticarUsuarioInputDTO(
        email=form_data.username,  # OAuth2 usa "username", nosotros usamos email
        password=form_data.password,
    )
    result = use_case.execute(dto)
    return TokenResponse(
        access_token=result.access_token,
        token_type="bearer",
    )
