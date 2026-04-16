"""
DTOs para usuarios.

"""

from dataclasses import dataclass

from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


@dataclass(frozen=True)
class UsuarioListItemOutputDTO:
    """Usuario en listados de API (sin datos sensibles)."""

    id: int
    email: str
    nombre: str
    rol: RolUsuario
    activo: bool


@dataclass(frozen=True)
class InactivarUsuarioInputDTO:
    """usuario_id: afectado; ejecutor_id: admin que ejecuta la acción."""

    usuario_id: int
    ejecutor_id: int


@dataclass(frozen=True)
class InactivarUsuarioOutputDTO:
    message: str
    usuario_id: int
    nombre: str


@dataclass(frozen=True)
class CambioRolUsuarioInputDTO:
    """usuario_id: afectado; ejecutor_id: admin que ejecuta la acción."""

    usuario_id: int
    rol: RolUsuario
    ejecutor_id: int


@dataclass(frozen=True)
class CambioRolUsuarioOutputDTO:
    message: str
    usuario_id: int
    nombre: str
    rol: RolUsuario
