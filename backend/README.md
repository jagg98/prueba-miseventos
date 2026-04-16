# Mis Eventos - Backend

Backend de una **prueba tecnica** construido con FastAPI.
Este README esta enfocado en operacion del servicio (setup, ejecucion, migraciones, variables y testing),


## Objetivo de este backend

- Exponer una API REST documentada.
- Soportar ejecucion local y en contenedor.
- Gestionar esquema de base de datos con Alembic.
- Facilitar arranque automatizado con scripts de startup.

## Stack tecnologico

- **Lenguaje:** Python 3.12
- **Framework API:** FastAPI + Uvicorn
- **Persistencia:** SQLAlchemy 2.x + Alembic
- **Base de datos:** PostgreSQL 16 (SQLite en ciertos tests)
- **Autenticacion:** JWT (`python-jose`) + bcrypt (`passlib`)
- **Configuracion:** Pydantic Settings
- **DI:** `dependency-injector`
- **Gestion de dependencias:** Poetry

## Arquitectura de software

Este backend fue desarrollado con enfoque de **arquitectura de software Clean Architecture / Hexagonal**,
organizando responsabilidades por capas (`domain`, `application`, `infrastructure`) para mantener separacion
de responsabilidades, bajo acoplamiento y facilidad de evolucion.

## Estructura principal

```text
backend/
├── src/mis_eventos/
│   ├── main.py
│   ├── infrastructure/
│   │   ├── api/
│   │   ├── database/
│   │   ├── config.py
│   │   └── container.py
│   └── scripts/
│       ├── startup.py
│       └── create_admin.py
├── alembic/
│   └── versions/
├── alembic.ini
├── pyproject.toml
├── .env.example
└── Dockerfile
```

## Prerrequisitos

- Python 3.12+
- Poetry
- PostgreSQL local **o** Docker Compose desde la raiz del proyecto

## Setup local (backend solo)

Desde `backend/`:

```bash
poetry install
cp .env.example .env
```

Luego edita `.env` con tus valores.

## Ejecutar backend en desarrollo

Desde `backend/`:

```bash
poetry run uvicorn mis_eventos.main:app --reload --port 8000
```

Servicios de documentacion:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Healthcheck: `http://localhost:8000/health`

## Ejecutar backend en modo "startup automatizado"

El proyecto incluye scripts para automatizar arranque:

- `mis_eventos.scripts.startup`: espera DB, corre migraciones (si aplica), crea admin (si aplica) e inicia servidor.
- `mis_eventos.scripts.create_admin`: crea el admin inicial de forma idempotente.

Ejecucion manual:

```bash
# Desde backend/
poetry run python -m mis_eventos.scripts.startup
poetry run python -m mis_eventos.scripts.create_admin
```

## Migraciones Alembic

### Aplicar migraciones pendientes

```bash
# Desde backend/
poetry run alembic upgrade head
```

### Crear una nueva migracion

```bash
# Desde backend/
poetry run alembic revision --autogenerate -m "descripcion_del_cambio"
```

### Crear una migracion vacia/manual

```bash
poetry run alembic revision -m "descripcion_manual"
```

### Ver historial y version actual

```bash
poetry run alembic history
poetry run alembic current
```

### Revertir una migracion

```bash
poetry run alembic downgrade -1
```

### Buenas practicas para actualizar migraciones

- No editar migraciones ya aplicadas en ambientes compartidos.
- Si te equivocas, crea una migracion nueva que corrija el cambio.
- Si agregas un modelo nuevo, asegurate de que sea importado en `infrastructure/database/models/__init__.py` para que Alembic lo detecte en `--autogenerate`.

## Estado actual de migraciones de este proyecto

En `alembic/versions/` hay, entre otras, estas revisiones:

- `d35e21828d35_initial_schema`
- `bf4a2e9c1a10_add_capacidad_actual_eventos_y_sesiones`
- `57e02acbe56b_add_asistencias_sesiones`

Si estas en cero, normalmente basta con:

```bash
poetry run alembic upgrade head
```

## Variables de entorno importantes

Referencia base: `backend/.env.example`.

