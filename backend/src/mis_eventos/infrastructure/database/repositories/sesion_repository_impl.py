"""
Implementación del repositorio de sesiones con PostgreSQL.

Incluye validación de solapamiento de horarios en la misma sala.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import and_, func, or_, text
from sqlalchemy.orm import Session

from mis_eventos.domain.entities.sesion_entity import Sesion
from mis_eventos.domain.repositories.sesiones_repository import SesionesRepositoryInterface
from mis_eventos.infrastructure.database.models.sesion_model import SesionModel


class PostgresSesionesRepository(SesionesRepositoryInterface):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, sesion: Sesion) -> Sesion:
        db_sesion = SesionModel(
            evento_id=sesion.evento_id,
            nombre=sesion.nombre,
            ponente=sesion.ponente,
            hora_inicio=sesion.hora_inicio,
            hora_fin=sesion.hora_fin,
            capacidad_maxima=sesion.capacidad_maxima,
            sala=sesion.sala,
            capacidad_actual=sesion.asistentes_registrados,
        )
        self._session.add(db_sesion)
        self._session.commit()
        self._session.refresh(db_sesion)

        return self._to_entity(db_sesion)

    def get_by_id(self, sesion_id: int) -> Sesion | None:
        db_sesion = (
            self._session.query(SesionModel)
            .filter(SesionModel.id == sesion_id)
            .first()
        )
        return self._to_entity(db_sesion) if db_sesion else None

    def get_by_evento_id(self, evento_id: int) -> list[Sesion]:
        db_sesiones = (
            self._session.query(SesionModel)
            .filter(SesionModel.evento_id == evento_id)
            .order_by(SesionModel.hora_inicio)
            .all()
        )
        return [self._to_entity(s) for s in db_sesiones]

    def list_by_evento_paginated(
        self, evento_id: int, limit: int, offset: int
    ) -> list[Sesion]:
        db_sesiones = (
            self._session.query(SesionModel)
            .filter(SesionModel.evento_id == evento_id)
            .order_by(SesionModel.hora_inicio)
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_entity(s) for s in db_sesiones]

    def count_by_evento(self, evento_id: int) -> int:
        result = (
            self._session.query(func.count(SesionModel.id))
            .filter(SesionModel.evento_id == evento_id)
            .scalar()
        )
        return result if result else 0

    def update(self, sesion: Sesion) -> Sesion:
        db_sesion = (
            self._session.query(SesionModel)
            .filter(SesionModel.id == sesion.id)
            .first()
        )
        if db_sesion is None:
            raise ValueError(f"Sesión con ID {sesion.id} no encontrada")

        db_sesion.nombre = sesion.nombre
        db_sesion.ponente = sesion.ponente
        db_sesion.hora_inicio = sesion.hora_inicio
        db_sesion.hora_fin = sesion.hora_fin
        db_sesion.capacidad_maxima = sesion.capacidad_maxima
        db_sesion.sala = sesion.sala

        self._session.commit()
        self._session.refresh(db_sesion)
        return self._to_entity(db_sesion)

    def delete(self, sesion_id: int) -> bool:
        db_sesion = (
            self._session.query(SesionModel)
            .filter(SesionModel.id == sesion_id)
            .first()
        )
        if db_sesion is None:
            return False

        self._session.delete(db_sesion)
        self._session.commit()
        return True

    def increment_capacidad_actual(self, sesion_id: int) -> None:
        self._session.execute(
            text(
                "UPDATE sesiones SET capacidad_actual = capacidad_actual + 1 "
                "WHERE id = :id"
            ),
            {"id": sesion_id},
        )
        self._session.commit()

    def decrement_capacidad_actual(self, sesion_id: int) -> None:
        self._session.execute(
            text(
                "UPDATE sesiones SET capacidad_actual = capacidad_actual - 1 "
                "WHERE id = :id AND capacidad_actual > 0"
            ),
            {"id": sesion_id},
        )
        self._session.commit()

    def get_sesion_nombre_registrado(self, nombre: str) -> Sesion | None:
        db = (
            self._session.query(SesionModel)
            .filter(SesionModel.nombre == nombre)
            .first()
        )
        return self._to_entity(db) if db else None

    def existe_solapamiento(
        self,
        sala: str,
        hora_inicio: datetime,
        hora_fin: datetime,
        evento_id: int,
        excluir_sesion_id: int | None = None,
    ) -> bool:
        query = self._session.query(SesionModel).filter(
            SesionModel.evento_id == evento_id,
            SesionModel.sala == sala,
            or_(
                and_(
                    SesionModel.hora_inicio < hora_fin,
                    SesionModel.hora_fin > hora_inicio,
                ),
            ),
        )

        if excluir_sesion_id:
            query = query.filter(SesionModel.id != excluir_sesion_id)

        return query.count() > 0

    def get_sesiones_solapadas(
        self,
        sala: str,
        hora_inicio: datetime,
        hora_fin: datetime,
        evento_id: int,
        excluir_sesion_id: int | None = None,
    ) -> list[Sesion]:
        query = self._session.query(SesionModel).filter(
            SesionModel.evento_id == evento_id,
            SesionModel.sala == sala,
            or_(
                and_(
                    SesionModel.hora_inicio < hora_fin,
                    SesionModel.hora_fin > hora_inicio,
                ),
            ),
        )

        if excluir_sesion_id:
            query = query.filter(SesionModel.id != excluir_sesion_id)

        return [self._to_entity(s) for s in query.all()]

    @staticmethod
    def _to_entity(model: SesionModel) -> Sesion:
        return Sesion(
            id=model.id,
            evento_id=model.evento_id,
            nombre=model.nombre,
            ponente=model.ponente,
            hora_inicio=model.hora_inicio,
            hora_fin=model.hora_fin,
            capacidad_maxima=model.capacidad_maxima,
            sala=model.sala,
            asistentes_registrados=model.capacidad_actual,
        )
