# Mis Eventos — Frontend

SPA para gestión de eventos, construida con React, TypeScript y Vite.

## Requisitos

- Node.js 20+
- npm 10+

## Instalación

```bash
npm install
cp .env.example .env
```

## Ejecución

```bash
# Modo desarrollo
npm run dev

# Build de producción
npm run build

# Preview del build
npm run preview
```

## Tests

```bash
# Correr tests
npx vitest

# Con cobertura
npx vitest --coverage

# Modo watch
npx vitest --watch
```

## Estructura de Carpetas

```
frontend/src/
├── router/            # Definición de rutas
├── store/             # Estado global (Zustand)
├── services/          # Comunicación con la API (Axios)
├── hooks/             # Custom hooks
├── components/
│   ├── ui/            # Componentes atómicos (Button, Input, etc.)
│   ├── EventoCard/    # Componentes de dominio
│   └── Layout/        # Layout de la aplicación
├── pages/             # Vistas/páginas
└── types/             # Tipos TypeScript compartidos
```

## Variables de Entorno

| Variable | Descripción | Default |
|----------|------------|---------|
| `VITE_API_URL` | URL del backend API | `http://localhost:8000` |
