"""
Tests del caso de uso AutenticarUsuarioUseCase.
"""

import pytest
from unittest.mock import MagicMock

from mis_eventos.application.dtos.auth_dtos import AutenticarUsuarioInputDTO
from mis_eventos.application.use_cases.usuarios.autenticar_usuario import (
    AutenticarUsuarioUseCase,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import CredencialesInvalidasException
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


class TestAutenticarUsuarioUseCase:

    def setup_method(self):
        self.mock_repo = MagicMock()
        self.mock_password = MagicMock()
        self.mock_token = MagicMock()

        self.use_case = AutenticarUsuarioUseCase(
            usuario_repo=self.mock_repo,
            password_service=self.mock_password,
            auth_token_service=self.mock_token,
        )

    def test_login_exitoso(self):
        """Camino feliz: credenciales correctas."""
        usuario = Usuario(
            id=1,
            email="test@test.com",
            nombre="Test",
            hashed_password="hashed",
            rol=RolUsuario.ASISTENTE,
        )
        self.mock_repo.get_by_email.return_value = usuario
        self.mock_password.verify_password.return_value = True
        self.mock_token.create_access_token.return_value = "jwt_token"

        dto = AutenticarUsuarioInputDTO(
            email="test@test.com",
            password="password123",
        )

        result = self.use_case.execute(dto)

        assert result.access_token == "jwt_token"
        assert result.email == "test@test.com"
        self.mock_password.verify_password.assert_called_once_with(
            "password123", "hashed"
        )

    def test_login_usuario_no_existe(self):
        """Camino triste: el email no está registrado."""
        self.mock_repo.get_by_email.return_value = None

        dto = AutenticarUsuarioInputDTO(
            email="noexiste@test.com",
            password="password123",
        )

        with pytest.raises(CredencialesInvalidasException):
            self.use_case.execute(dto)

    def test_login_password_incorrecto(self):
        """Camino triste: la contraseña no coincide."""
        usuario = Usuario(
            id=1,
            email="test@test.com",
            nombre="Test",
            hashed_password="hashed",
        )
        self.mock_repo.get_by_email.return_value = usuario
        self.mock_password.verify_password.return_value = False

        dto = AutenticarUsuarioInputDTO(
            email="test@test.com",
            password="wrong_password",
        )

        with pytest.raises(CredencialesInvalidasException):
            self.use_case.execute(dto)

    def test_login_usuario_inactivo(self):
        """Camino triste: el usuario está desactivado."""
        usuario = Usuario(
            id=1,
            email="test@test.com",
            nombre="Test",
            hashed_password="hashed",
            activo=False,
        )
        self.mock_repo.get_by_email.return_value = usuario

        dto = AutenticarUsuarioInputDTO(
            email="test@test.com",
            password="password123",
        )

        with pytest.raises(CredencialesInvalidasException):
            self.use_case.execute(dto)
