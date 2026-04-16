"""
Puerto (interfaz) del repositorio de registros.

Define las operaciones para gestionar la inscripción de usuarios a eventos.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from mis_eventos.domain.entities.registro_entity import Registro


class RegistroRepositoryInterface(ABC):

    @abstractmethod
    def create(self, registro: Registro) -> Registro:
        """Crea un nuevo registro (inscripción a evento)."""
        ...

    @abstractmethod
    def get_by_id(self, registro_id: int) -> Registro | None:
        """Obtiene un registro por su ID."""
        ...

    @abstractmethod
    def get_by_usuario_evento(
        self, usuario_id: int, evento_id: int
    ) -> Registro | None:
        """
        Obtiene el registro de un usuario en un evento específico.
        Útil para verificar si ya está inscrito.
        """
        ...

    @abstractmethod
    def delete(self, registro_id: int) -> bool:
        """
        Elimina un registro (cancela inscripción).

        Returns:
            True si se eliminó, False si no existía.
        """
        ...

    @abstractmethod
    def delete_by_usuario_evento(
        self, usuario_id: int, evento_id: int
    ) -> bool:
        """
        Elimina el registro de un usuario en un evento específico.

        Returns:
            True si se eliminó, False si no existía.
        """
        ...

    @abstractmethod
    def list_by_usuario(self, usuario_id: int) -> list[Registro]:
        """Lista todos los registros de un usuario (sus eventos)."""
        ...

    @abstractmethod
    def list_by_evento(self, evento_id: int) -> list[Registro]:
        """Lista todos los registros de un evento (sus asistentes)."""
        ...

    @abstractmethod
    def count_by_evento(self, evento_id: int) -> int:
        """Cuenta los registros de un evento (asistentes inscritos)."""
        ...

    @abstractmethod
    def existe_registro(self, usuario_id: int, evento_id: int) -> bool:
        """Verifica si un usuario ya está registrado en un evento."""
        ...
