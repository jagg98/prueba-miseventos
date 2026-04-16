"""
main.py — Punto de entrada del servidor.

Para correr el backend:
  poetry run uvicorn mis_eventos.main:app --reload --port 8000

El flag --reload recarga automáticamente cuando guardás un archivo.
La app se crea con la función factory create_app(), que inicializa
el Container de inyección de dependencias.
"""

from mis_eventos.infrastructure.api.app import create_app

app = create_app()
