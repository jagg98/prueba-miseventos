"""
Dependencias compartidas: sesión de DB, guards de autenticación y paginación.

Estas dependencias son transversales y se usan en múltiples routers.
"""

from collections.abc import Generator

from fastapi import Depends, HTTPException, Query, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from mis_eventos.application.dtos.pagination_dtos import PaginationInputDTO
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import CredencialesInvalidasException
from mis_eventos.infrastructure.database.repositories.usuario_repository_impl import (
    PostgresUsuarioRepository,
)
from mis_eventos.infrastructure.cache import CacheService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

def get_cache(request: Request) -> CacheService:
    """Provee el singleton CacheService desde el Container."""
    return request.app.container.cache()  # type: ignore[union-attr]


def get_db(request: Request) -> Generator[Session, None, None]:
    """
    Provee una sesión de DB por request.
    Obtiene el singleton Database del Container y genera una sesión.
    """
    db_instance = request.app.container.db()  # type: ignore[union-attr]
    yield from db_instance.session()


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """
    Dependency que protege rutas. Extrae y valida el JWT,
    busca el usuario en la DB y lo devuelve.

    Uso en un router:
        @router.get("/mis-datos")
        def mis_datos(usuario: Usuario = Depends(get_current_user)):
            return {"email": usuario.email}
    """
    container = request.app.container  # type: ignore[union-attr]
    auth_service = container.auth_token_service()

    try:
        payload = auth_service.decode_token(token)
    except CredencialesInvalidasException:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    repo = PostgresUsuarioRepository(db)
    usuario = repo.get_by_id(payload["user_id"])

    if usuario is None or not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o inactivo",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario


def get_current_admin(
    usuario: Usuario = Depends(get_current_user),
) -> Usuario:
    """Protege rutas SOLO para admins."""
    if not usuario.es_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol de administrador",
        )
    return usuario


def get_current_organizador(
    usuario: Usuario = Depends(get_current_user),
) -> Usuario:
    """Protege rutas para organizadores y admins."""
    if not usuario.puede_crear_eventos():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere rol de organizador o administrador",
        )
    return usuario


def get_pagination(
    page: int = Query(1, ge=1, description="Número de página (empieza en 1)"),
    limit: int = Query(10, ge=1, le=100, description="Items por página (máx 100)"),
) -> PaginationInputDTO:
    """
    Dependency para recibir parámetros de paginación en cualquier endpoint.

    Uso en un router:
        @router.get("/eventos")
        def listar_eventos(pagination: PaginationInputDTO = Depends(get_pagination)):
            # pagination.page, pagination.limit, pagination.offset
            ...
    """
    return PaginationInputDTO(page=page, limit=limit)


def get_nombre_evento_busqueda(
    nombre: str | None = Query(
        None,
        description=(
            "Filtrar por nombre del evento: coincidencia parcial, sin distinguir "
            "mayúsculas. Omitir para no filtrar."
        ),
    ),
) -> str | None:
    """
    Query opcional para búsqueda por nombre en listados de eventos.

    Cadenas vacías o solo espacios se tratan como ausencia de filtro.
    """
    if nombre is None:
        return None
    stripped = nombre.strip()
    return stripped if stripped else None
