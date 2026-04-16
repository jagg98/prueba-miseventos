import { useEffect, useState } from 'react';

import { EventoCard } from '@/components/domain/EventoCard';
import { Button } from '@/components/ui/Button/Button';
import { ErrorMessage } from '@/components/ui/ErrorMessage/ErrorMessage';
import { Input } from '@/components/ui/Input/Input';
import { Pagination } from '@/components/ui/Pagination/Pagination';
import { Spinner } from '@/components/ui/Spinner/Spinner';
import { getErrorMessage } from '@/lib/httpErrors';
import { useEventos } from '@/hooks/useEventos';

import styles from './HomeContent.module.css';

export function HomeContent() {
  const {
    catalogo,
    organizo,
    inscritos,
    loadingHome,
    error,
    loadHome,
    loadCatalogo,
    loadOrganizo,
    loadInscritos,
  } = useEventos();

  const [nombre, setNombre] = useState('');
  const [localError, setLocalError] = useState<string | null>(null);

  useEffect(() => {
    void (async () => {
      try {
        setLocalError(null);
        await loadHome();
      } catch (e) {
        setLocalError(getErrorMessage(e));
      }
    })();
  }, [loadHome]);

  const aplicarBusqueda = async () => {
    const n = nombre.trim();
    const params = { page: 1, limit: 10, nombre: n || undefined };
    try {
      setLocalError(null);
      await Promise.all([loadCatalogo(params), loadOrganizo(params), loadInscritos(params)]);
    } catch (e) {
      setLocalError(getErrorMessage(e));
    }
  };

  const err = localError || error;

  return (
    <div className={styles.wrap}>
      <h1 className={styles.h1}>Eventos</h1>
      <p className={styles.lead}>Catálogo general y tus secciones como asistente u organizador.</p>

      <div className={styles.search}>
        <Input
          label="Buscar por nombre"
          value={nombre}
          onChange={(e) => setNombre(e.target.value)}
          placeholder="Texto parcial…"
          onKeyDown={(e) => e.key === 'Enter' && void aplicarBusqueda()}
        />
        <Button type="button" variant="secondary" onClick={() => void aplicarBusqueda()}>
          Buscar
        </Button>
      </div>

      <ErrorMessage message={err} />

      {loadingHome ? (
        <div className={styles.loading}>
          <Spinner size="lg" />
        </div>
      ) : (
        <>
          <section className={styles.section}>
            <h2 className={styles.h2}>Catálogo</h2>
            {catalogo?.items.length ? (
              catalogo.items.map((ev) => <EventoCard key={ev.id} evento={ev} />)
            ) : (
              <p className={styles.empty}>No hay eventos para mostrar.</p>
            )}
            {catalogo && catalogo.pages > 1 ? (
              <Pagination
                page={catalogo.page}
                pages={catalogo.pages}
                total={catalogo.total}
                onPageChange={(p) =>
                  void loadCatalogo({
                    page: p,
                    limit: catalogo.limit,
                    nombre: nombre.trim() || undefined,
                  })
                }
              />
            ) : null}
          </section>

          <section className={styles.section}>
            <h2 className={styles.h2}>Donde estoy inscrito</h2>
            {inscritos?.items.length ? (
              inscritos.items.map((ev) => <EventoCard key={ev.id} evento={ev} />)
            ) : (
              <p className={styles.empty}>Aún no te inscribiste en ningún evento.</p>
            )}
            {inscritos && inscritos.pages > 1 ? (
              <Pagination
                page={inscritos.page}
                pages={inscritos.pages}
                total={inscritos.total}
                onPageChange={(p) =>
                  void loadInscritos({
                    page: p,
                    limit: inscritos.limit,
                    nombre: nombre.trim() || undefined,
                  })
                }
              />
            ) : null}
          </section>

          <section className={styles.section}>
            <h2 className={styles.h2}>Eventos que organizo</h2>
            {organizo?.items.length ? (
              organizo.items.map((ev) => <EventoCard key={ev.id} evento={ev} />)
            ) : (
              <p className={styles.empty}>No organizás eventos aún.</p>
            )}
            {organizo && organizo.pages > 1 ? (
              <Pagination
                page={organizo.page}
                pages={organizo.pages}
                total={organizo.total}
                onPageChange={(p) =>
                  void loadOrganizo({
                    page: p,
                    limit: organizo.limit,
                    nombre: nombre.trim() || undefined,
                  })
                }
              />
            ) : null}
          </section>
        </>
      )}
    </div>
  );
}
