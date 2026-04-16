# Mis Eventos — Backend

API REST para gestión de eventos, construida con **FastAPI** siguiendo **Clean Architecture**.

Este backend de prueba técnica. Puede correrse de forma independiente (sin el frontend) y tiene su propia documentación interactiva en Swagger.

---

## Stack

- **Python 3.12** + **FastAPI** + **Uvicorn**
- **SQLAlchemy 2** + **Alembic** (migraciones)
- **PostgreSQL 16** (SQLite en tests)
- **JWT** (`python-jose`) + **bcrypt** (`passlib`)
- **Pydantic Settings** para configuración
- **dependency-injector** para inyección de dependencias
- **Poetry** para gestión de paquetes

---

## Setup local

Necesitás **Python 3.12+**, **Poetry** y una instancia de **PostgreSQL** corriendo (o SQLite si solo querés tests).

```bash
cd backend
poetry install
cp .env.example .env
```

Editá `.env` con tu `DATABASE_URL` apuntando a tu PostgreSQL local.

### Migraciones

```bash
poetry run alembic upgrade head
```

### Levantar el servidor sin logica de startup ni creacion de admin, ver mas adelante.

```bash
poetry run uvicorn mis_eventos.main:app --reload --port 8000
```

Una vez arriba:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **Healthcheck:** `http://localhost:8000/health`

La documentación completa de endpoints, request/response y autenticación está en Swagger. No la replico acá para evitar que se desactualice.

---

## Arquitectura

El proyecto sigue **Clean Architecture** con tres capas. Las dependencias siempre van hacia adentro: infraestructura depende de aplicación, aplicación depende de dominio, dominio no depende de nada externo.

```
src/mis_eventos/
├── domain/                         # Capa de dominio (centro)
│   ├── entities/                   # Entidades puras con reglas de negocio
│   │   ├── usuario_entity.py
│   │   ├── evento_entity.py        # Validaciones de registro, capacidad
│   │   ├── sesion_entity.py        # Validaciones de solapamiento, horarios
│   │   ├── registro_entity.py
│   │   └── asistencia_sesion_entity.py
│   ├── value_objects/              # Enums y tipos de valor
│   │   ├── rol_usuario.py          # ASISTENTE, ORGANIZADOR, ADMIN
│   │   └── estado_evento.py        # BORRADOR → PUBLICADO → FINALIZADO
│   ├── repositories/               # Interfaces ABC (contratos)
│   ├── services/                   # Contratos de servicios de dominio
│   ├── exceptions/                 # Excepciones tipadas por módulo
│   └── datetime_utils.py           # Comparación segura naive/aware
│
├── application/                    # Capa de aplicación (casos de uso)
│   ├── dtos/                       # Objetos de entrada/salida
│   │   └── pagination_dtos.py      # PaginatedOutputDTO genérico
│   └── use_cases/
│       ├── usuarios/               # Registrar, autenticar, listar, roles, inactivar
│       ├── eventos/                # CRUD + finalizar + listar por usuario
│       ├── sesiones/               # CRUD + asistencia
│       └── registros/              # Inscripción/cancelación a eventos
│
├── infrastructure/                 # Capa externa (frameworks, DB, API)
│   ├── config.py                   # Settings con Pydantic
│   ├── container.py                # Contenedor DI (singletons stateless)
│   ├── logging.py                  # Configuración de logging
│   ├── auth/                       # Implementación JWT + bcrypt
│   ├── database/
│   │   ├── session.py              # Engine y sesión SQLAlchemy
│   │   ├── models/                 # Modelos SQLAlchemy (5 tablas)
│   │   └── repositories/           # Implementaciones PostgreSQL
│   └── api/
│       ├── app.py                  # Factory create_app()
│       ├── routers/                # 5 routers (auth, eventos, registros, sesiones, usuarios)
│       ├── schemas/                # Pydantic request/response
│       └── dependencies/           # Factories per-request, guards de auth, paginación
│
├── scripts/
│   ├── startup.py                  # Arranque Docker: espera DB, migra, crea admin, inicia server
│   └── create_admin.py             # Creación idempotente del admin inicial
│
└── main.py                         # Punto de entrada: create_app()
```

### Patrones principales

- **Factory `create_app()`** para configuración flexible y testing.
- **Inyección de dependencias** con `dependency-injector`: servicios stateless como singletons, repositorios y use cases instanciados per-request.
- **Guards de autenticación**: `get_current_user`, `get_current_admin`, `get_current_organizador` como dependencias de FastAPI.
- **Exception handlers**: las excepciones de dominio se mapean a HTTP status codes en la capa de infraestructura.
- **Paginación genérica**: `PaginatedOutputDTO[T]` reutilizable en cualquier listado.

---

## Variables de entorno

Referencia en `backend/.env.example`. Las más relevantes:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mis_eventos-db
SECRET_KEY=clave-segura-para-jwt
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

ADMIN_EMAIL=admin@miseventos.com
ADMIN_PASSWORD=cambiar-en-produccion
ADMIN_NOMBRE=Administrador

DEBUG=true
CORS_ORIGINS=["http://localhost:5173"]
EVENTO_DURACION_MINIMA_HORAS=2
```

Para Docker hay variables adicionales (`RUN_MIGRATIONS`, `CREATE_ADMIN_ON_STARTUP`, etc.) documentadas en el [README raíz](../README.md).

---

## Migraciones (Alembic)

```bash
# Aplicar todas las pendientes
poetry run alembic upgrade head

# Ver estado actual
poetry run alembic current

# Ver historial
poetry run alembic history

# Crear nueva migración (autogenerada desde modelos)
poetry run alembic revision --autogenerate -m "descripcion_del_cambio"

# Revertir la última
poetry run alembic downgrade -1
```

Si agregás un modelo nuevo, asegurate de importarlo en `infrastructure/database/models/__init__.py` para que Alembic lo detecte.

---

## Tests

El enfoque de testing prioriza **casos de uso** con mocks: cubren reglas de negocio sin necesidad de base de datos. La integración mínima valida el flujo real de auth con `TestClient` + SQLite.

```bash
# Suite completa
poetry run pytest -v

# Solo unitarios (casos de uso)
poetry run pytest tests/unit/application/ -v

# Solo integración (auth endpoints)
poetry run pytest tests/integration/ -v

# Cobertura
poetry run pytest --cov=src/mis_eventos --cov-report=term-missing
```

---

## Calidad de código

```bash
poetry run ruff check src/ tests/
poetry run ruff format src/ tests/
poetry run mypy src/
```

---

## Script de arranque automático (Docker)

Cuando el backend corre en Docker, el entrypoint ejecuta `mis_eventos.scripts.startup`, que:

1. Espera a que PostgreSQL esté disponible (hasta 30 reintentos).
2. Corre `alembic upgrade head` si `RUN_MIGRATIONS=true`.
3. Crea el usuario admin si `CREATE_ADMIN_ON_STARTUP=true` (idempotente).
4. Inicia Uvicorn en `0.0.0.0:8000`.

Esto también se puede correr manual:

```bash
poetry run python -m mis_eventos.scripts.startup
poetry run python -m mis_eventos.scripts.create_admin
```
