"""
Paquete de dependencias FastAPI.

Re-exporta todas las dependencias desde sus módulos especializados
para mantener compatibilidad con los imports existentes:
    from mis_eventos.infrastructure.api.dependencies import get_current_user
"""

from mis_eventos.infrastructure.api.dependencies.auth_deps import (
    get_autenticar_usuario_uc,
    get_registrar_usuario_uc,
)
from mis_eventos.infrastructure.api.dependencies.common import (
    get_current_admin,
    get_current_organizador,
    get_current_user,
    get_db,
    get_nombre_evento_busqueda,
    get_pagination,
    oauth2_scheme,
    get_cache,
)
from mis_eventos.infrastructure.api.dependencies.evento_deps import (
    get_actualizar_evento_uc,
    get_cancelar_evento_uc,
    get_crear_evento_uc,
    get_eliminar_evento_uc,
    get_finalizar_evento_uc,
    get_listar_eventos_uc,
    get_listar_eventos_usuario_uc,
    get_obtener_evento_uc,
    get_publicar_evento_uc,
)
from mis_eventos.infrastructure.api.dependencies.registro_deps import (
    get_cancelar_registro_uc,
    get_listar_mis_eventos_uc,
    get_registrar_usuario_evento_uc,
)
from mis_eventos.infrastructure.api.dependencies.sesion_deps import (
    get_cancelar_asistencia_sesion_uc,
    get_crear_sesion_uc,
    get_eliminar_sesion_uc,
    get_listar_sesiones_uc,
    get_obtener_sesion_uc,
    get_registrar_asistencia_sesion_uc,
)
from mis_eventos.infrastructure.api.dependencies.usuario_deps import (
    get_cambio_rol_usuario_uc,
    get_inactivar_usuario_uc,
    get_listar_usuarios_uc,
)

__all__ = [
    # Common
    "get_db",
    "get_cache",
    "get_current_user",
    "get_current_admin",
    "get_current_organizador",
    "get_pagination",
    "get_nombre_evento_busqueda",
    "oauth2_scheme",
    # Auth
    "get_registrar_usuario_uc",
    "get_autenticar_usuario_uc",
    # Eventos
    "get_listar_eventos_uc",
    "get_listar_eventos_usuario_uc",
    "get_eliminar_evento_uc",
    "get_finalizar_evento_uc",
    "get_cancelar_evento_uc",
    "get_publicar_evento_uc",
    "get_crear_evento_uc",
    "get_obtener_evento_uc",
    "get_actualizar_evento_uc",
    # Registros
    "get_registrar_usuario_evento_uc",
    "get_cancelar_registro_uc",
    "get_listar_mis_eventos_uc",
    # Sesiones
    "get_crear_sesion_uc",
    "get_listar_sesiones_uc",
    "get_obtener_sesion_uc",
    "get_eliminar_sesion_uc",
    "get_registrar_asistencia_sesion_uc",
    "get_cancelar_asistencia_sesion_uc",
    # Usuarios (admin)
    "get_listar_usuarios_uc",
    "get_cambio_rol_usuario_uc",
    "get_inactivar_usuario_uc",
]
