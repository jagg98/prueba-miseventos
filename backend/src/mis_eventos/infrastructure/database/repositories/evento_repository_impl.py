"""
Implementación del repositorio de eventos con PostgreSQL.

Incluye operaciones CRUD, paginación y filtros por estado/usuario.
"""

from __future__ import annotations

from sqlalchemy import func, text
from sqlalchemy.orm import Session

from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.repositories.eventos_repository import EventosRepositoryInterface
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento
from mis_eventos.infrastructure.database.models.evento_model import EventoModel
from mis_eventos.infrastructure.database.models.registro_model import RegistroModel


class PostgresEventosRepository(EventosRepositoryInterface):
    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _patron_ilike_nombre(nombre_contiene: str | None) -> str | None:
        """
        Construye el patrón LIKE/ILIKE para búsqueda parcial por nombre.

        Escapa %, _ y \\ del texto para que se busquen de forma literal.
        """
        if nombre_contiene is None:
            return None
        s = nombre_contiene.strip()
        if not s:
            return None
        s = s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        return f"%{s}%"

    def _aplicar_filtro_nombre_evento(self, query, nombre_contiene: str | None):
        pattern = self._patron_ilike_nombre(nombre_contiene)
        if pattern is None:
            return query
        return query.filter(EventoModel.nombre.ilike(pattern, escape="\\"))

    def create(self, evento: Evento) -> Evento:
        db_evento = EventoModel(
            nombre=evento.nombre,
            descripcion=evento.descripcion,
            fecha_inicio=evento.fecha_inicio,
            fecha_fin=evento.fecha_fin,
            capacidad_maxima=evento.capacidad_maxima,
            estado=evento.estado,
            organizador_id=evento.organizador_id,
            capacidad_actual=evento.asistentes_registrados,
        )
        self._session.add(db_evento)
        self._session.commit()
        self._session.refresh(db_evento)

        return self._to_entity(db_evento)

    def get_by_id(self, evento_id: int) -> Evento | None:
        db_evento = (
            self._session.query(EventoModel)
            .filter(EventoModel.id == evento_id)
            .first()
        )
        return self._to_entity(db_evento) if db_evento else None

    def get_by_usuario_id(self, usuario_id: int) -> list[Evento]:
        db_eventos = (
            self._session.query(EventoModel)
            .filter(EventoModel.organizador_id == usuario_id)
            .all()
        )
        return [self._to_entity(db_evento) for db_evento in db_eventos]

    def validar_nombre_unico(self, nombre: str) -> bool:
        return (
            self._session.query(EventoModel)
            .filter(EventoModel.nombre == nombre)
            .count()
            > 0
        )

    def existe_otro_evento_con_nombre(self, nombre: str, excluir_evento_id: int) -> bool:
        return (
            self._session.query(EventoModel)
            .filter(
                EventoModel.nombre == nombre,
                EventoModel.id != excluir_evento_id,
            )
            .count()
            > 0
        )

    def list(self) -> list[Evento]:
        db_eventos = self._session.query(EventoModel).all()
        return [self._to_entity(db_evento) for db_evento in db_eventos]

    def list_paginated(
        self,
        limit: int,
        offset: int,
        solo_publicados: bool = False,
        nombre_contiene: str | None = None,
    ) -> list[Evento]:
        query = self._session.query(EventoModel)

        if solo_publicados:
            query = query.filter(EventoModel.estado == EstadoEvento.PUBLICADO)

        query = self._aplicar_filtro_nombre_evento(query, nombre_contiene)

        db_eventos = (
            query.order_by(EventoModel.fecha_inicio.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_entity(db_evento) for db_evento in db_eventos]

    def count(
        self,
        solo_publicados: bool = False,
        nombre_contiene: str | None = None,
    ) -> int:
        query = self._session.query(func.count(EventoModel.id))

        if solo_publicados:
            query = query.filter(EventoModel.estado == EstadoEvento.PUBLICADO)

        query = self._aplicar_filtro_nombre_evento(query, nombre_contiene)

        result = query.scalar()
        return result if result else 0

    def list_by_usuario_paginated(
        self,
        usuario_id: int,
        limit: int,
        offset: int,
        nombre_contiene: str | None = None,
    ) -> list[Evento]:
        query = (
            self._session.query(EventoModel)
            .filter(EventoModel.organizador_id == usuario_id)
        )
        query = self._aplicar_filtro_nombre_evento(query, nombre_contiene)
        db_eventos = (
            query.order_by(EventoModel.fecha_inicio.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_entity(db_evento) for db_evento in db_eventos]

    def count_by_usuario(
        self, usuario_id: int, nombre_contiene: str | None = None
    ) -> int:
        query = (
            self._session.query(func.count(EventoModel.id))
            .filter(EventoModel.organizador_id == usuario_id)
        )
        query = self._aplicar_filtro_nombre_evento(query, nombre_contiene)
        result = query.scalar()
        return result if result else 0

    def list_inscritos_paginated(
        self,
        usuario_id: int,
        limit: int,
        offset: int,
        nombre_contiene: str | None = None,
    ) -> list[Evento]:
        query = (
            self._session.query(EventoModel)
            .join(RegistroModel, RegistroModel.evento_id == EventoModel.id)
            .filter(RegistroModel.usuario_id == usuario_id)
        )
        query = self._aplicar_filtro_nombre_evento(query, nombre_contiene)
        db_eventos = (
            query.order_by(EventoModel.fecha_inicio.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_entity(e) for e in db_eventos]

    def count_inscritos_por_usuario(
        self, usuario_id: int, nombre_contiene: str | None = None
    ) -> int:
        query = (
            self._session.query(func.count(RegistroModel.id))
            .join(EventoModel, RegistroModel.evento_id == EventoModel.id)
            .filter(RegistroModel.usuario_id == usuario_id)
        )
        query = self._aplicar_filtro_nombre_evento(query, nombre_contiene)
        result = query.scalar()
        return result if result else 0

    def update(self, evento: Evento) -> Evento:
        db_evento = (
            self._session.query(EventoModel)
            .filter(EventoModel.id == evento.id)
            .first()
        )
        if db_evento is None:
            raise ValueError(f"Evento con ID {evento.id} no encontrado")

        db_evento.nombre = evento.nombre
        db_evento.descripcion = evento.descripcion
        db_evento.fecha_inicio = evento.fecha_inicio
        db_evento.fecha_fin = evento.fecha_fin
        db_evento.capacidad_maxima = evento.capacidad_maxima
        db_evento.estado = evento.estado

        self._session.commit()
        self._session.refresh(db_evento)
        return self._to_entity(db_evento)

    def delete(self, evento_id: int) -> bool:
        db_evento = (
            self._session.query(EventoModel)
            .filter(EventoModel.id == evento_id)
            .first()
        )
        if db_evento is None:
            return False

        self._session.delete(db_evento)
        self._session.commit()
        return True

    def increment_capacidad_actual(self, evento_id: int) -> None:
        self._session.execute(
            text(
                "UPDATE eventos SET capacidad_actual = capacidad_actual + 1 "
                "WHERE id = :id"
            ),
            {"id": evento_id},
        )
        self._session.commit()

    def decrement_capacidad_actual(self, evento_id: int) -> None:
        self._session.execute(
            text(
                "UPDATE eventos SET capacidad_actual = capacidad_actual - 1 "
                "WHERE id = :id AND capacidad_actual > 0"
            ),
            {"id": evento_id},
        )
        self._session.commit()

    @staticmethod
    def _to_entity(model: EventoModel) -> Evento:
        return Evento(
            id=model.id,
            nombre=model.nombre,
            descripcion=model.descripcion,
            fecha_inicio=model.fecha_inicio,
            fecha_fin=model.fecha_fin,
            capacidad_maxima=model.capacidad_maxima,
            estado=model.estado,
            organizador_id=model.organizador_id,
            asistentes_registrados=model.capacidad_actual,
        )