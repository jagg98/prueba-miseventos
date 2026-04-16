"""
Puerto (interfaz) del repositorio de usuarios.

"""

from __future__ import annotations

from abc import ABC, abstractmethod

from mis_eventos.domain.entities.usuario_entity import Usuario


class UsuarioRepositoryInterface(ABC):

    @abstractmethod
    def create(self, usuario: Usuario) -> Usuario:
        """Persiste un nuevo usuario y devuelve la entidad con ID asignado."""
        ...

    @abstractmethod
    def get_by_id(self, usuario_id: int) -> Usuario | None:
        """Busca un usuario por su ID. Devuelve None si no existe."""
        ...

    @abstractmethod
    def get_by_email(self, email: str) -> Usuario | None:
        """Busca un usuario por su email. Devuelve None si no existe."""
        ...

    @abstractmethod
    def email_exists(self, email: str) -> bool:
        """Verifica si ya existe un usuario con ese email."""
        ...

    @abstractmethod
    def inactivar(self, usuario_id: int) -> Usuario | None:
        """Cambia el estado del usuario a inactivo (activo = False)."""
        ...

    @abstractmethod
    def id_exists(self, usuario_id: int) -> bool:
        """Verifica si existe un usuario con ese ID."""
        ...

    @abstractmethod
    def cambiar_rol(self, usuario_id: int, rol: str) -> Usuario | None:
        """Cambia el rol del usuario. Devuelve None si no existe."""
        ...

    # ── Métodos de paginación ────────────────────────────
    @abstractmethod
    def list_paginated(self, limit: int, offset: int) -> list[Usuario]:
        """Devuelve una lista paginada de usuarios."""
        ...

    @abstractmethod
    def count(self) -> int:
        """Devuelve el total de usuarios en la base de datos."""
        ...