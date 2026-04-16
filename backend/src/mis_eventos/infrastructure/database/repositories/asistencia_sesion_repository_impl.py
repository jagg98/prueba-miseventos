"""
Implementación del repositorio de asistencia a sesiones con PostgreSQL.
"""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from mis_eventos.domain.entities.asistencia_sesion_entity import AsistenciaSesion
from mis_eventos.domain.repositories.asistencia_sesion_repository import (
    AsistenciaSesionRepositoryInterface,
)
from mis_eventos.infrastructure.database.models.asistencia_sesion_model import (
    AsistenciaSesionModel,
)


class PostgresAsistenciaSesionRepository(AsistenciaSesionRepositoryInterface):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, asistencia: AsistenciaSesion) -> AsistenciaSesion:
        db_asistencia = AsistenciaSesionModel(
            usuario_id=asistencia.usuario_id,
            sesion_id=asistencia.sesion_id,
        )
        self._session.add(db_asistencia)
        self._session.commit()
        self._session.refresh(db_asistencia)

        return self._to_entity(db_asistencia)

    def get_by_id(self, asistencia_id: int) -> AsistenciaSesion | None:
        db_asistencia = (
            self._session.query(AsistenciaSesionModel)
            .filter(AsistenciaSesionModel.id == asistencia_id)
            .first()
        )
        return self._to_entity(db_asistencia) if db_asistencia else None

    def get_by_usuario_sesion(
        self, usuario_id: int, sesion_id: int
    ) -> AsistenciaSesion | None:
        db_asistencia = (
            self._session.query(AsistenciaSesionModel)
            .filter(
                AsistenciaSesionModel.usuario_id == usuario_id,
                AsistenciaSesionModel.sesion_id == sesion_id,
            )
            .first()
        )
        return self._to_entity(db_asistencia) if db_asistencia else None

    def delete(self, asistencia_id: int) -> bool:
        db_asistencia = (
            self._session.query(AsistenciaSesionModel)
            .filter(AsistenciaSesionModel.id == asistencia_id)
            .first()
        )
        if db_asistencia is None:
            return False

        self._session.delete(db_asistencia)
        self._session.commit()
        return True

    def delete_by_usuario_sesion(self, usuario_id: int, sesion_id: int) -> bool:
        db_asistencia = (
            self._session.query(AsistenciaSesionModel)
            .filter(
                AsistenciaSesionModel.usuario_id == usuario_id,
                AsistenciaSesionModel.sesion_id == sesion_id,
            )
            .first()
        )
        if db_asistencia is None:
            return False

        self._session.delete(db_asistencia)
        self._session.commit()
        return True

    def list_by_usuario(self, usuario_id: int) -> list[AsistenciaSesion]:
        db_asistencias = (
            self._session.query(AsistenciaSesionModel)
            .filter(AsistenciaSesionModel.usuario_id == usuario_id)
            .all()
        )
        return [self._to_entity(a) for a in db_asistencias]

    def list_by_sesion(self, sesion_id: int) -> list[AsistenciaSesion]:
        db_asistencias = (
            self._session.query(AsistenciaSesionModel)
            .filter(AsistenciaSesionModel.sesion_id == sesion_id)
            .all()
        )
        return [self._to_entity(a) for a in db_asistencias]

    def count_by_sesion(self, sesion_id: int) -> int:
        result = (
            self._session.query(func.count(AsistenciaSesionModel.id))
            .filter(AsistenciaSesionModel.sesion_id == sesion_id)
            .scalar()
        )
        return result if result else 0

    def existe_asistencia(self, usuario_id: int, sesion_id: int) -> bool:
        return (
            self._session.query(AsistenciaSesionModel)
            .filter(
                AsistenciaSesionModel.usuario_id == usuario_id,
                AsistenciaSesionModel.sesion_id == sesion_id,
            )
            .count()
            > 0
        )

    @staticmethod
    def _to_entity(model: AsistenciaSesionModel) -> AsistenciaSesion:
        return AsistenciaSesion(
            id=model.id,
            usuario_id=model.usuario_id,
            sesion_id=model.sesion_id,
            fecha_registro=model.fecha_registro,
        )
