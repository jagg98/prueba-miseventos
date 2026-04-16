# Mis Eventos — prueba técnica

Este repo es un monorepo **full stack**: API en FastAPI (`backend/`), interfaz en React con Vite (`frontend/`) y PostgreSQL. Para levantar todo junto sin instalar Python ni Node en la máquina se usa **Docker Compose** en la raíz.

Si querés profundizar en cómo está armado el backend (Alembic, tests, Poetry) o el front (scripts npm, estructura de carpetas), está el detalle en [`backend/README.md`](backend/README.md) y [`frontend/README.md`](frontend/README.md). Acá solo dejo lo necesario para **configurar variables, arrancar contenedores y entender qué servicio escucha dónde**.

---

## Requisitos

Docker instalado y **Docker Compose v2** (el comando suele ser `docker compose` con espacio). El resto (imágenes, dependencias de build) lo resuelve el propio compose al hacer build.

---

## Primer arranque

En la raíz del proyecto (donde está `docker-compose.yml`):

1. Copiá la plantilla de variables:  
   `cp .env.docker.example .env`
2. Editá `.env` y poné al menos secretos creíbles en `SECRET_KEY`, `POSTGRES_PASSWORD` y `ADMIN_PASSWORD` (y lo demás que quieras ajustar: correos, nombres de base, puertos).
3. Conviene que en el primer arranque vengan `RUN_MIGRATIONS=true` y `CREATE_ADMIN_ON_STARTUP=true`: así el backend aplica migraciones y crea el usuario admin con `ADMIN_EMAIL` / `ADMIN_PASSWORD` sin pasos manuales en base de datos.
4. Levantá el stack:  
   `docker compose up -d --build`  
   La primera vez tarda un poco porque construye imágenes y baja capas base.

Para ver que el API terminó de arrancar (migraciones, seed de admin, servidor escuchando):

```bash
docker compose logs -f backend
```

### Ubicación de servicios

| Qué | Dónde (valores por defecto; si cambiaste puertos en `.env`, usá esos) |
|-----|------------------------------------------------------------------------|
| SPA | `http://localhost:8080` — lo publica el contenedor del front; el puerto del host es `FRONTEND_PORT` |
| API | `http://localhost:8000` — `BACKEND_PORT` |
| Swagger | `http://localhost:8000/docs` |
| Postgres desde tu PC | `localhost` y el puerto `POSTGRES_USER` / `POSTGRES_DB` vienen del `.env` |

Si el front corre en Docker en un puerto distinto (por ejemplo 8080), ese origen tiene que estar permitido en `CORS_ORIGINS`; si no, el navegador bloquea las llamadas al API aunque el backend esté bien.

---

## PostgreSQL en este setup

El servicio se llama `db` en el compose. **Entre contenedores**, el backend se conecta usando ese nombre como host (no `localhost`: dentro del contenedor del API, `localhost` sería él mismo). Desde **tu máquina** (DBeaver, `psql`, etc.) usás `localhost` y `POSTGRES_PORT`.

Los datos persisten en el volumen `postgres_data`. Si bajás los servicios con `docker compose down -v`, ese volumen se borra y la próxima vez tenés base vacía otra vez (útil para empezar de cero).

---

## Volver a cero: borrar datos y que se recree el admin

Si necesitás una base limpia y que el script vuelva a crear el admin con lo que tengas en `.env`:

1. Confirmá `RUN_MIGRATIONS=true` y `CREATE_ADMIN_ON_STARTUP=true`.
2. `docker compose down -v` (el `-v` es lo que borra el volumen de Postgres).
3. `docker compose up -d --build` y revisá los logs del backend.

En una sola línea, con el `.env` ya listo:

```bash
docker compose down -v && docker compose up -d --build
```

Si movés el proyecto a otra carpeta, Compose puede crear otro volumen (el nombre del proyecto suele salir del nombre del directorio). Lo importante: en la carpeta vieja podés hacer `docker compose down -v` para no dejar volúmenes colgados.

---

## Variables que más suelen confundir (archivo `.env` en la raíz)

La referencia completa está en [`.env.docker.example`](.env.docker.example). En la práctica:

- **`VITE_API_URL`** — Se usa **al construir** el frontend. Tiene que ser la URL del API **tal como la ve el navegador** (por ejemplo `http://localhost:8000`). No sirve poner el nombre del servicio Docker `backend` acá: el navegador no lo resuelve. Si cambiás esta URL, hay que **reconstruir** la imagen del front (`docker compose build frontend` o `up --build`).
- **`FRONTEND_PORT` / `BACKEND_PORT`** — Puertos en tu máquina. Tiene que cuadrar con lo que pongas en `VITE_API_URL` y con `CORS_ORIGINS` para el origen de la SPA.
- **`POSTGRES_*`** — Usuario, clave, nombre de base y puerto publicado; el compose las pasa al contenedor de Postgres y el backend arma la URL interna hacia el host `db`.

Detalle de JWT, migraciones y Alembic: [`backend/README.md`](backend/README.md).

---

## Archivos que definen el despliegue

| Archivo | Para qué sirve |
|---------|----------------|
| [`docker-compose.yml`](docker-compose.yml) | Servicios `db`, `backend`, `frontend`, red y volumen de datos |
| [`docker-compose.override.yml`](docker-compose.override.yml) | Si existe, Compose lo mezcla solo (suele usarse para cosas de desarrollo local). Si no querés cargarlo: `docker compose -f docker-compose.yml up -d` |
| [`.env.docker.example`](.env.docker.example) | Plantilla; se copia a `.env` y se edita |
| [`backend/Dockerfile`](backend/Dockerfile) / [`frontend/Dockerfile`](frontend/Dockerfile) | Imágenes multi-stage del API y del front (nginx sirve el build de Vite) |
| [`frontend/nginx.conf`](frontend/nginx.conf) | Reglas del servidor web para la SPA |

---

## Documentación adicional

- [`contexto-frontend.md`](contexto-frontend.md) — Contrato con el API, capas de UI, despliegue del front con Docker.
- [`avances.md`](avances.md) — Bitácora de decisiones y procedimientos del proyecto.
- [`notas.md`](notas.md) — Notas de producto / plan.
