"""
Puerto (interfaz) del repositorio de sesiones.

Define las operaciones para gestionar sesiones dentro de eventos.
Incluye validación de solapamiento, paginación y CRUD completo.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from mis_eventos.domain.entities.sesion_entity import Sesion


class SesionesRepositoryInterface(ABC):

    @abstractmethod
    def create(self, sesion: Sesion) -> Sesion:
        """Crea una nueva sesión."""
        ...

    @abstractmethod
    def get_by_id(self, sesion_id: int) -> Sesion | None:
        """Obtiene una sesión por su ID."""
        ...

    @abstractmethod
    def get_by_evento_id(self, evento_id: int) -> list[Sesion]:
        """Obtiene todas las sesiones de un evento."""
        ...

    @abstractmethod
    def list_by_evento_paginated(
        self, evento_id: int, limit: int, offset: int
    ) -> list[Sesion]:
        """Lista sesiones de un evento con paginación."""
        ...

    @abstractmethod
    def count_by_evento(self, evento_id: int) -> int:
        """Cuenta el total de sesiones de un evento."""
        ...

    @abstractmethod
    def update(self, sesion: Sesion) -> Sesion:
        """Actualiza una sesión existente."""
        ...

    @abstractmethod
    def delete(self, sesion_id: int) -> bool:
        """Elimina una sesión. Retorna True si se eliminó."""
        ...

    @abstractmethod
    def existe_solapamiento(
        self,
        sala: str,
        hora_inicio: datetime,
        hora_fin: datetime,
        evento_id: int,
        excluir_sesion_id: int | None = None,
    ) -> bool:
        """
        Verifica si existe solapamiento de horarios en la misma sala.

        Args:
            sala: Nombre de la sala
            hora_inicio: Hora de inicio propuesta
            hora_fin: Hora de fin propuesta
            evento_id: ID del evento (para verificar solo dentro del mismo evento)
            excluir_sesion_id: ID de sesión a excluir (útil para updates)

        Returns:
            True si hay solapamiento, False si no
        """
        ...

    @abstractmethod
    def get_sesiones_solapadas(
        self,
        sala: str,
        hora_inicio: datetime,
        hora_fin: datetime,
        evento_id: int,
        excluir_sesion_id: int | None = None,
    ) -> list[Sesion]:
        """Obtiene las sesiones que se solapan con el horario dado."""
        ...

    

    @abstractmethod
    def get_sesion_nombre_registrado(self, nombre: str) -> Sesion | None:
        """Si ya existe una sesión con ese nombre (único global), devuelve la entidad; si no, None."""
        ...

    @abstractmethod
    def increment_capacidad_actual(self, sesion_id: int) -> None:
        """Incrementa en 1 asistencias registradas a la sesión."""

    @abstractmethod
    def decrement_capacidad_actual(self, sesion_id: int) -> None:
        """Decrementa en 1 (p. ej. al cancelar asistencia)."""
