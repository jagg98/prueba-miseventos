"""
conftest.py — Fixtures compartidos para todos los tests.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from mis_eventos.infrastructure.api.app import create_app
from mis_eventos.infrastructure.api.dependencies import get_db
from mis_eventos.infrastructure.database.session import Base

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="function")
def db_engine():
    engine = create_engine(
        SQLALCHEMY_TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(db_engine) -> Session:  # type: ignore[type-arg]
    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=db_engine,
    )
    session = testing_session_local()
    try:
        yield session  # type: ignore[misc]
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def client(db_session):
    """
    Cliente HTTP de prueba para FastAPI.
    Sobreescribe get_db para usar la sesión de test.
    """
    app = create_app()

    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def registered_user(client):
    """
    Fixture que registra un usuario de prueba y devuelve
    los datos de respuesta (incluyendo access_token).
    """
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "password123",
            "nombre": "Test User",
        },
    )
    return response.json()


@pytest.fixture
def auth_headers(registered_user):
    """Headers de autenticación para requests protegidos."""
    return {"Authorization": f"Bearer {registered_user['access_token']}"}
