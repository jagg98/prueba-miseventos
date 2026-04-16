"""
Utilidades para comparar datetimes en reglas de dominio.

Evita TypeError cuando mezclan valores *naive* (sin tz) y *aware* (con tz),
por ejemplo JSON con `Z` vs columnas SQLAlchemy sin zona.
"""

from __future__ import annotations

from datetime import datetime, timezone


def comparable_pair(a: datetime, b: datetime) -> tuple[datetime, datetime]:
    """
    Devuelve dos datetimes que se pueden comparar con <, >, etc.

    - Si ambos son naive, se devuelven igual (misma convención local/implícita).
    - Si alguno es aware, ambos se normalizan a UTC aware; los naive se
      interpretan como UTC (alineado con APIs que envían ISO-8601 con Z).
    """
    if a.tzinfo is None and b.tzinfo is None:
        return a, b

    def to_utc(dt: datetime) -> datetime:
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)

    return to_utc(a), to_utc(b)


def is_before(a: datetime, b: datetime) -> bool:
    x, y = comparable_pair(a, b)
    return x < y


def is_after(a: datetime, b: datetime) -> bool:
    x, y = comparable_pair(a, b)
    return x > y


def is_on_or_after(a: datetime, b: datetime) -> bool:
    x, y = comparable_pair(a, b)
    return x >= y


def is_on_or_before(a: datetime, b: datetime) -> bool:
    x, y = comparable_pair(a, b)
    return x <= y
