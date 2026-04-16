"""
Excepciones de dominio para registros.

"""

from mis_eventos.domain.exceptions.domain_exceptions import DomainException

class RegistroNoEncontradoException(DomainException):
    """Excepción lanzada cuando no se encuentra un registro."""
    def __init__(self, registro_id: int | None = None) -> None:
        msg = f"Registro con ID {registro_id} no encontrado" if registro_id else "Registro no encontrado"
        super().__init__(msg)
        


class UsuarioYaRegistradoException(DomainException):
    """Excepción lanzada cuando un usuario ya está registrado en un evento."""
    def __init__(self, nombre_usuario: str, nombre_evento: str) -> None:
        super().__init__(
            f"El usuario {nombre_usuario} ya está registrado en el evento {nombre_evento}"
        )


class UsuarioNoInscritoEnEventoException(DomainException):
    """Intento de asistir a una sesión sin tener inscripción al evento padre."""

    def __init__(self) -> None:
        super().__init__(
            "Debes estar inscrito en el evento para poder registrarte en esta sesión."
        )
