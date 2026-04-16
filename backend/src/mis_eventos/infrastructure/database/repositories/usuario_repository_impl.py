"""
Adaptador: Implementación del repositorio de usuarios con PostgreSQL.

"""

from __future__ import annotations

from sqlalchemy.orm import Session

from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.repositories.usuario_repository import UsuarioRepositoryInterface
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario
from mis_eventos.infrastructure.database.models.usuario_model import UsuarioModel


class PostgresUsuarioRepository(UsuarioRepositoryInterface):

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, usuario: Usuario) -> Usuario:
        db_usuario = UsuarioModel(
            email=usuario.email,
            nombre=usuario.nombre,
            hashed_password=usuario.hashed_password,
            rol=usuario.rol,
            activo=usuario.activo,
        )
        self._session.add(db_usuario)
        self._session.commit()
        self._session.refresh(db_usuario)
        return self._to_entity(db_usuario)

    def get_by_id(self, usuario_id: int) -> Usuario | None:
        db_usuario = (
            self._session.query(UsuarioModel)
            .filter(UsuarioModel.id == usuario_id)
            .first()
        )
        return self._to_entity(db_usuario) if db_usuario else None

    def get_by_email(self, email: str) -> Usuario | None:
        db_usuario = (
            self._session.query(UsuarioModel)
            .filter(UsuarioModel.email == email)
            .first()
        )
        return self._to_entity(db_usuario) if db_usuario else None

    def email_exists(self, email: str) -> bool:
        return (
            self._session.query(UsuarioModel)
            .filter(UsuarioModel.email == email)
            .count()
            > 0
        )

    def id_exists(self, usuario_id: int) -> bool:
        return (
            self._session.query(UsuarioModel)
            .filter(UsuarioModel.id == usuario_id)
            .count()
            > 0
        )

    def inactivar(self, usuario_id: int) -> Usuario | None:
        db_usuario = (
            self._session.query(UsuarioModel)
            .filter(UsuarioModel.id == usuario_id)
            .first()
        )
        if db_usuario is None:
            return None

        db_usuario.activo = False
        self._session.commit()
        self._session.refresh(db_usuario)
        return self._to_entity(db_usuario)

    def cambiar_rol(self, usuario_id: int, rol: str) -> Usuario | None:
        db_usuario = (
            self._session.query(UsuarioModel)
            .filter(UsuarioModel.id == usuario_id)
            .first()
        )
        if db_usuario is None:
            return None

        db_usuario.rol = rol
        self._session.commit()
        self._session.refresh(db_usuario)
        return self._to_entity(db_usuario)


    def list_paginated(self, limit: int, offset: int) -> list[Usuario]:
        db_usuarios = (
            self._session.query(UsuarioModel)
            .order_by(UsuarioModel.id)
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_entity(u) for u in db_usuarios]

    def count(self) -> int:
        return self._session.query(UsuarioModel).count()

    @staticmethod
    def _to_entity(model: UsuarioModel) -> Usuario:
        """Convierte un modelo SQLAlchemy a entidad de dominio."""
        return Usuario(
            id=model.id,
            email=model.email,
            nombre=model.nombre,
            hashed_password=model.hashed_password,
            rol=RolUsuario(model.rol),
            activo=model.activo,
        )
