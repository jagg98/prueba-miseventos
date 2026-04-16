"""
Router de sesiones.

Endpoints para gestión de sesiones dentro de eventos:
  - POST /eventos/{evento_id}/sesiones       → Crear sesión
  - GET /eventos/{evento_id}/sesiones        → Listar sesiones del evento
  - GET /sesiones/{sesion_id}                → Obtener sesión por ID
  - DELETE /sesiones/{sesion_id}             → Eliminar sesión
  - POST /sesiones/{sesion_id}/asistir       → Registrar asistencia
  - DELETE /sesiones/{sesion_id}/asistir     → Cancelar asistencia
"""

from fastapi import APIRouter, Depends, status

from mis_eventos.application.dtos.pagination_dtos import PaginationInputDTO
from mis_eventos.application.dtos.sesion_dtos import (
    CancelarAsistenciaSesionInputDTO,
    CrearSesionInputDTO,
    EliminarSesionInputDTO,
    RegistrarAsistenciaSesionInputDTO,
)
from mis_eventos.application.use_cases.sesiones.cancelar_asistencia_sesion import (
    CancelarAsistenciaSesionUseCase,
)
from mis_eventos.application.use_cases.sesiones.crear_sesion import CrearSesionUseCase
from mis_eventos.application.use_cases.sesiones.eliminar_sesion import (
    EliminarSesionUseCase,
)
from mis_eventos.application.use_cases.sesiones.listar_sesiones import (
    ListarSesionesPorEventoUseCase,
)
from mis_eventos.application.use_cases.sesiones.obtener_sesion import ObtenerSesionUseCase
from mis_eventos.application.use_cases.sesiones.registrar_asistencia_sesion import (
    RegistrarAsistenciaSesionUseCase,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.infrastructure.api.dependencies import (
    get_cancelar_asistencia_sesion_uc,
    get_crear_sesion_uc,
    get_current_organizador,
    get_current_user,
    get_eliminar_sesion_uc,
    get_listar_sesiones_uc,
    get_obtener_sesion_uc,
    get_pagination,
    get_registrar_asistencia_sesion_uc,
)
from mis_eventos.infrastructure.api.schemas.pagination_schemas import PaginatedResponse
from mis_eventos.infrastructure.api.schemas.sesion_schemas import (
    AsistenciaSesionResponse,
    CancelarAsistenciaSesionResponse,
    SesionCreateRequest,
    SesionCreateResponse,
    SesionDeleteResponse,
    SesionResponse,
)

router = APIRouter(prefix="/api", tags=["Sesiones"])


@router.post(
    "/eventos/{evento_id}/sesiones",
    response_model=SesionCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear sesión en evento",
)
def crear_sesion(
    evento_id: int,
    body: SesionCreateRequest,
    usuario: Usuario = Depends(get_current_organizador),
    use_case: CrearSesionUseCase = Depends(get_crear_sesion_uc),
) -> SesionCreateResponse:
    """
    Crea una nueva sesión dentro de un evento.

    Solo el organizador del evento o un ADMIN puede crear sesiones.

    Validaciones:
      - La hora de fin debe ser posterior a la hora de inicio
      - La sesión debe estar dentro del rango de fechas del evento
      - La capacidad no puede exceder la del evento
      - No debe haber solapamiento de horarios en la misma sala
    """
    dto = CrearSesionInputDTO(
        evento_id=evento_id,
        nombre=body.nombre,
        ponente=body.ponente,
        hora_inicio=body.hora_inicio,
        hora_fin=body.hora_fin,
        capacidad_maxima=body.capacidad_maxima,
        sala=body.sala,
    )
    result = use_case.execute(dto, usuario)

    return SesionCreateResponse(**result.__dict__)


@router.get(
    "/eventos/{evento_id}/sesiones",
    response_model=PaginatedResponse[SesionResponse],
    summary="Listar sesiones de un evento",
)
def listar_sesiones_evento(
    evento_id: int,
    pagination: PaginationInputDTO = Depends(get_pagination),
    usuario: Usuario = Depends(get_current_user),
    use_case: ListarSesionesPorEventoUseCase = Depends(get_listar_sesiones_uc),
) -> PaginatedResponse[SesionResponse]:
    """
    Lista todas las sesiones de un evento con paginación.

    Las sesiones se ordenan por hora de inicio.
    """
    result = use_case.execute(evento_id, pagination)

    return PaginatedResponse(
        items=[SesionResponse(**item.__dict__) for item in result.items],
        total=result.total,
        page=result.page,
        limit=result.limit,
    )


@router.get(
    "/sesiones/{sesion_id}",
    response_model=SesionResponse,
    summary="Obtener sesión por ID",
)
def obtener_sesion(
    sesion_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: ObtenerSesionUseCase = Depends(get_obtener_sesion_uc),
) -> SesionResponse:
    """
    Obtiene una sesión por su ID.
    """
    result = use_case.execute(sesion_id)
    return SesionResponse(**result.__dict__)


@router.delete(
    "/sesiones/{sesion_id}",
    response_model=SesionDeleteResponse,
    summary="Eliminar sesión",
)
def eliminar_sesion(
    sesion_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: EliminarSesionUseCase = Depends(get_eliminar_sesion_uc),
) -> SesionDeleteResponse:
    """
    Elimina una sesión de un evento.

    Solo el organizador del evento o un ADMIN puede eliminar sesiones.
    Esta acción también elimina todas las asistencias registradas.
    """
    dto = EliminarSesionInputDTO(sesion_id=sesion_id)
    result = use_case.execute(dto, usuario)

    return SesionDeleteResponse(**result.__dict__)


@router.post(
    "/sesiones/{sesion_id}/asistir",
    response_model=AsistenciaSesionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar asistencia a sesión",
)
def registrar_asistencia_sesion(
    sesion_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: RegistrarAsistenciaSesionUseCase = Depends(get_registrar_asistencia_sesion_uc),
) -> AsistenciaSesionResponse:
    """
    Registra la asistencia del usuario autenticado a una sesión.

    Validaciones:
      - El evento de la sesión debe estar PUBLICADO
      - El usuario debe estar inscrito previamente en el evento
      - La sesión debe tener capacidad disponible
      - El usuario no debe estar ya registrado en la sesión
    """
    dto = RegistrarAsistenciaSesionInputDTO(
        sesion_id=sesion_id,
        usuario_id=usuario.id,  # type: ignore[arg-type]
    )
    result = use_case.execute(dto)

    return AsistenciaSesionResponse(**result.__dict__)


@router.delete(
    "/sesiones/{sesion_id}/asistir",
    response_model=CancelarAsistenciaSesionResponse,
    summary="Cancelar asistencia a sesión",
)
def cancelar_asistencia_sesion(
    sesion_id: int,
    usuario: Usuario = Depends(get_current_user),
    use_case: CancelarAsistenciaSesionUseCase = Depends(get_cancelar_asistencia_sesion_uc),
) -> CancelarAsistenciaSesionResponse:
    """
    Cancela la asistencia del usuario autenticado a una sesión.

    Solo puede cancelar su propia asistencia.
    """
    dto = CancelarAsistenciaSesionInputDTO(
        sesion_id=sesion_id,
        usuario_id=usuario.id,  # type: ignore[arg-type]
    )
    result = use_case.execute(dto)

    return CancelarAsistenciaSesionResponse(**result.__dict__)
