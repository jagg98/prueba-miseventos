"""
Caso de uso: Actualizar un evento.

Reglas:
  - Solo organizador del evento o ADMIN
  - No editar si está FINALIZADO o CANCELADO
  - Nombre único (excluyendo el propio evento)
  - Al cambiar fechas o capacidad: todas las sesiones deben seguir dentro del
    rango del evento (`Sesion.esta_dentro_de_evento`) y capacidad de sesión ≤ nueva capacidad del evento
"""

from mis_eventos.application.dtos.evento_dtos import (
    ActualizarEventoInputDTO,
    ActualizarEventoOutputDTO,
)
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    ActualizacionEventoSesionesIncompatiblesException,
    EventoNoEditableException,
    EventoNoEncontradoException,
    NombreDeEventoDuplicadoException,
)
from mis_eventos.domain.exceptions.sesion_exceptions import (
    CapacidadSesionExcedeEventoException,
)
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface


class ActualizarEventoUseCase:
    def __init__(
        self,
        evento_repo: EventosRepositoryInterface,
        sesion_repo: SesionesRepositoryInterface,
    ) -> None:
        self._evento_repo = evento_repo
        self._sesion_repo = sesion_repo

    def execute(
        self, dto: ActualizarEventoInputDTO, usuario: Usuario
    ) -> ActualizarEventoOutputDTO:
        evento = self._evento_repo.get_by_id(dto.evento_id)
        if evento is None:
            raise EventoNoEncontradoException(dto.evento_id)

        if evento.es_finalizado() or evento.es_cancelado():
            raise EventoNoEditableException()

        puede = usuario.es_admin() or evento.organizador_id == usuario.id
        if not puede:
            raise PermisoInsuficienteException(
                "No tienes permisos para modificar este evento"
            )

        if dto.nombre is not None and self._evento_repo.existe_otro_evento_con_nombre(
            dto.nombre, dto.evento_id
        ):
            raise NombreDeEventoDuplicadoException(dto.nombre)

        nombre = dto.nombre if dto.nombre is not None else evento.nombre
        descripcion = dto.descripcion if dto.descripcion is not None else evento.descripcion
        fecha_inicio = dto.fecha_inicio if dto.fecha_inicio is not None else evento.fecha_inicio
        fecha_fin = dto.fecha_fin if dto.fecha_fin is not None else evento.fecha_fin
        capacidad_maxima = (
            dto.capacidad_maxima
            if dto.capacidad_maxima is not None
            else evento.capacidad_maxima
        )

        candidato = Evento(
            id=evento.id,
            nombre=nombre,
            descripcion=descripcion,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            capacidad_maxima=capacidad_maxima,
            estado=evento.estado,
            organizador_id=evento.organizador_id,
            asistentes_registrados=evento.asistentes_registrados,
        )

        sesiones = self._sesion_repo.get_by_evento_id(dto.evento_id)

        fuera = [s.nombre for s in sesiones if not s.esta_dentro_de_evento(candidato)]
        if fuera:
            raise ActualizacionEventoSesionesIncompatiblesException(fuera)

        for s in sesiones:
            if s.capacidad_maxima > capacidad_maxima:
                raise CapacidadSesionExcedeEventoException(
                    capacidad_sesion=s.capacidad_maxima,
                    capacidad_evento=capacidad_maxima,
                )

        actualizado = self._evento_repo.update(candidato)

        return ActualizarEventoOutputDTO(
            id=actualizado.id,  # type: ignore[arg-type]
            nombre=actualizado.nombre,
            descripcion=actualizado.descripcion,
            fecha_inicio=actualizado.fecha_inicio,
            fecha_fin=actualizado.fecha_fin,
            capacidad_maxima=actualizado.capacidad_maxima,
            estado=actualizado.estado,
            organizador_id=actualizado.organizador_id,
            asistentes_registrados=actualizado.asistentes_registrados,
            message=f"Evento '{actualizado.nombre}' actualizado correctamente",
        )
