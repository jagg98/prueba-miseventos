"""
Container de Inyección de Dependencias.

Aquí se declara TODA la cadena de dependencias del proyecto.

El Container provee los servicios STATELESS (que no dependen
del request): config, DB, password hashing, JWT.

Los use cases se ensamblan en dependencies.py porque necesitan
la sesión de DB que es per-request en FastAPI.
"""

from dependency_injector import containers, providers

from mis_eventos.infrastructure.auth.jwt_service import JWTAuthService
from mis_eventos.infrastructure.auth.password_service import BcryptPasswordService
from mis_eventos.infrastructure.config import Settings
from mis_eventos.infrastructure.database.session import Database
from mis_eventos.infrastructure.cache import CacheService


class Container(containers.DeclarativeContainer):

    # ── Configuración ───────────────────────────────────
    config = providers.Singleton(Settings)

    # ── Base de datos ───────────────────────────────────
    db = providers.Singleton(
        Database,
        db_url=config.provided.database_url,
        echo=config.provided.db_echo,
        pool_size=config.provided.db_pool_size,
        max_overflow=config.provided.db_max_overflow,
    )

    # ── Cache (Redis) ───────────────────────────────────
    cache = providers.Singleton(
        CacheService,
        redis_url=config.provided.redis_url,
        ttl=config.provided.cache_ttl,
    )

    # ── Servicios de Auth ───────────────────────────────
    password_service = providers.Singleton(BcryptPasswordService)

    auth_token_service = providers.Singleton(
        JWTAuthService,
        secret_key=config.provided.secret_key,
        algorithm=config.provided.algorithm,
        expire_minutes=config.provided.access_token_expire_minutes,
    )
