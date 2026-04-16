"""
Tests del caso de uso RegistrarUsuarioUseCase.

Estos tests usan MOCKS — objetos falsos que simulan
el comportamiento de los repositorios y servicios reales.
No necesitan base de datos.
"""

import pytest
from unittest.mock import MagicMock

from mis_eventos.application.dtos.auth_dtos import RegistrarUsuarioInputDTO
from mis_eventos.application.use_cases.usuarios.registrar_usuario import (
    RegistrarUsuarioUseCase,
)
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.usuario_exceptions import EmailDuplicadoException
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


class TestRegistrarUsuarioUseCase:

    def setup_method(self):
        """Se ejecuta antes de CADA test. Crea los mocks frescos."""
        self.mock_repo = MagicMock()
        self.mock_password = MagicMock()
        self.mock_token = MagicMock()

        self.use_case = RegistrarUsuarioUseCase(
            usuario_repo=self.mock_repo,
            password_service=self.mock_password,
            auth_token_service=self.mock_token,
        )

    def test_registro_exitoso(self):
        """Camino feliz: email no existe, se crea el usuario."""
        self.mock_repo.email_exists.return_value = False
        self.mock_password.hash_password.return_value = "hashed_password"
        self.mock_repo.create.return_value = Usuario(
            id=1,
            email="test@test.com",
            nombre="Test",
            hashed_password="hashed_password",
            rol=RolUsuario.ASISTENTE,
        )
        self.mock_token.create_access_token.return_value = "fake_jwt_token"

        dto = RegistrarUsuarioInputDTO(
            email="test@test.com",
            password="password123",
            nombre="Test",
        )

        result = self.use_case.execute(dto)

        assert result.access_token == "fake_jwt_token"
        assert result.email == "test@test.com"
        assert result.nombre == "Test"
        assert result.rol == "ASISTENTE"
        self.mock_password.hash_password.assert_called_once_with("password123")
        self.mock_repo.create.assert_called_once()

    def test_registro_email_duplicado(self):
        """Camino triste: el email ya existe."""
        self.mock_repo.email_exists.return_value = True

        dto = RegistrarUsuarioInputDTO(
            email="existente@test.com",
            password="password123",
            nombre="Test",
        )

        with pytest.raises(EmailDuplicadoException):
            self.use_case.execute(dto)

        self.mock_repo.create.assert_not_called()