### Configuracion general

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mis_eventos-db
DEBUG=true
APP_NAME=Mis Eventos API
APP_VERSION=0.1.0
CORS_ORIGINS=["http://localhost:5173"]
```

### Seguridad / autenticacion

```env
SECRET_KEY=cambiar-por-una-clave-segura-en-produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### Variables relacionadas con reglas del dominio

```env
# Duracion minima configurable para eventos (en horas)
EVENTO_DURACION_MINIMA_HORAS=2
```

### Seed y automatizacion de arranque

```env
ADMIN_EMAIL=admin@miseventos.com
ADMIN_PASSWORD=cambiar-en-produccion
ADMIN_NOMBRE=Administrador

RUN_MIGRATIONS=false
CREATE_ADMIN_ON_STARTUP=false
```

## Modos de ejecucion: desarrollo vs produccion

Se controlan principalmente por variables de entorno:

- **Desarrollo (local):**
  - `DEBUG=true`
  - `LOG_FORMAT=pretty`
  - `RUN_MIGRATIONS=false` (o `true` si quieres automatizar local)
- **Produccion:**
  - `DEBUG=false`
  - `LOG_FORMAT=json` (recomendado)
  - `RUN_MIGRATIONS=false` (recomendado: migrar por pipeline)
  - `CREATE_ADMIN_ON_STARTUP=false`
  - `SECRET_KEY` robusta y privada

## Probar backend (sin frontend)

Alcance tecnico actual del testing en `backend/tests`:

- Cobertura principal en **casos de uso** (capa `application`), especialmente flujos criticos.
- Pruebas de **auth** (unitarias y endpoints de integracion).
- Validacion de procesos importantes como registro/autenticacion, manejo de eventos/sesiones y reglas clave.
- Enfoque orientado a backend: no incluye pruebas E2E con frontend.

Resumen rapido:

| Objetivo tecnico | Carpeta/Archivo | Comando |
|---|---|---|
| Ejecutar toda la suite backend | `tests/` | `poetry run pytest -v` |
| Validar casos de uso | `tests/unit/application/` | `poetry run pytest tests/unit/application/ -v` |
| Validar autenticacion | `tests/unit/application/test_autenticar_usuario.py` y `tests/integration/test_auth_endpoints.py` | `poetry run pytest tests/unit/application/test_autenticar_usuario.py tests/integration/test_auth_endpoints.py -v` |
| Validar integracion API | `tests/integration/` | `poetry run pytest tests/integration/ -v` |
| Medir cobertura | `src/mis_eventos` | `poetry run pytest --cov=src/mis_eventos --cov-report=term-missing` |

Desde `backend/`:

```bash
# Suite completa
poetry run pytest -v

# Solo unitarios
poetry run pytest tests/unit/ -v

# Solo integracion
poetry run pytest tests/integration/ -v

# Solo auth (unit + integracion)
poetry run pytest tests/unit/application/test_autenticar_usuario.py tests/integration/test_auth_endpoints.py -v

# Solo casos de uso (application)
poetry run pytest tests/unit/application/ -v

# Cobertura
poetry run pytest --cov=src/mis_eventos --cov-report=term-missing
```

## Calidad de codigo

Desde `backend/`:

```bash
poetry run ruff check src/ tests/
poetry run ruff format src/ tests/
poetry run mypy src/
```

## Dockerfile (nota importante)

El backend incluye `Dockerfile` (multi-stage) y puede ejecutarse en contenedor,
pero para la prueba **no es obligatorio** usar Docker para validar el backend.
Si quieres correr en contenedor, la orquestacion principal esta en `docker-compose.yml`
en la raiz del proyecto.

## Flujo recomendado para trabajar rapido

```bash
# 1) Entrar al backend
cd backend

# 2) Instalar deps
poetry install

# 3) Configurar entorno
cp .env.example .env

# 4) Migrar DB
poetry run alembic upgrade head

# 5) Levantar API
poetry run uvicorn mis_eventos.main:app --reload --port 8000

# 6) Ejecutar tests
poetry run pytest -v
```
