"""
Puerto (interfaz) del repositorio de eventos.

Define las operaciones que cualquier implementación de repositorio debe soportar.
Incluye operaciones CRUD básicas, paginación y filtros por estado/usuario.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from mis_eventos.domain.entities.evento_entity import Evento


class EventosRepositoryInterface(ABC):

    @abstractmethod
    def create(self, evento: Evento) -> Evento:
        """Crea un nuevo evento."""
        ...

    @abstractmethod
    def get_by_id(self, evento_id: int) -> Evento | None:
        """Obtiene un evento por su ID."""
        ...

    @abstractmethod
    def get_by_usuario_id(self, usuario_id: int) -> list[Evento]:
        """Obtiene todos los eventos de un usuario."""
        ...

    @abstractmethod
    def validar_nombre_unico(self, nombre: str) -> bool:
        """Verifica si el nombre de un evento es único."""
        ...

    @abstractmethod
    def existe_otro_evento_con_nombre(self, nombre: str, excluir_evento_id: int) -> bool:
        """True si ya existe otro evento (distinto id) con ese nombre."""
        ...

    @abstractmethod
    def list(self) -> list[Evento]:
        """Obtiene todos los eventos."""
        ...

    @abstractmethod
    def list_paginated(
        self,
        limit: int,
        offset: int,
        solo_publicados: bool = False,
        nombre_contiene: str | None = None,
    ) -> list[Evento]:
        """
        Lista eventos con paginación.

        Args:
            limit: Cantidad máxima de eventos a retornar
            offset: Posición desde donde empezar
            solo_publicados: Si True, solo retorna eventos PUBLICADOS
            nombre_contiene: Si se informa, solo eventos cuyo nombre contiene este texto
                (coincidencia parcial, sin distinguir mayúsculas)
        """
        ...

    @abstractmethod
    def count(
        self,
        solo_publicados: bool = False,
        nombre_contiene: str | None = None,
    ) -> int:
        """
        Cuenta el total de eventos.

        Args:
            solo_publicados: Si True, solo cuenta eventos PUBLICADOS
            nombre_contiene: Mismo criterio que en list_paginated
        """
        ...

    @abstractmethod
    def list_by_usuario_paginated(
        self,
        usuario_id: int,
        limit: int,
        offset: int,
        nombre_contiene: str | None = None,
    ) -> list[Evento]:
        """Lista eventos de un usuario específico con paginación."""
        ...

    @abstractmethod
    def count_by_usuario(
        self, usuario_id: int, nombre_contiene: str | None = None
    ) -> int:
        """Cuenta el total de eventos de un usuario."""
        ...

    @abstractmethod
    def list_inscritos_paginated(
        self,
        usuario_id: int,
        limit: int,
        offset: int,
        nombre_contiene: str | None = None,
    ) -> list[Evento]:
        """
        Lista eventos en los que el usuario tiene inscripción (tabla registros).

        Orden típico: fecha de inicio del evento descendente.
        """

    @abstractmethod
    def count_inscritos_por_usuario(
        self, usuario_id: int, nombre_contiene: str | None = None
    ) -> int:
        """Total de inscripciones del usuario (un registro por evento)."""

    @abstractmethod
    def update(self, evento: Evento) -> Evento:
        """Actualiza un evento existente."""
        ...

    @abstractmethod
    def delete(self, evento_id: int) -> bool:
        """
        Elimina un evento por su ID.

        Returns:
            True si se eliminó correctamente, False si no existía.
        """
        ...

    @abstractmethod
    def increment_capacidad_actual(self, evento_id: int) -> None:
        """Incrementa en 1 el contador de inscripciones (capacidad actual)."""

    @abstractmethod
    def decrement_capacidad_actual(self, evento_id: int) -> None:
        """Decrementa en 1 el contador (p. ej. al cancelar inscripción)."""