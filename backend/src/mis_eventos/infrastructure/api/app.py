"""
Punto de entrada de la aplicación FastAPI.

Aquí se configura:
  - El Container de inyección de dependencias
  - CORS (para que el frontend pueda hablar con el backend)
  - Manejo global de excepciones de dominio -> respuestas HTTP
  - Documentación Swagger en /docs
"""

from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from mis_eventos.domain.exceptions.auth_exceptions import (
    CredencialesInvalidasException,
    PermisoInsuficienteException,
)
from mis_eventos.domain.exceptions.domain_exceptions import DomainException
from mis_eventos.domain.exceptions.evento_exceptions import (
    ActualizacionEventoSesionesIncompatiblesException,
    CapacidadEventoInvalidaException,
    DuracionEventoInsuficienteException,
    EventoCanceladoFinalizadoException,
    EventoLlenoException,
    EventoNoEditableException,
    EventoNoEncontradoException,
    EventoTieneRegistrosException,
    EventoTieneSesionesException,
    FechasEventoInvalidasException,
    NombreDeEventoDuplicadoException,
    TransicionEstadoInvalidaException,
)
from mis_eventos.domain.exceptions.registro_exceptions import (
    RegistroNoEncontradoException,
    UsuarioNoInscritoEnEventoException,
    UsuarioYaRegistradoException,
)
from mis_eventos.domain.exceptions.sesion_exceptions import (
    CapacidadSesionExcedeEventoException,
    CapacidadSesionInvalidaException,
    FechasSesionInvalidasException,
    RegistroSesionNoEncontradoException,
    SesionFueraDeRangoEventoException,
    SesionLlenaException,
    SesionNoEncontradaException,
    SesionSolapadaException,
    UsuarioYaRegistradoEnSesionException,
)
from mis_eventos.domain.exceptions.usuario_exceptions import (
    EmailDuplicadoException,
    UsuarioNoEncontradoException,
    YaRegistradoException,
)
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.infrastructure.api.routers.auth_router import router as auth_router
from mis_eventos.infrastructure.api.routers.eventos_router import router as eventos_router
from mis_eventos.infrastructure.api.routers.registros_router import router as registros_router
from mis_eventos.infrastructure.api.routers.sesiones_router import router as sesiones_router
from mis_eventos.infrastructure.api.routers.usuarios_router import router as usuarios_router
from mis_eventos.infrastructure.container import Container
from mis_eventos.infrastructure.logging import get_logger, setup_logging

logger = get_logger("api")


def create_app() -> FastAPI:
    """
    Factory de la aplicación FastAPI.
    """
    container = Container()
    settings = container.config()

    Evento.configure_duracion_minima(
        timedelta(hours=settings.evento_duracion_minima_horas)
    )

    setup_logging(settings)
    logger.info(f"Inicializando {settings.app_name} v{settings.app_version}")

    @asynccontextmanager
    async def lifespan(app: FastAPI):  # type: ignore[no-untyped-def]
        """Lifecycle events: startup y shutdown."""
        logger.info("Aplicación iniciada correctamente")
        db = container.db()
        if db.check_connection():
            logger.info("Conexión a base de datos verificada")
        else:
            logger.warning("No se pudo verificar conexión a base de datos")
        yield
        logger.info("Cerrando aplicación...")
        db.dispose()

    app = FastAPI(
        title=settings.app_name,
        description="API para gestión de eventos — Clean Architecture con FastAPI",
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.container = container  # type: ignore[attr-defined]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    _register_exception_handlers(app)

    app.include_router(auth_router)
    app.include_router(eventos_router)
    app.include_router(registros_router)
    app.include_router(sesiones_router)
    app.include_router(usuarios_router)

    logger.info(
        "Routers registrados: auth, eventos, registros, sesiones, usuarios"
    )
    logger.info(f"CORS habilitado para: {settings.cors_origins}")

    @app.get("/health", tags=["Sistema"])
    async def health_check() -> dict[str, Any]:
        """Health check endpoint para Docker y load balancers."""
        db = container.db()
        db_status = "healthy" if db.check_connection() else "unhealthy"

        return {
            "status": "ok" if db_status == "healthy" else "degraded",
            "app": settings.app_name,
            "version": settings.app_version,
            "database": db_status,
        }

    return app


EXCEPTION_STATUS_MAP: dict[type[DomainException], int] = {
    # 404 Not Found
    EventoNoEncontradoException: 404,
    UsuarioNoEncontradoException: 404,
    RegistroNoEncontradoException: 404,
    SesionNoEncontradaException: 404,
    RegistroSesionNoEncontradoException: 404,
    # 401 Unauthorized
    CredencialesInvalidasException: 401,
    # 403 Forbidden
    PermisoInsuficienteException: 403,
    UsuarioNoInscritoEnEventoException: 403,
    # 409 Conflict
    EventoLlenoException: 409,
    SesionLlenaException: 409,
    YaRegistradoException: 409,
    UsuarioYaRegistradoException: 409,
    UsuarioYaRegistradoEnSesionException: 409,
    SesionSolapadaException: 409,
    EventoCanceladoFinalizadoException: 409,
    EventoNoEditableException: 409,
    ActualizacionEventoSesionesIncompatiblesException: 409,
    EventoTieneSesionesException: 409,
    EventoTieneRegistrosException: 409,
    # 400 Bad Request
    EmailDuplicadoException: 400,
    NombreDeEventoDuplicadoException: 400,
    TransicionEstadoInvalidaException: 400,
    FechasEventoInvalidasException: 400,
    DuracionEventoInsuficienteException: 400,
    FechasSesionInvalidasException: 400,
    SesionFueraDeRangoEventoException: 400,
    CapacidadEventoInvalidaException: 400,
    CapacidadSesionInvalidaException: 400,
    CapacidadSesionExcedeEventoException: 400,
}


def _format_validation_error(error: dict) -> str:
    """
    Transforma un error de validación de Pydantic en un mensaje amigable.
    """
    field = error["loc"][-1] if error["loc"] else "desconocido"
    msg = error["msg"]

    translations = {
        "field required": f"El campo '{field}' es requerido",
        "missing": f"El campo '{field}' es requerido",
        "value is not a valid email address": f"El campo '{field}' debe ser un email válido",
        "string_too_short": f"El campo '{field}' es muy corto",
        "string_too_long": f"El campo '{field}' es muy largo",
        "value is not a valid integer": f"El campo '{field}' debe ser un número entero",
        "value is not a valid datetime": f"El campo '{field}' debe ser una fecha válida",
        "value is not a valid dict": f"El campo '{field}' debe ser un objeto JSON",
        "value is not a valid list": f"El campo '{field}' debe ser una lista",
    }

    for key, translation in translations.items():
        if key in msg.lower():
            return translation

    return f"Error en '{field}': {msg}"


def _register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """
        Maneja errores de validación de Pydantic con mensajes amigables.
        """
        errors = exc.errors()
        formatted_errors = [_format_validation_error(err) for err in errors]

        if len(formatted_errors) == 1:
            detail = formatted_errors[0]
        else:
            detail = "Por favor corrige los siguientes errores: " + "; ".join(
                formatted_errors
            )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": detail,
                "errors": formatted_errors,
            },
        )

    @app.exception_handler(DomainException)
    async def domain_exception_handler(
        _request: Request, exc: DomainException
    ) -> JSONResponse:
        status_code = EXCEPTION_STATUS_MAP.get(type(exc), 400)
        return JSONResponse(
            status_code=status_code,
            content={"detail": exc.message},
        )
