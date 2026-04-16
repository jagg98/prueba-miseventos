"""
Excepciones de dominio para autenticación.
"""

from mis_eventos.domain.exceptions.domain_exceptions import DomainException

class CredencialesInvalidasException(DomainException):
    """Excepción lanzada cuando las credenciales son inválidas."""
    def __init__(self) -> None:
        super().__init__("Credenciales inválidas ")


class PermisoInsuficienteException(DomainException):
    """Excepción lanzada cuando no se tiene permiso para realizar una acción."""
    def __init__(self, mensaje: str = "No tienes permisos para realizar esta acción") -> None:
        super().__init__(mensaje)