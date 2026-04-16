"""
Entidad de dominio: Usuario

"""

from dataclasses import dataclass, field

from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


@dataclass
class Usuario:
    email: str
    nombre: str
    hashed_password: str
    rol: RolUsuario = RolUsuario.ASISTENTE
    activo: bool = True
    id: int | None = field(default=None)
    numero_eventos: int = field(default=1)

    def es_admin(self) -> bool:
        return self.rol == RolUsuario.ADMIN

    def es_organizador(self) -> bool:
        return self.rol == RolUsuario.ORGANIZADOR

    def puede_crear_eventos(self) -> bool:
        """Solo organizadores y admins pueden crear eventos."""
        return self.rol in (RolUsuario.ORGANIZADOR, RolUsuario.ADMIN)
    
    def puede_crear_sesiones(self) -> bool:
        """Solo organizadores y admins pueden crear sesiones."""
        return self.rol in (RolUsuario.ORGANIZADOR, RolUsuario.ADMIN)

    def desactivar(self) -> None:
        self.activo = False

    def activar(self) -> None:
        self.activo = True
