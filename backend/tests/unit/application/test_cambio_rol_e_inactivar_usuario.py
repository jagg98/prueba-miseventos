"""
Tests de CambioRolUsuarioUseCase e InactivarUsuarioUseCase.
"""

from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.usuario_dtos import CambioRolUsuarioInputDTO, InactivarUsuarioInputDTO
from mis_eventos.application.use_cases.usuarios.cambio_rol_usuario import CambioRolUsuarioUseCase
from mis_eventos.application.use_cases.usuarios.inactivar_usuario import InactivarUsuarioUseCase
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.usuario_exceptions import UsuarioNoEncontradoException
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


class TestCambioRolUsuarioUseCase:

    def setup_method(self) -> None:
        self.mock = MagicMock()
        self.uc = CambioRolUsuarioUseCase(usuario_repo=self.mock)

    def test_cambio_exitoso(self) -> None:
        self.mock.id_exists.return_value = True
        self.mock.cambiar_rol.return_value = Usuario(
            email="u@test.com",
            nombre="U",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=5,
        )

        dto = CambioRolUsuarioInputDTO(
            usuario_id=5,
            rol=RolUsuario.ORGANIZADOR,
            ejecutor_id=1,
        )
        out = self.uc.execute(dto)
        assert out.rol == RolUsuario.ORGANIZADOR

    def test_no_puede_cambiar_propio_rol(self) -> None:
        dto = CambioRolUsuarioInputDTO(
            usuario_id=1,
            rol=RolUsuario.ADMIN,
            ejecutor_id=1,
        )
        with pytest.raises(PermisoInsuficienteException):
            self.uc.execute(dto)

    def test_usuario_objetivo_no_existe(self) -> None:
        self.mock.id_exists.return_value = False
        dto = CambioRolUsuarioInputDTO(
            usuario_id=99,
            rol=RolUsuario.ASISTENTE,
            ejecutor_id=1,
        )
        with pytest.raises(UsuarioNoEncontradoException):
            self.uc.execute(dto)


class TestInactivarUsuarioUseCase:

    def setup_method(self) -> None:
        self.mock = MagicMock()
        self.uc = InactivarUsuarioUseCase(usuario_repo=self.mock)

    def test_inactivar_exitoso(self) -> None:
        self.mock.id_exists.return_value = True
        self.mock.inactivar.return_value = Usuario(
            email="u@test.com",
            nombre="U",
            hashed_password="x",
            rol=RolUsuario.ASISTENTE,
            id=5,
            activo=False,
        )

        out = self.uc.execute(InactivarUsuarioInputDTO(usuario_id=5, ejecutor_id=1))
        assert out.usuario_id == 5

    def test_no_puede_inactivarse_a_si_mismo(self) -> None:
        with pytest.raises(PermisoInsuficienteException):
            self.uc.execute(InactivarUsuarioInputDTO(usuario_id=1, ejecutor_id=1))

    def test_usuario_no_existe(self) -> None:
        self.mock.id_exists.return_value = False
        with pytest.raises(UsuarioNoEncontradoException):
            self.uc.execute(InactivarUsuarioInputDTO(usuario_id=99, ejecutor_id=1))
