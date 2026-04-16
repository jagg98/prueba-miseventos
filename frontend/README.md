# Mis Eventos — Frontend

SPA para gestión de eventos, construida con **React 19**, **TypeScript** y **Vite**.

Este frontend  de prueba técnica. Se puede correr de forma independiente (apuntando a un backend que ya esté arriba) o como parte del stack completo con Docker Compose.

---

## Stack

- **React 19** + **TypeScript**
- **Vite 8** (bundler y dev server)
- **React Router 7** (enrutamiento SPA)
- **Zustand** (estado global)
- **Axios** (HTTP)
- **Zod** (validación de datos y formularios)
- **react-hook-form** + **@hookform/resolvers** (formularios)
- **Vitest** + **Testing Library** (testing)

---

## Setup local

Necesitás **Node.js 20+** y **npm 10+**.

```bash
cd frontend
npm install
cp .env.example .env
```

Verificá que `VITE_API_URL` apunte al backend (por defecto `http://localhost:8000`).

```bash
npm run dev
```

La app queda en `http://localhost:5173`.

### Otros comandos

```bash
npm run build         # Build de producción
npm run preview       # Preview del build local
npx vitest            # Correr tests
npx vitest --coverage # Tests con cobertura
```

---

## Variable de entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `VITE_API_URL` | URL del backend (como la ve el navegador) | `http://localhost:8000` |

Vite incrusta este valor en el bundle al compilar. Si la cambiás, necesitás hacer build de nuevo.

---

## Arquitectura de componentes

La UI está organizada en **tres capas** bajo `src/components/`, de lo más genérico a lo más específico:

### 1. UI (`components/ui/`)

Componentes **atómicos y reutilizables**, sin conocimiento del negocio. Son los bloques base.

| Componente | Qué hace |
|------------|----------|
| `Button` | Botón con variantes (primary, secondary, danger), tamaños y estado de carga |
| `Input` | Campo de texto con label y error |
| `Textarea` | Área de texto con label y error |
| `Select` | Select nativo con label y error |
| `Card` | Contenedor con padding configurable |
| `Modal` | Modal con portal, título, footer y cierre con Escape |
| `Spinner` | Indicador de carga en tres tamaños |
| `ErrorMessage` | Alerta de error |
| `Pagination` | Navegación de páginas con anterior/siguiente |

En esta misma carpeta también están los **guards de ruta** (por ser infraestructura de enrutado):

| Guard | Protege |
|-------|---------|
| `ProtectedRoute` | Requiere sesión activa (JWT válido) |
| `OrganizadorRoute` | Requiere rol ORGANIZADOR o ADMIN |
| `RequireAdmin` | Requiere rol ADMIN |

### 2. Dominio (`components/domain/`)

Componentes **visuales de negocio**: saben qué es un Evento o una Sesión, pero **no llaman servicios ni hooks de datos**. Solo reciben props tipadas y renderizan.

| Componente | Qué hace |
|------------|----------|
| `EventoCard` | Tarjeta de evento con nombre, badge de estado, fechas, capacidad |
| `EventoBadge` | Badge visual del estado (BORRADOR, PUBLICADO, FINALIZADO) |
| `CapacidadBar` | Barra de progreso de ocupación (registrados / capacidad) |
| `SesionItem` | Tarjeta de sesión con ponente, sala, horarios y botones de acción |
| `EventoCreateFormFields` | Campos del formulario de creación de evento |
| `EventoEditFormFields` | Campos del formulario de edición de evento |
| `SesionFormFields` | Campos del formulario de creación de sesión |

### 3. Aplicación (`components/application/`)

Componentes que **orquestan todo**: conectan hooks, stores, servicios y componen los componentes de las otras capas. Son los "contenedores" de cada pantalla.

| Componente | Qué hace |
|------------|----------|
| `RootShell` | Wrapper raíz con banner de estado del API |
| `AppLayout` | Layout autenticado: header con navegación, logout, outlet |
| `PublicAuthLayout` | Layout para login/registro |
| `LoginForm` | Formulario de login con validación y manejo de errores |
| `RegistroForm` | Formulario de registro con validación de contraseña |
| `HomeContent` | Home con búsqueda, tres listados de eventos y paginación |
| `EventoDetalleContent` | Detalle de evento: info, sesiones, inscripción, gestión |
| `CrearEventoForm` | Formulario para crear evento nuevo |
| `EditarEventoForm` | Formulario para editar evento existente |
| `AdminUsuariosContent` | Panel admin: listar usuarios, cambiar roles, inactivar |
| `ApiStatusBanner` | Banner global cuando el API no responde, con botón de reintento |

---

## Estructura completa de carpetas

