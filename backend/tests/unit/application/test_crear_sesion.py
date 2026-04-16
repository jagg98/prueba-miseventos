"""
Tests del caso de uso CrearSesionUseCase.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.sesion_dtos import CrearSesionInputDTO
from mis_eventos.application.use_cases.sesiones.crear_sesion import CrearSesionUseCase
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.sesion_entity import Sesion
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.exceptions.sesion_exceptions import (
    NombreDeSesionRegistradoException,
    SesionSolapadaException,
)
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


def _evento(**kwargs: object) -> Evento:
    d: dict = {
        "id": 1,
        "nombre": "E",
        "fecha_inicio": datetime(2026, 6, 1, 8, 0, 0),
        "fecha_fin": datetime(2026, 6, 1, 20, 0, 0),
        "capacidad_maxima": 100,
        "estado": EstadoEvento.PUBLICADO,
        "organizador_id": 10,
    }
    d.update(kwargs)
    return Evento(**d)  # type: ignore[arg-type]


class TestCrearSesionUseCase:

    def setup_method(self) -> None:
        self.mock_sesion = MagicMock()
        self.mock_evento = MagicMock()
        self.use_case = CrearSesionUseCase(
            sesion_repo=self.mock_sesion,
            evento_repo=self.mock_evento,
        )

    def _dto(self) -> CrearSesionInputDTO:
        return CrearSesionInputDTO(
            evento_id=1,
            nombre="Charla",
            ponente="Ana",
            hora_inicio=datetime(2026, 6, 1, 10, 0, 0),
            hora_fin=datetime(2026, 6, 1, 12, 0, 0),
            capacidad_maxima=50,
            sala="Sala 1",
        )

    def test_crear_exitoso_organizador(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento()
        self.mock_sesion.get_sesion_nombre_registrado.return_value = None
        self.mock_sesion.existe_solapamiento.return_value = False
        creada = Sesion(
            evento_id=1,
            nombre="Charla",
            ponente="Ana",
            hora_inicio=datetime(2026, 6, 1, 10, 0, 0),
            hora_fin=datetime(2026, 6, 1, 12, 0, 0),
            capacidad_maxima=50,
            sala="Sala 1",
            id=5,
        )
        self.mock_sesion.create.return_value = creada

        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )

        out = self.use_case.execute(self._dto(), org)

        assert out.id == 5
        assert "Charla" in out.message
        self.mock_sesion.create.assert_called_once()

    def test_admin_puede_crear(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento(organizador_id=99)
        self.mock_sesion.get_sesion_nombre_registrado.return_value = None
        self.mock_sesion.existe_solapamiento.return_value = False
        self.mock_sesion.create.return_value = Sesion(
            evento_id=1,
            nombre="Charla",
            ponente="Ana",
            hora_inicio=datetime(2026, 6, 1, 10, 0, 0),
            hora_fin=datetime(2026, 6, 1, 12, 0, 0),
            capacidad_maxima=50,
            sala="Sala 1",
            id=1,
        )
        admin = Usuario(
            email="a@test.com",
            nombre="Admin",
            hashed_password="x",
            rol=RolUsuario.ADMIN,
            id=2,
        )
        assert self.use_case.execute(self._dto(), admin).id == 1

    def test_evento_no_existe(self) -> None:
        self.mock_evento.get_by_id.return_value = None
        user = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(EventoNoEncontradoException):
            self.use_case.execute(self._dto(), user)

    def test_sin_permiso(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento(organizador_id=99)
        otro = Usuario(
            email="o@test.com",
            nombre="Otro",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(PermisoInsuficienteException):
            self.use_case.execute(self._dto(), otro)

    def test_nombre_sesion_ya_usado(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento()
        self.mock_sesion.get_sesion_nombre_registrado.return_value = Sesion(
            evento_id=1,
            nombre="Charla",
            ponente="X",
            hora_inicio=datetime(2026, 6, 1, 9, 0, 0),
            hora_fin=datetime(2026, 6, 1, 9, 30, 0),
            capacidad_maxima=10,
            sala="A",
            id=1,
        )
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(NombreDeSesionRegistradoException):
            self.use_case.execute(self._dto(), org)

    def test_solapamiento_en_misma_sala(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento()
        self.mock_sesion.get_sesion_nombre_registrado.return_value = None
        self.mock_sesion.existe_solapamiento.return_value = True
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(SesionSolapadaException) as exc:
            self.use_case.execute(self._dto(), org)
        assert "Sala 1" in str(exc.value)
