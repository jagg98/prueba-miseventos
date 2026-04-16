"""
Cache con Redis para respuestas de endpoints de lectura.

Usa redis-py como cliente. Los valores se serializan con pickle
y se almacenan con TTL automático en Redis.
Soporta namespaces para invalidación selectiva (ej: limpiar solo "eventos").
"""

import hashlib
import json
import pickle
from typing import Any

import redis

from mis_eventos.infrastructure.logging import get_logger

logger = get_logger("cache")


class CacheService:
    """Servicio de cache con Redis, TTL y namespaces."""

    NAMESPACES = ("eventos", "eventos_mis", "eventos_inscritos", "evento_detalle")

    def __init__(self, redis_url: str = "redis://localhost:6379/0", ttl: int = 300) -> None:
        self._ttl = ttl
        self._redis: redis.Redis = redis.from_url(  # type: ignore[type-arg]
            redis_url, decode_responses=False
        )
        logger.info(f"CacheService conectado a Redis: {redis_url}")

    def _build_key(self, namespace: str, **params: Any) -> str:
        """Genera clave única a partir de namespace + parámetros."""
        raw = json.dumps(params, sort_keys=True, default=str)
        digest = hashlib.sha256(raw.encode()).hexdigest()[:16]
        return f"miseventos:{namespace}:{digest}"

    def get(self, namespace: str, **params: Any) -> Any | None:
        """Obtiene un valor del cache. Retorna None si no existe o expiró."""
        key = self._build_key(namespace, **params)
        try:
            data = self._redis.get(key)
        except redis.RedisError:
            logger.warning(f"Redis GET error para key={key}")
            return None
        if data is not None:
            logger.debug(f"Cache HIT: {key}")
            return pickle.loads(data)  # noqa: S301
        return None

    def set(self, namespace: str, value: Any, **params: Any) -> None:
        """Almacena un valor en el cache con TTL."""
        key = self._build_key(namespace, **params)
        try:
            self._redis.setex(key, self._ttl, pickle.dumps(value))
        except redis.RedisError:
            logger.warning(f"Redis SET error para key={key}")
            return
        logger.debug(f"Cache SET: {key}")

    def invalidate(self, namespace: str) -> None:
        """Invalida todas las entradas de un namespace usando SCAN."""
        pattern = f"miseventos:{namespace}:*"
        count = 0
        try:
            for key in self._redis.scan_iter(match=pattern, count=100):
                self._redis.delete(key)
                count += 1
        except redis.RedisError:
            logger.warning(f"Redis INVALIDATE error para namespace={namespace}")
            return
        if count:
            logger.info(
                f"Cache INVALIDATE: namespace='{namespace}', entries={count}"
            )

    def invalidate_all_eventos(self) -> None:
        """Invalida todos los namespaces relacionados con eventos."""
        for ns in self.NAMESPACES:
            self.invalidate(ns)

    def clear(self) -> None:
        """Limpia todas las claves de miseventos del cache."""
        pattern = "miseventos:*"
        try:
            for key in self._redis.scan_iter(match=pattern, count=100):
                self._redis.delete(key)
        except redis.RedisError:
            logger.warning("Redis CLEAR error")
            return
        logger.info("Cache CLEAR: todo el cache fue limpiado")
