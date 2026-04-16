"""
Excepciones de dominio.

Estas excepciones representan errores de NEGOCIO, no errores técnicos.
La capa de infraestructura las convierte en respuestas HTTP apropiadas.
"""


class DomainException(Exception):
    """Excepción base para todas las excepciones de dominio."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)










