"""
Entidad de dominio: Sesion

Contiene las reglas de negocio para sesiones dentro de eventos:
  - Validación de capacidad y registro
  - Detección de solapamiento de horarios
  - Validación de fechas dentro del rango del evento
"""

from dataclasses import dataclass, field
from datetime import datetime

from mis_eventos.domain.datetime_utils import (
    is_after,
    is_before,
    is_on_or_after,
    is_on_or_before,
)
from mis_eventos.domain.entities.evento_entity import Evento


@dataclass
class Sesion:
    nombre: str
    ponente: str
    hora_inicio: datetime
    hora_fin: datetime
    capacidad_maxima: int
    sala: str
    evento_id: int
    id: int | None = field(default=None)
    asistentes_registrados: int = field(default=0)

    def tiene_capacidad(self) -> bool:
        """Verifica si hay espacio disponible en la sesión."""
        return self.asistentes_registrados < self.capacidad_maxima

    def puede_registrar_asistente(self) -> bool:
        """Alias de tiene_capacidad para compatibilidad."""
        return self.tiene_capacidad()

    def registrar_asistente(self) -> None:
        """Incrementa el contador de asistentes."""
        self.asistentes_registrados += 1

    def cancelar_registro(self) -> None:
        """Decrementa el contador de asistentes."""
        if self.asistentes_registrados > 0:
            self.asistentes_registrados -= 1

    def lugares_disponibles(self) -> int:
        """Retorna la cantidad de lugares disponibles."""
        return self.capacidad_maxima - self.asistentes_registrados

    def es_solapada_con(self, otra_sesion: "Sesion") -> bool:
        """
        Verifica si esta sesión se solapa con otra en la misma sala.

        Dos sesiones se solapan si:
          - Están en la misma sala
          - Sus rangos de tiempo se intersectan
        """
        if self.sala != otra_sesion.sala:
            return False

        return is_before(self.hora_inicio, otra_sesion.hora_fin) and is_after(
            self.hora_fin, otra_sesion.hora_inicio
        )

    def horarios_validos(self) -> bool:
        """Verifica que la hora de fin sea posterior a la hora de inicio."""
        return is_after(self.hora_fin, self.hora_inicio)

    def esta_dentro_de_evento(self, evento: Evento) -> bool:
        """
        Verifica que la sesión esté dentro del rango de fechas del evento.

        La sesión debe empezar después o al mismo tiempo que el evento,
        y terminar antes o al mismo tiempo que el evento.
        """
        return is_on_or_after(self.hora_inicio, evento.fecha_inicio) and is_on_or_before(
            self.hora_fin, evento.fecha_fin
        )

    def capacidad_valida_para_evento(self, evento: Evento) -> bool:
        """
        Verifica que la capacidad de la sesión no exceda la del evento.
        """
        return self.capacidad_maxima <= evento.capacidad_maxima

