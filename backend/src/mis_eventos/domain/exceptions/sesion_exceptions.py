"""
Excepciones de dominio para sesiones.
"""

from mis_eventos.domain.exceptions.domain_exceptions import DomainException


class SesionNoEncontradaException(DomainException):
    """Excepcion lanzada cuando no se encuentra una sesion."""

    def __init__(self, sesion_id: int | None = None) -> None:
        msg = (
            f"sesion con ID {sesion_id} no encontrada"
            if sesion_id
            else "sesion no encontrada"
        )
        super().__init__(msg)


class SesionSolapadaException(DomainException):
    """Excepcion lanzada cuando ya existe una sesion en la misma sala en ese horario."""

    def __init__(self, sala: str) -> None:
        super().__init__(f"Ya existe una sesion en la sala '{sala}' en ese horario")


class FechasSesionInvalidasException(DomainException):
    """Excepcion lanzada cuando las fechas de una sesion son invalidas."""

    def __init__(self, mensaje: str | None = None) -> None:
        msg = mensaje or "La hora de fin debe ser posterior a la hora de inicio"
        super().__init__(msg)


class CapacidadSesionInvalidaException(DomainException):
    """Excepcion lanzada cuando la capacidad de una sesion es invalida."""

    def __init__(self, mensaje: str | None = None) -> None:
        msg = mensaje or "La capacidad de una sesion debe ser un numero positivo"
        super().__init__(msg)


class CapacidadSesionExcedeEventoException(DomainException):
    """Excepcion lanzada cuando la capacidad de la sesion excede la del evento."""

    def __init__(self, capacidad_sesion: int, capacidad_evento: int) -> None:
        super().__init__(
            f"La capacidad de la sesion ({capacidad_sesion}) no puede exceder "
            f"la capacidad del evento ({capacidad_evento})"
        )


class SesionFueraDeRangoEventoException(DomainException):
    """Excepcion lanzada cuando la sesion esta fuera del rango del evento."""

    def __init__(self) -> None:
        super().__init__(
            "La sesion debe estar dentro del rango de fechas del evento"
        )


class SesionLlenaException(DomainException):
    """Excepcion lanzada cuando una sesion ha alcanzado su capacidad maxima."""

    def __init__(self, sesion_id: int) -> None:
        super().__init__(f"La sesion {sesion_id} ha alcanzado su capacidad maxima")


class UsuarioYaRegistradoEnSesionException(DomainException):
    """Excepcion lanzada cuando un usuario ya esta registrado en una sesion."""

    def __init__(self, usuario_id: int, sesion_id: int) -> None:
        super().__init__(
            f"El usuario {usuario_id} ya esta registrado en la sesion {sesion_id}"
        )


class RegistroSesionNoEncontradoException(DomainException):
    """Excepcion lanzada cuando no se encuentra el registro de asistencia."""

    def __init__(self) -> None:
        super().__init__("No estas registrado en esta sesion")

class NombreDeSesionRegistradoException(DomainException):
    """Excepcion lanzada cuando el nombre de la sesion esta registrado."""

    def __init__(self, nombre: str) -> None:
        super().__init__(
            f"Ya existe una sesión con el nombre '{nombre}'"
        )
