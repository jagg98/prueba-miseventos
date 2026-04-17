"""
Router de eventos.

Define los endpoints para gestión de eventos:
  - POST /eventos           → Crear un nuevo evento (organizador/admin)
  - GET /eventos            → Lista todos los eventos (filtro por rol)
  - GET /eventos/mis        → Eventos que organizo (organizador_id)
  - GET /eventos/inscritos  → Eventos donde tengo inscripción (tabla registros)
  - GET /eventos/{id}       → Obtener un evento por ID
  - PUT /eventos/{id}       → Actualizar evento (valida sesiones si cambian fechas/capacidad)
  - DELETE /eventos/{id}  → Elimina un evento
  - POST /eventos/{id}/finalizar → Finaliza un evento
"""

from fastapi import APIRouter, Depends, status

from mis_eventos.infrastructure.cache import CacheService
from mis_eventos.application.dtos.evento_dtos import (
    ActualizarEventoInputDTO,
    CancelarEventoInputDTO,
    CrearEventoInputDTO,
    EliminarEventoInputDTO,
    FinalizarEventoInputDTO,
    PublicarEventoInputDTO,
)
from mis_eventos.application.dtos.pagination_dtos import PaginationInputDTO
from mis_eventos.application.use_cases.eventos.actualizar_evento import (
    ActualizarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.crear_evento import CrearEventoUseCase
from mis_eventos.application.use_cases.eventos.eliminar_evento import (
    EliminarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.eventos import ListarEventosUseCase
from mis_eventos.application.use_cases.eventos.finalizar_evento import (
    FinalizarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.cancelar_evento import (
    CancelarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.publicar_evento import (
    PublicarEventoUseCase,
)
from mis_eventos.application.use_cases.eventos.obtener_evento import ObtenerEventoUseCase
from mis_eventos.application.use_cases.eventos.usuario_eventos import (
    ListarEventosUsuarioUseCase,
)
from mis_eventos.application.use_cases.registros.listar_mis_eventos import (
    ListarMisEventosUseCase,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.infrastructure.api.dependencies import (
    get_actualizar_evento_uc,
    get_cache,
    get_cancelar_evento_uc,
    get_crear_evento_uc,
    get_current_organizador,
    get_current_user,
    get_eliminar_evento_uc,
    get_finalizar_evento_uc,
    get_listar_eventos_uc,
    get_listar_eventos_usuario_uc,
    get_listar_mis_eventos_uc,
    get_nombre_evento_busqueda,
    get_obtener_evento_uc,
    get_pagination,
    get_publicar_evento_uc,
)
from mis_eventos.infrastructure.api.schemas.evento_schemas import (
    EventoCancelarResponse,
    EventoCreateRequest,
    EventoCreateResponse,
    EventoDeleteResponse,
    EventoFinalizarResponse,
    EventoPublicarResponse,
    EventoResponse,
    EventoUpdateRequest,
    EventoUpdateResponse,
)
from mis_eventos.infrastructure.api.schemas.pagination_schemas import PaginatedResponse

router = APIRouter(prefix="/api/eventos", tags=["Eventos"])


@router.post(
    "/",
    response_model=EventoCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear evento",
)
def crear_evento(
    body: EventoCreateRequest,
    usuario: Usuario = Depends(get_current_organizador),
    use_case: CrearEventoUseCase = Depends(get_crear_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoCreateResponse:
    """
    Crea un nuevo evento.

    Solo disponible para ORGANIZADORES y ADMINS.
    El evento se crea con estado PUBLICADO por defecto.
    El organizador_id se toma del usuario autenticado.
    """
    dto = CrearEventoInputDTO(
        nombre=body.nombre,
        descripcion=body.descripcion,
        fecha_inicio=body.fecha_inicio,
        fecha_fin=body.fecha_fin,
        capacidad_maxima=body.capacidad_maxima,
        organizador_id=usuario.id,  # type: ignore[arg-type]
        estado=body.estado,
    )
    result = use_case.execute(dto)
    cache.invalidate_all_eventos()

    return EventoCreateResponse(
        id=result.id,
        nombre=result.nombre,
        descripcion=result.descripcion,
        fecha_inicio=result.fecha_inicio,
        fecha_fin=result.fecha_fin,
        capacidad_maxima=result.capacidad_maxima,
        estado=result.estado,
        organizador_id=result.organizador_id,
        message=result.message,
    )


@router.get(
    "/",
    response_model=PaginatedResponse[EventoResponse],
    summary="Listar eventos",
)
def listar_eventos(
    pagination: PaginationInputDTO = Depends(get_pagination),
    nombre: str | None = Depends(get_nombre_evento_busqueda),
    usuario: Usuario = Depends(get_current_user),
    use_case: ListarEventosUseCase = Depends(get_listar_eventos_uc),
    cache: CacheService = Depends(get_cache),
) -> PaginatedResponse[EventoResponse]:
    """
    Lista todos los eventos con paginación.

    El filtro de eventos depende del rol del usuario:
      - **ADMIN/ORGANIZADOR**: Ve todos los eventos (cualquier estado)
      - **ASISTENTE**: Solo ve eventos PUBLICADOS

    Parámetros de paginación:
      - page: Número de página (default 1)
      - limit: Items por página (default 10, máx 100)

    Búsqueda opcional por nombre: query **nombre** (coincidencia parcial).
    """
    cache_params = dict(
        page=pagination.page, limit=pagination.limit,
        nombre=nombre, rol=usuario.rol.value,
    )
    cached = cache.get("eventos", **cache_params)
    if cached is not None:
        return cached

    result = use_case.execute(pagination, usuario, nombre_contiene=nombre)

    response = PaginatedResponse(
        items=[EventoResponse(**item.__dict__) for item in result.items],
        total=result.total,
        page=result.page,
        limit=result.limit,
    )
    cache.set("eventos", response, **cache_params)
    return response


@router.get(
    "/mis",
    response_model=PaginatedResponse[EventoResponse],
    summary="Listar mis eventos",
)
def listar_mis_eventos(
    pagination: PaginationInputDTO = Depends(get_pagination),
    nombre: str | None = Depends(get_nombre_evento_busqueda),
    usuario: Usuario = Depends(get_current_organizador),
    use_case: ListarEventosUsuarioUseCase = Depends(get_listar_eventos_usuario_uc),
    cache: CacheService = Depends(get_cache),
) -> PaginatedResponse[EventoResponse]:
    """
    Lista los eventos donde el usuario autenticado es organizador.

    Solo disponible para ORGANIZADORES y ADMINS.
    Muestra todos los eventos del usuario sin importar el estado.

    Parámetros de paginación:
      - page: Número de página (default 1)
      - limit: Items por página (default 10, máx 100)

    Búsqueda opcional por nombre: query **nombre** (coincidencia parcial).
    """
    cache_params = dict(
        page=pagination.page, limit=pagination.limit,
        nombre=nombre, user_id=usuario.id,
    )
    cached = cache.get("eventos_mis", **cache_params)
    if cached is not None:
        return cached

    result = use_case.execute(
        usuario.id, pagination, nombre_contiene=nombre  # type: ignore[arg-type]
    )

    response = PaginatedResponse(
        items=[EventoResponse(**item.__dict__) for item in result.items],
        total=result.total,
        page=result.page,
        limit=result.limit,
    )
    cache.set("eventos_mis", response, **cache_params)
    return response


@router.get(
    "/inscritos",
    response_model=PaginatedResponse[EventoResponse],
    summary="Eventos donde estoy inscrito",
)
def listar_eventos_inscritos(
    pagination: PaginationInputDTO = Depends(get_pagination),
    nombre: str | None = Depends(get_nombre_evento_busqueda),
    usuario: Usuario = Depends(get_current_user),
    use_case: ListarMisEventosUseCase = Depends(get_listar_mis_eventos_uc),
    cache: CacheService = Depends(get_cache),
) -> PaginatedResponse[EventoResponse]:
    """
    Lista eventos en los que el usuario autenticado tiene fila en **registros**
    (inscripción activa).

    Misma lógica que `GET /api/mis-eventos`; ruta agrupada aquí para dejar claro
    el contraste con `GET /eventos/mis` (eventos que vos organizás).

    Búsqueda opcional por nombre: query **nombre** (coincidencia parcial).
    """
    cache_params = dict(
        page=pagination.page, limit=pagination.limit,
        nombre=nombre, user_id=usuario.id,
    )
    cached = cache.get("eventos_inscritos", **cache_params)
    if cached is not None:
        return cached

    result = use_case.execute(
        usuario.id, pagination, nombre_contiene=nombre  # type: ignore[arg-type]
    )

    response = PaginatedResponse(
        items=[EventoResponse(**item.__dict__) for item in result.items],
        total=result.total,
        page=result.page,
        limit=result.limit,
    )
    cache.set("eventos_inscritos", response, **cache_params)
    return response


@router.get(
    "/{evento_id}",
    response_model=EventoResponse,
    summary="Obtener evento por ID",
)
def obtener_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: ObtenerEventoUseCase = Depends(get_obtener_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoResponse:
    """
    Obtiene un evento por su ID.

    - **ADMIN/ORGANIZADOR**: Puede ver cualquier evento
    - **ASISTENTE**: Solo puede ver eventos PUBLICADOS
    """
    cache_params = dict(evento_id=evento_id, rol=usuario.rol.value)
    cached = cache.get("evento_detalle", **cache_params)
    if cached is not None:
        return cached

    result = use_case.execute(evento_id, usuario)
    response = EventoResponse(**result.__dict__)
    cache.set("evento_detalle", response, **cache_params)
    return response


@router.put(
    "/{evento_id}",
    response_model=EventoUpdateResponse,
    summary="Actualizar evento",
)
def actualizar_evento(
    evento_id: int,
    body: EventoUpdateRequest,
    usuario: Usuario = Depends(get_current_user),
    use_case: ActualizarEventoUseCase = Depends(get_actualizar_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoUpdateResponse:
    """
    Actualiza datos del evento (parcial: solo los campos enviados).

    Solo el organizador o un ADMIN. No aplica a eventos finalizados o cancelados.

    Si cambian **fechas** o **capacidad**, se valida que todas las sesiones sigan
    dentro del rango del evento y que su capacidad no supere la nueva del evento.
    """
    dto = ActualizarEventoInputDTO(
        evento_id=evento_id,
        nombre=body.nombre,
        descripcion=body.descripcion,
        fecha_inicio=body.fecha_inicio,
        fecha_fin=body.fecha_fin,
        capacidad_maxima=body.capacidad_maxima,
    )
    result = use_case.execute(dto, usuario)
    cache.invalidate_all_eventos()
    return EventoUpdateResponse(**result.__dict__)


@router.delete(
    "/{evento_id}",
    response_model=EventoDeleteResponse,
    summary="Eliminar evento",
)
def eliminar_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: EliminarEventoUseCase = Depends(get_eliminar_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoDeleteResponse:
    """
    Elimina un evento por su ID.

    Solo el organizador del evento o un ADMIN puede eliminarlo.
    Esta acción también elimina todas las sesiones y registros asociados.
    """
    dto = EliminarEventoInputDTO(evento_id=evento_id, usuario_id=usuario.id)  # type: ignore[arg-type]
    result = use_case.execute(dto, usuario)
    cache.invalidate_all_eventos()

    return EventoDeleteResponse(**result.__dict__)


@router.post(
    "/{evento_id}/finalizar",
    response_model=EventoFinalizarResponse,
    status_code=status.HTTP_200_OK,
    summary="Finalizar evento",
)
def finalizar_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: FinalizarEventoUseCase = Depends(get_finalizar_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoFinalizarResponse:
    """
    Finaliza un evento cambiando su estado a FINALIZADO.

    Solo el organizador del evento o un ADMIN puede finalizarlo.
    El evento debe estar en estado PUBLICADO para poder finalizarse.

    Transición válida: PUBLICADO → FINALIZADO
    """
    dto = FinalizarEventoInputDTO(evento_id=evento_id, usuario_id=usuario.id)  # type: ignore[arg-type]
    result = use_case.execute(dto, usuario)
    cache.invalidate_all_eventos()

    return EventoFinalizarResponse(**result.__dict__)


@router.post(
    "/{evento_id}/cancelar",
    response_model=EventoCancelarResponse,
    status_code=status.HTTP_200_OK,
    summary="Cancelar evento",
)
def cancelar_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: CancelarEventoUseCase = Depends(get_cancelar_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoCancelarResponse:
    """
    Cancela un evento cambiando su estado a CANCELADO.

    Solo el organizador del evento o un ADMIN puede cancelarlo.
    El evento debe estar en un estado que permita la transición a CANCELADO.
    El evento no debe tener sesiones ni registros asociados.

    Transiciones válidas: BORRADOR → CANCELADO, PUBLICADO → CANCELADO
    """
    dto = CancelarEventoInputDTO(evento_id=evento_id, usuario_id=usuario.id)  # type: ignore[arg-type]
    result = use_case.execute(dto, usuario)
    cache.invalidate_all_eventos()

    return EventoCancelarResponse(**result.__dict__)


@router.post(
    "/{evento_id}/publicar",
    response_model=EventoPublicarResponse,
    status_code=status.HTTP_200_OK,
    summary="Publicar evento",
)
def publicar_evento(
    evento_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: PublicarEventoUseCase = Depends(get_publicar_evento_uc),
    cache: CacheService = Depends(get_cache),
) -> EventoPublicarResponse:
    """
    Publica un evento cambiando su estado de BORRADOR a PUBLICADO.

    Solo el organizador del evento o un ADMIN puede publicarlo.
    El evento debe estar en estado BORRADOR para poder publicarse.

    Transición válida: BORRADOR → PUBLICADO
    """
    dto = PublicarEventoInputDTO(evento_id=evento_id, usuario_id=usuario.id)  # type: ignore[arg-type]
    result = use_case.execute(dto, usuario)
    cache.invalidate_all_eventos()

    return EventoPublicarResponse(**result.__dict__)
