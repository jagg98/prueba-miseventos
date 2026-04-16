"""
Configuración de la sesión de SQLAlchemy.

La clase Database encapsula el engine y la session factory.
El Container de DI la crea como Singleton, así hay una
sola conexión a la DB en toda la aplicación.

Base es la clase base para todos los modelos SQLAlchemy.
"""

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from mis_eventos.infrastructure.logging import get_logger

Base = declarative_base()
logger = get_logger("database")


class Database:
    """
    Encapsula la conexión a la base de datos.

    En vez de tener variables globales sueltas (engine, SessionLocal),
    todo queda dentro de esta clase que el Container de DI administra.
    """

    def __init__(
        self,
        db_url: str,
        echo: bool = False,
        pool_size: int = 5,
        max_overflow: int = 10,
    ) -> None:
        self._db_url = db_url
        self._masked_url = self._mask_password(db_url)

        logger.info("Inicializando conexión a la base de datos...")
        logger.debug(f"URL: {self._masked_url}")

        self._engine = create_engine(
            db_url,
            echo=echo,
            pool_pre_ping=True,
            pool_size=pool_size,
            max_overflow=max_overflow,
        )
        self._session_factory = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self._engine,
        )

    @staticmethod
    def _mask_password(url: str) -> str:
        """Oculta la contraseña en la URL para logs seguros."""
        if "@" in url and ":" in url:
            parts = url.split("@")
            if len(parts) == 2:
                credentials = parts[0].split(":")
                if len(credentials) >= 2:
                    return f"{credentials[0]}:****@{parts[1]}"
        return url

    @property
    def engine(self):  # type: ignore[no-untyped-def]
        return self._engine

    def session(self) -> Generator[Session, None, None]:
        """
        Genera una sesión de DB con cleanup automático.
        FastAPI la usa como dependency via Depends(get_db).
        """
        db = self._session_factory()
        try:
            yield db
        finally:
            db.close()

    def create_all(self) -> None:
        """Crea todas las tablas (útil para tests o desarrollo)."""
        logger.info("Creando tablas de la base de datos...")
        Base.metadata.create_all(bind=self._engine)
        logger.info("Tablas creadas exitosamente")

    def check_connection(self) -> bool:
        """
        Verifica que la conexión a la DB esté funcionando.

        Returns:
            True si la conexión es exitosa, False en caso contrario
        """
        try:
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info(f"Conexión exitosa a la base de datos: {self._masked_url}")
            return True
        except Exception as e:
            logger.error(f"Error al conectar a la base de datos: {e}")
            return False

    def dispose(self) -> None:
        """Cierra el pool de conexiones."""
        logger.info("Cerrando pool de conexiones de la base de datos")
        self._engine.dispose()
