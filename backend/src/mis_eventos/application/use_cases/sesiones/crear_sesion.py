"""
Caso de uso: Crear una sesión dentro de un evento.

Reglas de negocio:
  - Solo el organizador del evento o un ADMIN puede crear sesiones
  - El evento debe existir
  - La hora de fin debe ser posterior a la hora de inicio
  - La sesión debe estar dentro del rango de fechas del evento
  - La capacidad de la sesión no puede exceder la del evento
  - No debe haber solapamiento de horarios en la misma sala
"""

from mis_eventos.application.dtos.sesion_dtos import (
    CrearSesionInputDTO,
    CrearSesionOutputDTO,
)
from mis_eventos.domain.entities.sesion_entity import Sesion
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.exceptions.sesion_exceptions import (
    CapacidadSesionExcedeEventoException,
    FechasSesionInvalidasException,
    SesionFueraDeRangoEventoException,
    SesionSolapadaException,
    NombreDeSesionRegistradoException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class CrearSesionUseCase:
    """
    Crea una nueva sesión dentro de un evento.

    Validaciones:
      - El evento debe existir
      - Solo el organizador del evento o admin puede crear sesiones
      - Horarios válidos y sin solapamiento
      - Capacidad no excede la del evento
    """

    def __init__(
        self,
        sesion_repo: SesionesRepositoryInterface,
        evento_repo: EventosRepositoryInterface,
    ) -> None:
        self._sesion_repo = sesion_repo
        self._evento_repo = evento_repo

    def execute(
        self, dto: CrearSesionInputDTO, usuario: Usuario
    ) -> CrearSesionOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            dto: Datos de la sesión a crear
            usuario: Usuario autenticado

        Returns:
            DTO con la sesión creada

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            PermisoInsuficienteException: Si el usuario no tiene permisos
            FechasSesionInvalidasException: Si los horarios son inválidos
            SesionFueraDeRangoEventoException: Si la sesión está fuera del evento
            CapacidadSesionExcedeEventoException: Si la capacidad excede la del evento
            SesionSolapadaException: Si hay solapamiento de horarios
        """
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        puede_crear = usuario.es_admin() or evento.organizador_id == usuario.id
        if not puede_crear:
            raise PermisoInsuficienteException(
                "No tienes permisos para crear sesiones en este evento"
            )

        if self._sesion_repo.get_sesion_nombre_registrado(dto.nombre) is not None:
            raise NombreDeSesionRegistradoException(dto.nombre)

        sesion = Sesion(
            evento_id=dto.evento_id,
            nombre=dto.nombre,
            ponente=dto.ponente,
            hora_inicio=dto.hora_inicio,
            hora_fin=dto.hora_fin,
            capacidad_maxima=dto.capacidad_maxima,
            sala=dto.sala,
        )

        if not sesion.horarios_validos():
            raise FechasSesionInvalidasException()

        if not sesion.esta_dentro_de_evento(evento):
            raise SesionFueraDeRangoEventoException()

        if not sesion.capacidad_valida_para_evento(evento):
            raise CapacidadSesionExcedeEventoException(
                dto.capacidad_maxima, evento.capacidad_maxima
            )

        if self._sesion_repo.existe_solapamiento(
            sala=dto.sala,
            hora_inicio=dto.hora_inicio,
            hora_fin=dto.hora_fin,
            evento_id=dto.evento_id,
        ):
            raise SesionSolapadaException(dto.sala)

        sesion_creada = self._sesion_repo.create(sesion)

        return CrearSesionOutputDTO(
            id=sesion_creada.id,  # type: ignore[arg-type]
            evento_id=sesion_creada.evento_id,
            nombre=sesion_creada.nombre,
            ponente=sesion_creada.ponente,
            hora_inicio=sesion_creada.hora_inicio,
            hora_fin=sesion_creada.hora_fin,
            capacidad_maxima=sesion_creada.capacidad_maxima,
            sala=sesion_creada.sala,
            message=f"Sesión '{sesion_creada.nombre}' creada exitosamente",
        )
