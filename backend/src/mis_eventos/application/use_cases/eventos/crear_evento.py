"""
Caso de uso: Crear Evento.

Flujo:
  1. Validar nombre único (infra / persistencia)
  2. Instanciar `Evento` — la entidad valida fechas y duración mínima en `__post_init__`
  3. Persistir en la base de datos
  4. Devolver DTO con el evento creado
"""

from mis_eventos.application.dtos.evento_dtos import (
    CrearEventoInputDTO,
    CrearEventoOutputDTO,
)
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.exceptions.evento_exceptions import NombreDeEventoDuplicadoException
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class CrearEventoUseCase:
    def __init__(self, eventos_repo: EventosRepositoryInterface) -> None:
        self._eventos_repo = eventos_repo

    def execute(self, dto: CrearEventoInputDTO) -> CrearEventoOutputDTO:
        if self._eventos_repo.validar_nombre_unico(dto.nombre):
            raise NombreDeEventoDuplicadoException(dto.nombre)

        evento = Evento(
            nombre=dto.nombre,
            descripcion=dto.descripcion,
            fecha_inicio=dto.fecha_inicio,
            fecha_fin=dto.fecha_fin,
            capacidad_maxima=dto.capacidad_maxima,
            estado=dto.estado if dto.estado else EstadoEvento.PUBLICADO,
            organizador_id=dto.organizador_id,
        )

        evento_creado = self._eventos_repo.create(evento)

        return CrearEventoOutputDTO(
            id=evento_creado.id,  # type: ignore[arg-type]
            nombre=evento_creado.nombre,
            descripcion=evento_creado.descripcion,
            fecha_inicio=evento_creado.fecha_inicio,
            fecha_fin=evento_creado.fecha_fin,
            capacidad_maxima=evento_creado.capacidad_maxima,
            estado=evento_creado.estado,
            organizador_id=evento_creado.organizador_id,
            message=f"Evento '{evento_creado.nombre}' creado exitosamente",
        )
