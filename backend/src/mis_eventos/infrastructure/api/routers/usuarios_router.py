"""
Router de usuarios (administración).

Endpoints para gestión de usuarios:
  - GET /usuarios          → Listar usuarios (solo admin, paginado)
  - PUT /usuarios/{id}/rol → Cambiar rol (solo admin)
  - PUT /usuarios/{id}/inactivar → Inactivar usuario (solo admin)
"""

from fastapi import APIRouter, Depends, status

from mis_eventos.application.dtos.pagination_dtos import PaginationInputDTO
from mis_eventos.application.dtos.usuario_dtos import (
    CambioRolUsuarioInputDTO,
    InactivarUsuarioInputDTO,
)
from mis_eventos.application.use_cases.usuarios.cambio_rol_usuario import (
    CambioRolUsuarioUseCase,
)
from mis_eventos.application.use_cases.usuarios.inactivar_usuario import (
    InactivarUsuarioUseCase,
)
from mis_eventos.application.use_cases.usuarios.listar_usuarios import (
    ListarUsuariosUseCase,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.infrastructure.api.dependencies import (
    get_cambio_rol_usuario_uc,
    get_current_admin,
    get_inactivar_usuario_uc,
    get_listar_usuarios_uc,
    get_pagination,
)
from mis_eventos.infrastructure.api.schemas.pagination_schemas import PaginatedResponse
from mis_eventos.infrastructure.api.schemas.usuario_schema import (
    CambioRolUsuarioRequest,
    CambioRolUsuarioResponse,
    InactivarUsuarioResponse,
    UsuarioResponse,
)

router = APIRouter(prefix="/api/usuarios", tags=["Usuarios"])


@router.get(
    "",
    response_model=PaginatedResponse[UsuarioResponse],
    summary="Listar usuarios",
)
def listar_usuarios(
    pagination: PaginationInputDTO = Depends(get_pagination),
    _admin: Usuario = Depends(get_current_admin),
    use_case: ListarUsuariosUseCase = Depends(get_listar_usuarios_uc),
) -> PaginatedResponse[UsuarioResponse]:
    """
    Lista todos los usuarios del sistema con paginación.

    Requiere rol **ADMIN**. No expone contraseñas.
    """
    result = use_case.execute(pagination)
    return PaginatedResponse(
        items=[
            UsuarioResponse(
                id=item.id,
                email=item.email,
                nombre=item.nombre,
                rol=item.rol.value,
                activo=item.activo,
            )
            for item in result.items
        ],
        total=result.total,
        page=result.page,
        limit=result.limit,
    )


@router.put(
    "/{usuario_id}/rol",
    response_model=CambioRolUsuarioResponse,
    summary="Cambiar rol de un usuario",
)
def cambiar_rol_usuario(
    usuario_id: int,
    body: CambioRolUsuarioRequest,
    admin: Usuario = Depends(get_current_admin),
    use_case: CambioRolUsuarioUseCase = Depends(get_cambio_rol_usuario_uc),
) -> CambioRolUsuarioResponse:
    """
    Cambia el rol de un usuario.

    Un administrador **no puede** cambiar su propio rol desde este endpoint.
    """
    dto = CambioRolUsuarioInputDTO(
        usuario_id=usuario_id,
        rol=body.rol,
        ejecutor_id=admin.id,  # type: ignore[arg-type]
    )
    out = use_case.execute(dto)
    return CambioRolUsuarioResponse(
        message=out.message,
        usuario_id=out.usuario_id,
        nombre=out.nombre,
        rol=out.rol,
    )


@router.put(
    "/{usuario_id}/inactivar",
    response_model=InactivarUsuarioResponse,
    summary="Inactivar usuario",
)
def inactivar_usuario(
    usuario_id: int,
    admin: Usuario = Depends(get_current_admin),
    use_case: InactivarUsuarioUseCase = Depends(get_inactivar_usuario_uc),
) -> InactivarUsuarioResponse:
    """
    Marca un usuario como inactivo (no podrá autenticarse).

    Un administrador **no puede** inactivar su propia cuenta desde este endpoint.
    """
    dto = InactivarUsuarioInputDTO(
        usuario_id=usuario_id,
        ejecutor_id=admin.id,  # type: ignore[arg-type]
    )
    out = use_case.execute(dto)
    return InactivarUsuarioResponse(
        message=out.message,
        usuario_id=out.usuario_id,
        nombre=out.nombre,
    )
