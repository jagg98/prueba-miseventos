# ============================================================
# Dockerfile — Mis Eventos Frontend (Vite + React)
# Multi-stage: Node (build) → nginx (estáticos + SPA)
# ============================================================
#
# VITE_API_URL es build-time: el navegador debe poder resolver esa URL
# (p. ej. http://localhost:8000 si exponés el backend en el host).
#
# Build manual:
#   docker build -t miseventos-frontend --build-arg VITE_API_URL=http://localhost:8000 ./frontend
#
# ============================================================

# ── Stage 1: Builder (compila TypeScript + Vite) ────────────
FROM node:22-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

# Todo el árbol fuente (node_modules y dist excluidos vía .dockerignore)
COPY . .

# URL base del API vista desde el navegador (no uses hostnames solo Docker p. ej. http://backend:8000)
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=${VITE_API_URL}

RUN npm run build


# ── Stage 2: Runtime (nginx sirve dist/) ───────────────────
FROM nginx:1.27-alpine AS runtime

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1

CMD ["nginx", "-g", "daemon off;"]
