"""
Configuración centralizada del backend usando Pydantic Settings.

Pydantic Settings lee automáticamente las variables de entorno
y las valida con tipos. Si falta una variable obligatoria,
la app ni siquiera arranca (fail-fast).
"""

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Base de datos ───────────────────────────────────
    database_url: str = "postgresql://postgres:postgres@localhost:5432/mis_eventos"
    db_echo: bool = False  # Log de queries SQL (solo para debug)
    db_pool_size: int = 5
    db_max_overflow: int = 10

    # ── JWT / Autenticación ─────────────────────────────
    secret_key: str = "super-secret-key-cambiar-en-produccion"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # ── Admin inicial (seed) ───────────────────────────
    admin_email: str = "admin@miseventos.com"
    admin_password: str = "admin123456"
    admin_nombre: str = "Administrador"

    # ── Aplicación ──────────────────────────────────────
    app_name: str = "Mis Eventos API"
    app_version: str = "0.1.0"
    debug: bool = True
    cors_origins: list[str] = ["http://localhost:5173"]

    # ── Reglas de negocio (eventos) ─────────────────────
    # Duración mínima entre fecha_inicio y fecha_fin (entidad Evento)
    evento_duracion_minima_horas: float = Field(
        default=2.0,
        ge=0.1,
        le=168.0,
        description="Horas mínimas de duración de un evento",
    )

    # ── Cache (Redis) ───────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl: int = 300  # Tiempo de vida en segundos (5 min)

    # ── Logging ─────────────────────────────────────────
    log_level: str = "INFO"
    log_format: str = "pretty"  # "pretty" para desarrollo, "json" para producción

    # ── Docker / Startup ────────────────────────────────
    run_migrations: bool = False  # Si True, corre migraciones al iniciar
    create_admin_on_startup: bool = False  # Si True, crea admin al iniciar

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        """Parsea CORS_ORIGINS desde string JSON o lista."""
        if isinstance(v, str):
            import json

            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v


# Instancia singleton para importar desde cualquier lugar
settings = Settings()
