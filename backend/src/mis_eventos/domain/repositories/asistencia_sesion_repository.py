"""
Puerto (interfaz) del repositorio de asistencia a sesiones.

Define las operaciones para gestionar la inscripción de usuarios a sesiones.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from mis_eventos.domain.entities.asistencia_sesion_entity import AsistenciaSesion


class AsistenciaSesionRepositoryInterface(ABC):

    @abstractmethod
    def create(self, asistencia: AsistenciaSesion) -> AsistenciaSesion:
        """Crea un nuevo registro de asistencia."""
        ...

    @abstractmethod
    def get_by_id(self, asistencia_id: int) -> AsistenciaSesion | None:
        """Obtiene una asistencia por su ID."""
        ...

    @abstractmethod
    def get_by_usuario_sesion(
        self, usuario_id: int, sesion_id: int
    ) -> AsistenciaSesion | None:
        """Obtiene la asistencia de un usuario a una sesión específica."""
        ...

    @abstractmethod
    def delete(self, asistencia_id: int) -> bool:
        """Elimina un registro de asistencia."""
        ...

    @abstractmethod
    def delete_by_usuario_sesion(self, usuario_id: int, sesion_id: int) -> bool:
        """Elimina la asistencia de un usuario a una sesión."""
        ...

    @abstractmethod
    def list_by_usuario(self, usuario_id: int) -> list[AsistenciaSesion]:
        """Lista todas las asistencias de un usuario."""
        ...

    @abstractmethod
    def list_by_sesion(self, sesion_id: int) -> list[AsistenciaSesion]:
        """Lista todas las asistencias a una sesión."""
        ...

    @abstractmethod
    def count_by_sesion(self, sesion_id: int) -> int:
        """Cuenta las asistencias a una sesión."""
        ...

    @abstractmethod
    def existe_asistencia(self, usuario_id: int, sesion_id: int) -> bool:
        """Verifica si un usuario ya está registrado en una sesión."""
        ...
