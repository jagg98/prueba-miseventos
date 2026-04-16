"""
Tests de FinalizarEventoUseCase y EliminarEventoUseCase.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.evento_dtos import EliminarEventoInputDTO, FinalizarEventoInputDTO
from mis_eventos.application.use_cases.eventos.eliminar_evento import EliminarEventoUseCase
from mis_eventos.application.use_cases.eventos.finalizar_evento import FinalizarEventoUseCase
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoNoEncontradoException,
    TransicionEstadoInvalidaException,
)
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


def _ev(**kwargs: object) -> Evento:
    d: dict = {
        "nombre": "E",
        "fecha_inicio": datetime(2026, 6, 1, 10, 0, 0),
        "fecha_fin": datetime(2026, 6, 1, 14, 0, 0),
        "capacidad_maxima": 50,
        "estado": EstadoEvento.PUBLICADO,
        "organizador_id": 10,
        "id": 1,
    }
    d.update(kwargs)
    return Evento(**d)  # type: ignore[arg-type]


class TestFinalizarEventoUseCase:

    def setup_method(self) -> None:
        self.mock = MagicMock()
        self.uc = FinalizarEventoUseCase(evento_repo=self.mock)

    def test_finalizar_exitoso(self) -> None:
        self.mock.get_by_id.return_value = _ev()
        final = _ev(estado=EstadoEvento.FINALIZADO)
        self.mock.update.return_value = final
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        out = self.uc.execute(FinalizarEventoInputDTO(evento_id=1, usuario_id=10), org)
        assert out.estado == EstadoEvento.FINALIZADO

    def test_evento_no_encontrado(self) -> None:
        self.mock.get_by_id.return_value = None
        admin = Usuario(
            email="a@test.com",
            nombre="A",
            hashed_password="x",
            rol=RolUsuario.ADMIN,
            id=1,
        )
        with pytest.raises(EventoNoEncontradoException):
            self.uc.execute(FinalizarEventoInputDTO(evento_id=99, usuario_id=1), admin)

    def test_sin_permiso(self) -> None:
        self.mock.get_by_id.return_value = _ev(organizador_id=99)
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(PermisoInsuficienteException):
            self.uc.execute(FinalizarEventoInputDTO(evento_id=1, usuario_id=10), org)

    def test_no_se_puede_desde_borrador(self) -> None:
        self.mock.get_by_id.return_value = _ev(estado=EstadoEvento.BORRADOR)
        admin = Usuario(
            email="a@test.com",
            nombre="A",
            hashed_password="x",
            rol=RolUsuario.ADMIN,
            id=1,
        )
        with pytest.raises(TransicionEstadoInvalidaException):
            self.uc.execute(FinalizarEventoInputDTO(evento_id=1, usuario_id=1), admin)


class TestEliminarEventoUseCase:

    def setup_method(self) -> None:
        self.mock = MagicMock()
        self.uc = EliminarEventoUseCase(evento_repo=self.mock)

    def test_eliminar_exitoso(self) -> None:
        self.mock.get_by_id.return_value = _ev()
        admin = Usuario(
            email="a@test.com",
            nombre="A",
            hashed_password="x",
            rol=RolUsuario.ADMIN,
            id=1,
        )
        out = self.uc.execute(EliminarEventoInputDTO(evento_id=1, usuario_id=1), admin)
        assert out.evento_id == 1
        self.mock.delete.assert_called_once_with(1)

    def test_eliminar_evento_no_existe(self) -> None:
        self.mock.get_by_id.return_value = None
        admin = Usuario(
            email="a@test.com",
            nombre="A",
            hashed_password="x",
            rol=RolUsuario.ADMIN,
            id=1,
        )
        with pytest.raises(EventoNoEncontradoException):
            self.uc.execute(EliminarEventoInputDTO(evento_id=99, usuario_id=1), admin)

    def test_eliminar_sin_permiso(self) -> None:
        self.mock.get_by_id.return_value = _ev(organizador_id=99)
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(PermisoInsuficienteException):
            self.uc.execute(EliminarEventoInputDTO(evento_id=1, usuario_id=10), org)
