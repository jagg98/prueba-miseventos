"""
Excepciones de dominio para eventos.
"""

from mis_eventos.domain.exceptions.domain_exceptions import DomainException

class EventoNoEncontradoException(DomainException):
    """Excepción lanzada cuando no se encuentra un evento."""
    def __init__(self, evento_id: int | None = None) -> None:
        msg = f"Evento con ID {evento_id} no encontrado" if evento_id else "Evento no encontrado"
        super().__init__(msg)

class EventoLlenoException(DomainException):
    """Excepción lanzada cuando un evento ha alcanzado su capacidad máxima."""
    def __init__(self, evento_id: int) -> None:
        super().__init__(f"El evento {evento_id} ha alcanzado su capacidad máxima")


class TransicionEstadoInvalidaException(DomainException):
    """Excepción lanzada cuando no se puede cambiar de un estado a otro."""
    def __init__(self, estado_actual: str, estado_nuevo: str) -> None:
        super().__init__(
            f"No se puede cambiar de {estado_actual} a {estado_nuevo}"
        )


class CapacidadEventoInvalidaException(DomainException):
    """Excepción lanzada cuando la capacidad de un evento es inválida."""
    def __init__(self) -> None:
        super().__init__("La capacidad de un evento debe ser un número positivo")


class EventoCanceladoFinalizadoException(DomainException):
    """Excepción lanzada cuando un evento está cancelado o finalizado y no acepta nuevos registros."""
    def __init__(self, evento_id: int) -> None:
        super().__init__(
            f"El evento {evento_id} está cancelado y no acepta nuevos registros"
        )

class FechasEventoInvalidasException(DomainException):
    """Excepción lanzada cuando las fechas de un evento son inválidas."""
    def __init__(self) -> None:
        super().__init__("Las fechas de un evento deben ser válidas")


class DuracionEventoInsuficienteException(DomainException):
    """La ventana fecha_inicio → fecha_fin es menor al mínimo permitido."""

    def __init__(self, horas_minimas: float) -> None:
        super().__init__(
            f"El evento debe tener una duración mínima de {horas_minimas:g} horas "
            "entre la fecha de inicio y la de fin"
        )


class NombreDeEventoDuplicadoException(DomainException):
    """Excepción lanzada cuando ya existe un evento con el mismo nombre."""
    def __init__(self, nombre: str) -> None:
        super().__init__(f"Ya existe un evento con el nombre {nombre}")


class EventoNoEditableException(DomainException):
    """El evento no admite edición (p. ej. finalizado o cancelado)."""

    def __init__(self, motivo: str | None = None) -> None:
        super().__init__(
            motivo
            or "No se puede modificar un evento finalizado o cancelado"
        )


class ActualizacionEventoSesionesIncompatiblesException(DomainException):
    """Al cambiar fechas del evento, alguna sesión quedaría fuera del nuevo rango."""

    def __init__(self, nombres_sesiones: list[str]) -> None:
        if not nombres_sesiones:
            super().__init__(
                "No se puede actualizar el evento: hay sesiones incompatibles con el nuevo rango"
            )
            return
        mostrar = nombres_sesiones[:8]
        sufijo = f" (+{len(nombres_sesiones) - 8} más)" if len(nombres_sesiones) > 8 else ""
        super().__init__(
            "No se puede actualizar el rango del evento: las siguientes sesiones "
            f"quedarían fuera del nuevo horario: {', '.join(mostrar)}{sufijo}"
        )


class EventoTieneSesionesException(DomainException):
    """No se puede eliminar/cancelar un evento que tiene sesiones asociadas."""

    def __init__(self, evento_id: int) -> None:
        super().__init__(
            f"No se puede procesar el evento {evento_id}: tiene sesiones asociadas"
        )


class EventoTieneRegistrosException(DomainException):
    """No se puede eliminar/cancelar un evento que tiene registros (inscripciones)."""

    def __init__(self, evento_id: int) -> None:
        super().__init__(
            f"No se puede procesar el evento {evento_id}: tiene inscripciones asociadas"
        )
