"""
Value Object: EstadoEvento

Un Value Object es un objeto que se define por su valor, no por su identidad.
Por ejemplo, el color "rojo" siempre es "rojo" sin importar dónde se use.

EstadoEvento define los estados válidos de un evento usando un Enum de Python.
Esto garantiza que nunca pueda existir un evento con un estado inventado.
"""

from enum import Enum


class EstadoEvento(str, Enum):
    BORRADOR = "BORRADOR"
    PUBLICADO = "PUBLICADO"
    CANCELADO = "CANCELADO"
    FINALIZADO = "FINALIZADO"

    @staticmethod
    def transiciones_validas() -> dict["EstadoEvento", list["EstadoEvento"]]:
        """
        Define qué transiciones de estado son permitidas.
        Ej: BORRADOR puede pasar a PUBLICADO o CANCELADO,
            pero CANCELADO no puede volver a PUBLICADO.
        """
        return {
            EstadoEvento.BORRADOR: [EstadoEvento.PUBLICADO, EstadoEvento.CANCELADO],
            EstadoEvento.PUBLICADO: [EstadoEvento.CANCELADO, EstadoEvento.FINALIZADO],
            EstadoEvento.CANCELADO: [],
            EstadoEvento.FINALIZADO: [],
        }

    def puede_transicionar_a(self, nuevo_estado: "EstadoEvento") -> bool:
        return nuevo_estado in self.transiciones_validas().get(self, [])