```
frontend/src/
│
├── main.tsx                         # Punto de entrada: React root + router
├── App.tsx                          # Placeholder (enrutamiento va en main)
│
├── router/
│   └── index.tsx                    # Definición de rutas (ver árbol abajo)
│
├── components/
│   ├── ui/                          # Capa 1: Atómicos (Button, Input, Modal...)
│   ├── domain/                      # Capa 2: Negocio visual (EventoCard, SesionItem...)
│   └── application/                 # Capa 3: Orquestación (HomeContent, LoginForm...)
│
├── pages/                           # Páginas (finas: importan un componente de application/)
│   ├── Home/                        # → HomeContent
│   ├── Login/                       # → PublicAuthLayout + LoginForm
│   ├── Registro/                    # → PublicAuthLayout + RegistroForm
│   ├── EventoDetalle/               # → EventoDetalleContent
│   ├── CrearEvento/                 # → CrearEventoForm
│   ├── EditarEvento/                # → EditarEventoForm
│   ├── Perfil/                      # Muestra datos del usuario autenticado
│   └── AdminUsuarios/               # → AdminUsuariosContent
│
├── hooks/                           # Custom hooks (datos y acciones)
│   ├── useAuth.ts                   # Acceso a authStore: login, register, logout
│   ├── useEventos.ts                # Listados de eventos (catálogo, organizo, inscritos)
│   ├── useEvento.ts                 # Detalle de un evento
│   ├── useMisEventosOrganizo.ts     # Eventos que organizo con refetch
│   ├── useMisInscripciones.ts       # Eventos donde estoy inscrito con refetch
│   ├── useRegistroEvento.ts         # Inscribirse / cancelar inscripción
│   ├── useSesiones.ts              # Sesiones de un evento con paginación
│   ├── useAsistenciaSesion.ts       # Registrar / cancelar asistencia a sesión
│   └── useUsuariosAdmin.ts         # Admin: listar usuarios, cambiar rol, inactivar
│
├── services/                        # Comunicación con el API (Axios)
│   ├── api.ts                       # Instancia Axios con interceptores (JWT, 401, red)
│   ├── authService.ts               # Login y registro
│   ├── eventosService.ts            # CRUD de eventos
│   ├── registrosService.ts          # Inscripciones a eventos
│   ├── sesionesService.ts           # CRUD sesiones + asistencia
│   └── usuariosService.ts           # Administración de usuarios
│
├── store/                           # Estado global (Zustand)
│   ├── authStore.ts                 # Usuario, JWT, login/logout (persiste en localStorage)
│   ├── eventosStore.ts              # Listas de eventos con paginación y detalle
│   └── uiStore.ts                   # Estado de disponibilidad del API
│
├── domain/                          # Lógica de dominio del frontend
│   ├── schemas/                     # Schemas Zod
│   │   ├── entities.schema.ts       # Usuario, Evento, Sesion, Registro
│   │   ├── auth.schema.ts           # Respuesta JWT del backend
│   │   ├── forms.schema.ts          # Validación de formularios
│   │   ├── pagination.schema.ts     # Schema genérico de paginación
│   │   └── responses.schema.ts      # Schemas de respuestas del API
│   ├── constants.ts                 # Límites, roles, estados
│   ├── permissions.ts               # Helpers: esAdmin, esOrganizadorOAdmin, puedeGestionarEvento
│   ├── authMappers.ts               # Transforma respuesta de auth → modelo Usuario
│   ├── parse.ts                     # Validación Zod contra respuestas del API
│   └── index.ts                     # Re-exporta todo
│
├── lib/                             # Utilidades generales
│   ├── storage.ts                   # Manejo de localStorage (token, usuario)
│   ├── dateFormat.ts                # Formateo y conversión de fechas (ISO ↔ datetime-local)
│   ├── httpErrors.ts                # Detección de errores de red vs servidor
│   └── authSessionBridge.ts         # Desacopla interceptor Axios del store de auth
│
├── types/
│   └── index.ts                     # Re-exporta tipos del dominio
│
└── assets/                          # Archivos estáticos
```

---

## Rutas

```
/ (RootShell — banner de estado del API)
├── /login                           # Público
├── /registro                        # Público
└── / (ProtectedRoute — requiere JWT)
    └── (AppLayout — header + navegación)
        ├── /                        # Home (catálogo, mis eventos, inscritos)
        ├── /perfil                  # Datos del usuario
        ├── /eventos/nuevo           # Crear evento (OrganizadorRoute)
        ├── /eventos/:id/editar      # Editar evento (OrganizadorRoute)
        ├── /eventos/:id             # Detalle de evento
        └── /admin/usuarios          # Panel admin (RequireAdmin)
```

Todas las rutas de eventos requieren autenticación porque el backend protege esos endpoints con JWT.

---

## Manejo de errores

| Situación | Qué pasa |
|-----------|----------|
| **401 del backend** | Se limpia la sesión (localStorage + store) y se redirige a `/login` |
| **API caído / sin red** | Se marca `apiReachable: false` en el store → aparece un banner global con botón "Reintentar" |
| **Otros errores HTTP** | Se muestra el mensaje del backend (si tiene `detail`) o un mensaje genérico |

---

## Diseño

Interfaz en escala de grises, tipografía del sistema, sin imágenes ni multimedia. El foco está en la funcionalidad.
