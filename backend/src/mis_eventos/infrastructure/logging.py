"""
Sistema de logging centralizado para Mis Eventos.

Configura logging estructurado con diferentes niveles según el entorno.
En desarrollo usa formato legible; en producción puede usar JSON.
"""

from __future__ import annotations

import logging
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mis_eventos.infrastructure.config import Settings


class ColoredFormatter(logging.Formatter):
    """Formatter con colores para desarrollo (solo en terminales que lo soporten)."""

    COLORS = {
        "DEBUG": "\033[36m",  # Cyan
        "INFO": "\033[32m",  # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",  # Red
        "CRITICAL": "\033[41m",  # Red background
    }
    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelname, "")
        record.levelname = f"{color}{record.levelname}{self.RESET}"
        return super().format(record)


def setup_logging(settings: Settings) -> logging.Logger:
    """
    Configura el sistema de logging según el entorno.

    Args:
        settings: Configuración de la aplicación

    Returns:
        Logger principal de la aplicación
    """
    log_level = logging.DEBUG if settings.debug else logging.INFO
    log_format = settings.log_format

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    if settings.debug and log_format == "pretty":
        formatter = ColoredFormatter(
            fmt="%(asctime)s │ %(levelname)-8s │ %(name)-25s │ %(message)s",
            datefmt="%H:%M:%S",
        )
    else:
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if settings.db_echo else logging.WARNING
    )

    logger = logging.getLogger("mis_eventos")
    logger.setLevel(log_level)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Obtiene un logger con el prefijo de la aplicación.

    Args:
        name: Nombre del módulo (ej: "database", "auth", "api")

    Returns:
        Logger configurado

    Uso:
        logger = get_logger("database")
        logger.info("Conexión establecida")
    """
    return logging.getLogger(f"mis_eventos.{name}")
