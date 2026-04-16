"""
Excepciones de dominio para usuarios.

"""

from mis_eventos.domain.exceptions.domain_exceptions import DomainException




class YaRegistradoException(DomainException):
    """Excepción lanzada cuando un usuario ya está registrado en un evento."""
    def __init__(self, usuario_id: int, evento_id: int) -> None:
        super().__init__(
            f"El usuario {usuario_id} ya está registrado en el evento {evento_id}"
        )

class UsuarioNoEncontradoException(DomainException):
    """Excepción lanzada cuando no se encuentra un usuario."""
    def __init__(self, identificador: str | int | None = None) -> None:
        msg = f"Usuario '{identificador}' no encontrado" if identificador else "Usuario no encontrado"
        super().__init__(msg)

class UsuarioNoInactivadoException(DomainException):
    """Excepción lanzada cuando no se pudo inactivar al usuario."""
    def __init__(self, usuario_id: int | None = None) -> None:
        msg = f"No se pudo inactivar el usuario con ID {usuario_id}" if usuario_id else "No se pudo inactivar el usuario"
        super().__init__(msg)

class UsuarioExisteException(DomainException):
    """Excepción lanzada cuando ya existe un usuario con el mismo identificador."""
    def __init__(self, email: str | None = None) -> None:
        msg = f"Ya existe un usuario con el email {email}" if email else "El usuario ya existe"
        super().__init__(msg)

class EmailDuplicadoException(DomainException):
    """Excepción lanzada cuando ya existe un usuario con el mismo email."""
    def __init__(self, email: str) -> None:
        super().__init__(f"Ya existe un usuario con el email {email}")