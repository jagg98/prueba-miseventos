"""
Router de registros (inscripciones a eventos).

Define los endpoints para gestión de inscripciones:
  - GET /mis-eventos              → Lista eventos donde estoy inscrito
  - POST /eventos/{id}/registrar  → Registrarse en un evento
  - DELETE /eventos/{id}/registrar → Cancelar registro
"""

from fastapi import APIRouter, Depends, status

from mis_eventos.infrastructure.cache import CacheService
from mis_eventos.application.dtos.pagination_dtos import PaginationInputDTO
from mis_eventos.application.dtos.registro_dtos import (
    CancelarRegistroInputDTO,
    RegistrarUsuarioEventoInputDTO,
)
from mis_eventos.application.use_cases.registros.cancelar_registro import (
    CancelarRegistroUseCase,
)
from mis_eventos.application.use_cases.registros.listar_mis_eventos import (
    ListarMisEventosUseCase,
)
from mis_eventos.application.use_cases.registros.registrar_usuario_evento import (
    RegistrarUsuarioEventoUseCase,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.infrastructure.api.dependencies import (
    get_cache,
    get_cancelar_registro_uc,
    get_current_user,
    get_listar_mis_eventos_uc,
    get_nombre_evento_busqueda,
    get_pagination,
    get_registrar_usuario_evento_uc,
)
from mis_eventos.infrastructure.api.schemas.evento_schemas import EventoResponse
from mis_eventos.infrastructure.api.schemas.pagination_schemas import PaginatedResponse
from mis_eventos.infrastructure.api.schemas.registro_schemas import (
    CancelarRegistroResponse,
    RegistrarEventoResponse,
)

router = APIRouter(prefix="/api", tags=["Registros"])


@router.get(
    "/mis-eventos",
    response_model=PaginatedResponse[EventoResponse],
    summary="Listar mis inscripciones",
)
def listar_mis_eventos(
    pagination: PaginationInputDTO = Depends(get_pagination),
    nombre: str | None = Depends(get_nombre_evento_busqueda),
    usuario: Usuario = Depends(get_current_user),
    use_case: ListarMisEventosUseCase = Depends(get_listar_mis_eventos_uc),
) -> PaginatedResponse[EventoResponse]:
    """
    Lista los eventos donde el usuario autenticado está inscrito.

    Muestra todos los eventos con registro activo, sin importar su estado.

    Parámetros de paginación:
      - page: Número de página (default 1)
      - limit: Items por página (default 10, máx 100)

    Búsqueda opcional por nombre: query **nombre** (coincidencia parcial).
    """
    result = use_case.execute(
        usuario.id, pagination, nombre_contiene=nombre  # type: ignore[arg-type]
    )

    return PaginatedResponse(
        items=[EventoResponse(**item.__dict__) for item in result.items],
        total=result.total,
        page=result.page,
        limit=result.limit,
    )


@router.post(
    "/eventos/{evento_id}/registrar",
    response_model=RegistrarEventoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrarse en un evento",
)
def registrar_en_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: RegistrarUsuarioEventoUseCase = Depends(get_registrar_usuario_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> RegistrarEventoResponse:
    """
    Registra al usuario autenticado en un evento.

    El evento debe estar PUBLICADO y tener capacidad disponible.
    Un usuario solo puede registrarse una vez por evento.

    Errores posibles:
      - 404: Evento no encontrado
      - 409: Evento cancelado, evento lleno, o ya registrado
    """
    dto = RegistrarUsuarioEventoInputDTO(
        evento_id=evento_id,
        usuario_id=usuario.id,  # type: ignore[arg-type]
    )
    result = use_case.execute(dto)
    cache.invalidate_all_eventos()

    return RegistrarEventoResponse(**result.__dict__)


@router.delete(
    "/eventos/{evento_id}/registrar",
    response_model=CancelarRegistroResponse,
    summary="Cancelar registro en un evento",
)
def cancelar_registro_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: CancelarRegistroUseCase = Depends(get_cancelar_registro_uc),
    cache: CacheService = Depends(get_cache),
) -> CancelarRegistroResponse:
    """
    Cancela el registro del usuario autenticado en un evento.

    Solo puede cancelar su propia inscripción.

    Errores posibles:
      - 404: Evento no encontrado o no está registrado
    """
    dto = CancelarRegistroInputDTO(
        evento_id=evento_id,
        usuario_id=usuario.id,  # type: ignore[arg-type]
    )
    result = use_case.execute(dto)
    cache.invalidate_all_eventos()

    return CancelarRegistroResponse(**result.__dict__)
