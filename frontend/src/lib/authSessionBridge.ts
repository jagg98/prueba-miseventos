/**
 * Evita dependencia circular api ↔ store: el interceptor 401 notifica aquí
 * y el store registra el handler al iniciar la app.
 */
type SessionInvalidHandler = () => void;

let onSessionInvalidated: SessionInvalidHandler = () => {};

export function setSessionInvalidatedHandler(handler: SessionInvalidHandler): void {
  onSessionInvalidated = handler;
}

export function notifySessionInvalidated(): void {
  onSessionInvalidated();
}
