"""
Caso de uso: Obtener un evento por ID.

Reglas de negocio:
  - El evento debe existir
  - ADMIN/ORGANIZADOR: Puede ver cualquier evento
  - ASISTENTE: Solo puede ver eventos PUBLICADOS
"""

from mis_eventos.application.dtos.evento_dtos import EventoOutputDTO
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface


class ObtenerEventoUseCase:
    """
    Obtiene un evento por su ID.

    Validaciones:
      - El evento debe existir
      - Si el usuario es ASISTENTE, solo puede ver eventos PUBLICADOS
    """

    def __init__(self, evento_repo: EventosRepositoryInterface) -> None:
        self._evento_repo = evento_repo

    def execute(self, evento_id: int, usuario: Usuario) -> EventoOutputDTO:
        """
        Ejecuta el caso de uso.

        Args:
            evento_id: ID del evento a obtener
            usuario: Entidad Usuario con la info del token

        Returns:
            DTO con la información del evento

        Raises:
            EventoNoEncontradoException: Si el evento no existe
            PermisoInsuficienteException: Si el usuario no puede ver el evento
        """
        evento = self._evento_repo.get_by_id(evento_id)
        if evento is None:
            raise EventoNoEncontradoException(evento_id)

        puede_ver_cualquier_evento = usuario.puede_crear_eventos()
        if not puede_ver_cualquier_evento and not evento.es_publicado():
            raise PermisoInsuficienteException(
                "No tienes permisos para ver este evento"
            )

        return EventoOutputDTO(
            id=evento.id,  # type: ignore[arg-type]
            nombre=evento.nombre,
            descripcion=evento.descripcion,
            fecha_inicio=evento.fecha_inicio,
            fecha_fin=evento.fecha_fin,
            capacidad_maxima=evento.capacidad_maxima,
            estado=evento.estado,
            organizador_id=evento.organizador_id,
            asistentes_registrados=evento.asistentes_registrados,
        )
