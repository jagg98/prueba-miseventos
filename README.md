# Mis Eventos prueba

Prueba técnica full stack: una plataforma para gestionar eventos, sesiones e inscripciones.

El backend está hecho con **FastAPI** (Python), el frontend con **React + TypeScript + Vite**, y la base de datos es **PostgreSQL**. Cada servicio se puede correr de forma independiente en desarrollo, y con **Docker Compose** se levanta todo junto para un despliegue integrado.


| Servicio      | Tecnología                      | README                                     |
| ------------- | ------------------------------- | ------------------------------------------ |
| Backend       | FastAPI + SQLAlchemy + Alembic  | `[backend/README.md](backend/README.md)`   |
| Frontend      | React 19 + Vite + Zustand + Zod | `[frontend/README.md](frontend/README.md)` |
| Base de datos | PostgreSQL 16                   | Se configura vía Docker Compose            |


---

## Correr cada servicio por separado

Cada servicio tiene su propio README con instrucciones completas. Acá un resumen rápido:

### Backend (sin Docker)

```bash
cd backend
poetry install
cp .env.example .env       # editar con tus datos de PostgreSQL local
poetry run alembic upgrade head
poetry run uvicorn mis_eventos.main:app --reload --port 8000
```

Swagger queda en `http://localhost:8000/docs`.

### Frontend (sin Docker)

```bash
cd frontend
npm install
cp .env.example .env       # verificar que VITE_API_URL apunte al backend
npm run dev
```

La app queda en `http://localhost:5173`.

---

## Despliegue completo con Docker Compose

Para levantar los tres servicios (base de datos, API y SPA).

### Requisitos

- Docker instalado
- Docker Compose v2 (comando `docker compose` con espacio)

### Paso a paso

**1) Crear el archivo de variables:**

```bash
cp .env.docker.example .env
```

**2) Editar `.env`** — lo mínimo que deberías cambiar:


| Variable            | Qué es                          | Ejemplo                      |
| ------------------- | ------------------------------- | ---------------------------- |
| `SECRET_KEY`        | Clave para firmar los JWT       | Una cadena larga y aleatoria |
| `POSTGRES_PASSWORD` | Contraseña de la base de datos  | `mi_clave_segura`            |
| `ADMIN_EMAIL`       | Email del usuario admin inicial | `admin@miseventos.com`       |
| `ADMIN_PASSWORD`    | Contraseña del admin inicial    | `Admin123!`                  |


Dejar `RUN_MIGRATIONS=true` y `CREATE_ADMIN_ON_STARTUP=true` para el primer arranque (así se crean las tablas y el usuario admin automáticamente).

**3) Levantar todo:**

```bash
docker compose up -d --build
```

Para ver el progreso del backend:

```bash
docker compose logs -f backend
```

**4) Abrir la app:**


| Servicio       | URL por defecto              |
| -------------- | ---------------------------- |
| Frontend (SPA) | `http://localhost:8080`      |
| Backend (API)  | `http://localhost:8000`      |
| Swagger        | `http://localhost:8000/docs` |


### Variables que suelen confundir

- `**VITE_API_URL`**: la URL del backend **tal como la ve el navegador** (por ejemplo `http://localhost:8000`). No sirve poner nombres internos de Docker como `http://backend:8000` porque el navegador no los resuelve. Si la cambiás, tenés que reconstruir el front con `--build`.
- `**CORS_ORIGINS`**: tiene que incluir el origen del frontend. Si la SPA corre en `http://localhost:8080`, ese valor tiene que estar en la lista.
- `**FRONTEND_PORT` / `BACKEND_PORT**`: los puertos que se exponen en tu máquina. Por defecto son `8080` y `8000`.

### Reiniciar desde cero

Si necesitás una base de datos limpia y que se vuelva a crear el admin:

```bash
docker compose down -v && docker compose up -d --build
```

### PostgreSQL

- **Entre contenedores:** el backend se conecta al servicio `db` por nombre (no `localhost`).
- **Desde tu máquina** (para conectarte con DBeaver, pgAdmin, etc.): usás `localhost` y el puerto `POSTGRES_PORT` del `.env`.
- Los datos persisten en el volumen `postgres_data`. Solo se borran si bajás los servicios con `docker compose down -v`.

---

## Estructura del proyecto

```
mis-eventos-prueba/
├── docker-compose.yml          # Orquesta los 3 servicios
├── .env.docker.example         # Plantilla de variables para Docker
├── backend/
│   ├── Dockerfile              # Imagen multi-stage (Python + uvicorn)
│   ├── pyproject.toml          # Dependencias (Poetry)
│   ├── alembic/                # Migraciones de base de datos
│   └── src/mis_eventos/        # Código fuente del API
├── frontend/
│   ├── Dockerfile              # Imagen multi-stage (Node build + nginx)
│   ├── nginx.conf              # Configuración del servidor web para SPA
│   └── src/                    # Código fuente de la app React
└── contexto.md / contexto-frontend.md  # Documentación técnica de referencia
```

