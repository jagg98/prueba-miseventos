/**
 * Parsea instantes que vienen del API.
 *
 * FastAPI/Pydantic suelen serializar `datetime` naive como `2026-06-01T15:00:00` sin `Z`.
 * En ese caso el dominio del backend alinea esos valores con UTC (lo que enviamos con
 * `toISOString()`). En JavaScript, `new Date("...T15:00:00")` **sin zona** se interpreta
 * como hora **local** del navegador, no UTC — en CO (−5) eso desplaza ~5 h la hora mostrada.
 *
 * Si el string no trae offset (`Z` o `±hh:mm`), lo tratamos como UTC añadiendo `Z`.
 */
export function parseBackendInstant(raw: string): Date {
  const s = String(raw).trim();
  if (!s) return new Date(NaN);

  if (/[zZ]$|[+-]\d{2}:\d{2}$|[+-]\d{4}$/.test(s)) {
    return new Date(s);
  }

  const norm = s.includes('T') ? s : s.replace(/^(\d{4}-\d{2}-\d{2})\s+/, '$1T');
  if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(norm)) {
    return new Date(norm.endsWith('Z') ? norm : `${norm}Z`);
  }

  return new Date(s);
}

/**
 * Formatea ISO-8601 del backend para lectura humana (zona local del navegador).
 */
export function formatDateTime(iso: string): string {
  try {
    const d = parseBackendInstant(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return new Intl.DateTimeFormat('es-CO', {
      dateStyle: 'short',
      timeStyle: 'short',
    }).format(d);
  } catch {
    return iso;
  }
}

export function formatDate(iso: string): string {
  try {
    const d = parseBackendInstant(iso);
    if (Number.isNaN(d.getTime())) return iso;
    return new Intl.DateTimeFormat('es-CO', { dateStyle: 'short' }).format(d);
  } catch {
    return iso;
  }
}

/** Valor para input `datetime-local` a partir de ISO del API. */
export function isoToDatetimeLocal(iso: string): string {
  try {
    const d = parseBackendInstant(iso);
    if (Number.isNaN(d.getTime())) return '';
    const pad = (n: number) => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  } catch {
    return '';
  }
}

/** Convierte valor de `datetime-local` a ISO para el backend. */
export function datetimeLocalToIso(value: string): string {
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toISOString();
}

/**
 * Valores tentativos para crear una sesión dentro del rango del evento.
 * El formulario exige hora_fin > hora_inicio; si en `datetime-local` quedan iguales
 * o el fin no es posterior, se sugiere fin = inicio + 1 h (ajustable).
 */
export function sesionDatetimeDefaultsDesdeEvento(
  fechaInicioEventoIso: string,
  fechaFinEventoIso: string
): { hora_inicio: string; hora_fin: string } {
  const hi = isoToDatetimeLocal(fechaInicioEventoIso);
  const hf = isoToDatetimeLocal(fechaFinEventoIso);
  if (!hi) return { hora_inicio: '', hora_fin: hf };

  const iniMs = new Date(hi).getTime();
  const finMs = hf ? new Date(hf).getTime() : NaN;
  if (Number.isFinite(finMs) && finMs > iniMs) {
    return { hora_inicio: hi, hora_fin: hf };
  }

  const base = parseBackendInstant(fechaInicioEventoIso);
  const finAjustado = new Date(base.getTime() + 60 * 60 * 1000);
  return {
    hora_inicio: hi,
    hora_fin: isoToDatetimeLocal(finAjustado.toISOString()),
  };
}
