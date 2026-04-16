"""
Entidad de dominio: Evento

Contiene las reglas de negocio para eventos:
  - Transiciones de estado válidas
  - Validación de capacidad y registro
  - Ventana temporal: fin > inicio y duración mínima
  - Verificación de estado para operaciones
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import ClassVar

from mis_eventos.domain.datetime_utils import comparable_pair
from mis_eventos.domain.exceptions.evento_exceptions import (
    DuracionEventoInsuficienteException,
    FechasEventoInvalidasException,
)
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


@dataclass
class Evento:
    """
    Regla de duración: `fecha_fin - fecha_inicio` debe ser >= duración mínima.

    El valor por defecto es 2 h hasta que la app llame a
    `configure_duracion_minima` con lo leído de variables de entorno.
    """

    _duracion_minima: ClassVar[timedelta] = timedelta(hours=2)

    nombre: str
    fecha_inicio: datetime
    fecha_fin: datetime
    capacidad_maxima: int
    estado: EstadoEvento
    organizador_id: int
    descripcion: str | None = None
    id: int | None = field(default=None)
    asistentes_registrados: int = field(default=0)

    @classmethod
    def configure_duracion_minima(cls, valor: timedelta) -> None:
        """
        Fija la duración mínima del evento (típicamente desde Settings al arrancar).

        No importa infraestructura aquí: solo recibe el timedelta ya resuelto.
        """
        cls._duracion_minima = valor

    def __post_init__(self) -> None:
        self._validar_ventana_temporal()

    def _validar_ventana_temporal(self) -> None:
        inicio, fin = comparable_pair(self.fecha_inicio, self.fecha_fin)
        if fin <= inicio:
            raise FechasEventoInvalidasException()
        minimo = type(self)._duracion_minima
        if fin - inicio < minimo:
            raise DuracionEventoInsuficienteException(
                horas_minimas=minimo.total_seconds() / 3600
            )

    def es_publicado(self) -> bool:
        return self.estado == EstadoEvento.PUBLICADO

    def es_cancelado(self) -> bool:
        return self.estado == EstadoEvento.CANCELADO

    def es_borrador(self) -> bool:
        return self.estado == EstadoEvento.BORRADOR

    def es_finalizado(self) -> bool:
        return self.estado == EstadoEvento.FINALIZADO

    def puede_transicionar_a(self, nuevo_estado: EstadoEvento) -> bool:
        return self.estado.puede_transicionar_a(nuevo_estado)

    def transicionar_a(self, nuevo_estado: EstadoEvento) -> bool:
        return self.estado.puede_transicionar_a(nuevo_estado)

    def acepta_registros(self) -> bool:
        """Solo eventos PUBLICADOS aceptan nuevos registros."""
        return self.es_publicado()

    def tiene_capacidad(self) -> bool:
        """Verifica si hay espacio disponible."""
        return self.asistentes_registrados < self.capacidad_maxima

    def puede_registrar_usuario(self) -> bool:
        """Verifica si el evento puede recibir un nuevo registro."""
        return self.acepta_registros() and self.tiene_capacidad()

    def incrementar_asistentes(self) -> None:
        """Incrementa el contador de asistentes registrados."""
        self.asistentes_registrados += 1

    def decrementar_asistentes(self) -> None:
        """Decrementa el contador de asistentes registrados."""
        if self.asistentes_registrados > 0:
            self.asistentes_registrados -= 1

    def lugares_disponibles(self) -> int:
        """Retorna la cantidad de lugares disponibles."""
        return self.capacidad_maxima - self.asistentes_registrados
