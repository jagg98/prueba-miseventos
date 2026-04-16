"""
Tests de integración de los endpoints de autenticación.

Estos tests hacen peticiones HTTP reales a la app (via TestClient).
Prueban el flujo completo: request → router → use case → DB → response.
"""

import pytest


class TestRegisterEndpoint:

    def test_register_exitoso(self, client):
        response = client.post(
            "/api/auth/register",
            json={
                "email": "nuevo@test.com",
                "password": "password123",
                "nombre": "Nuevo Usuario",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "nuevo@test.com"
        assert data["nombre"] == "Nuevo Usuario"
        assert data["token_type"] == "bearer"
        assert "access_token" in data

    def test_register_email_duplicado(self, client):
        payload = {
            "email": "duplicado@test.com",
            "password": "password123",
            "nombre": "User",
        }
        client.post("/api/auth/register", json=payload)
        response = client.post("/api/auth/register", json=payload)

        assert response.status_code == 400
        assert "Ya existe" in response.json()["detail"]

    def test_register_email_invalido(self, client):
        response = client.post(
            "/api/auth/register",
            json={
                "email": "no-es-email",
                "password": "password123",
                "nombre": "User",
            },
        )
        assert response.status_code == 422

    def test_register_password_muy_corto(self, client):
        response = client.post(
            "/api/auth/register",
            json={
                "email": "test@test.com",
                "password": "123",
                "nombre": "User",
            },
        )
        assert response.status_code == 422

    def test_register_nombre_vacio(self, client):
        response = client.post(
            "/api/auth/register",
            json={
                "email": "test@test.com",
                "password": "password123",
                "nombre": "",
            },
        )
        assert response.status_code == 422


class TestLoginEndpoint:

    def test_login_exitoso(self, client, registered_user):
        response = client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "password123",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert "access_token" in data

    def test_login_password_incorrecto(self, client, registered_user):
        response = client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "wrong_password",
            },
        )
        assert response.status_code == 401

    def test_login_usuario_no_existe(self, client):
        response = client.post(
            "/api/auth/login",
            json={
                "email": "noexiste@test.com",
                "password": "password123",
            },
        )
        assert response.status_code == 401


class TestProtectedRoutes:

    def test_health_sin_auth(self, client):
        """Health check no requiere autenticación."""
        response = client.get("/health")
        assert response.status_code == 200
