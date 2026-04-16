"""
Implementación del repositorio de registros con PostgreSQL.

Gestiona la inscripción de usuarios a eventos.
"""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from mis_eventos.domain.entities.registro_entity import Registro
from mis_eventos.domain.repositories.registro_repository import RegistroRepositoryInterface
from mis_eventos.infrastructure.database.models.registro_model import RegistroModel


class PostgresRegistroRepository(RegistroRepositoryInterface):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, registro: Registro) -> Registro:
        db_registro = RegistroModel(
            usuario_id=registro.usuario_id,
            evento_id=registro.evento_id,
        )
        self._session.add(db_registro)
        self._session.commit()
        self._session.refresh(db_registro)

        return self._to_entity(db_registro)

    def get_by_id(self, registro_id: int) -> Registro | None:
        db_registro = (
            self._session.query(RegistroModel)
            .filter(RegistroModel.id == registro_id)
            .first()
        )
        return self._to_entity(db_registro) if db_registro else None

    def get_by_usuario_evento(
        self, usuario_id: int, evento_id: int
    ) -> Registro | None:
        db_registro = (
            self._session.query(RegistroModel)
            .filter(
                RegistroModel.usuario_id == usuario_id,
                RegistroModel.evento_id == evento_id,
            )
            .first()
        )
        return self._to_entity(db_registro) if db_registro else None

    def delete(self, registro_id: int) -> bool:
        db_registro = (
            self._session.query(RegistroModel)
            .filter(RegistroModel.id == registro_id)
            .first()
        )
        if db_registro is None:
            return False

        self._session.delete(db_registro)
        self._session.commit()
        return True

    def delete_by_usuario_evento(
        self, usuario_id: int, evento_id: int
    ) -> bool:
        db_registro = (
            self._session.query(RegistroModel)
            .filter(
                RegistroModel.usuario_id == usuario_id,
                RegistroModel.evento_id == evento_id,
            )
            .first()
        )
        if db_registro is None:
            return False

        self._session.delete(db_registro)
        self._session.commit()
        return True

    def list_by_usuario(self, usuario_id: int) -> list[Registro]:
        db_registros = (
            self._session.query(RegistroModel)
            .filter(RegistroModel.usuario_id == usuario_id)
            .all()
        )
        return [self._to_entity(r) for r in db_registros]

    def list_by_evento(self, evento_id: int) -> list[Registro]:
        db_registros = (
            self._session.query(RegistroModel)
            .filter(RegistroModel.evento_id == evento_id)
            .all()
        )
        return [self._to_entity(r) for r in db_registros]

    def count_by_evento(self, evento_id: int) -> int:
        result = (
            self._session.query(func.count(RegistroModel.id))
            .filter(RegistroModel.evento_id == evento_id)
            .scalar()
        )
        return result if result else 0

    def existe_registro(self, usuario_id: int, evento_id: int) -> bool:
        return (
            self._session.query(RegistroModel)
            .filter(
                RegistroModel.usuario_id == usuario_id,
                RegistroModel.evento_id == evento_id,
            )
            .count()
            > 0
        )

    @staticmethod
    def _to_entity(model: RegistroModel) -> Registro:
        return Registro(
            id=model.id,
            usuario_id=model.usuario_id,
            evento_id=model.evento_id,
            fecha_registro=model.fecha_registro,
        )
