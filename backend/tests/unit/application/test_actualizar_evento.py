"""
Tests del caso de uso ActualizarEventoUseCase (reglas con sesiones y permisos).
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.evento_dtos import ActualizarEventoInputDTO
from mis_eventos.application.use_cases.eventos.actualizar_evento import ActualizarEventoUseCase
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.sesion_entity import Sesion
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.exceptions.auth_exceptions import PermisoInsuficienteException
from mis_eventos.domain.exceptions.evento_exceptions import (
    ActualizacionEventoSesionesIncompatiblesException,
    EventoNoEditableException,
    EventoNoEncontradoException,
    NombreDeEventoDuplicadoException,
)
from mis_eventos.domain.exceptions.sesion_exceptions import CapacidadSesionExcedeEventoException
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


def _evento_base(**kwargs: object) -> Evento:
    defaults: dict = {
        "id": 1,
        "nombre": "Evento base",
        "descripcion": "d",
        "fecha_inicio": datetime(2026, 6, 1, 8, 0, 0),
        "fecha_fin": datetime(2026, 6, 1, 20, 0, 0),
        "capacidad_maxima": 100,
        "estado": EstadoEvento.PUBLICADO,
        "organizador_id": 10,
        "asistentes_registrados": 0,
    }
    defaults.update(kwargs)
    return Evento(**defaults)  # type: ignore[arg-type]


class TestActualizarEventoUseCase:

    def setup_method(self) -> None:
        self.mock_evento = MagicMock()
        self.mock_sesion = MagicMock()
        self.use_case = ActualizarEventoUseCase(
            evento_repo=self.mock_evento,
            sesion_repo=self.mock_sesion,
        )

    def test_actualizacion_exitosa_organizador(self) -> None:
        ev = _evento_base()
        self.mock_evento.get_by_id.return_value = ev
        self.mock_evento.existe_otro_evento_con_nombre.return_value = False
        self.mock_sesion.get_by_evento_id.return_value = []
        actualizado = _evento_base(nombre="Nuevo nombre")
        self.mock_evento.update.return_value = actualizado

        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        dto = ActualizarEventoInputDTO(evento_id=1, nombre="Nuevo nombre")

        out = self.use_case.execute(dto, org)

        assert out.nombre == "Nuevo nombre"
        self.mock_evento.update.assert_called_once()

    def test_evento_no_encontrado(self) -> None:
        self.mock_evento.get_by_id.return_value = None
        user = Usuario(
            email="a@test.com", nombre="A", hashed_password="x", rol=RolUsuario.ADMIN, id=1
        )
        with pytest.raises(EventoNoEncontradoException):
            self.use_case.execute(ActualizarEventoInputDTO(evento_id=999), user)

    def test_no_editable_si_finalizado(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento_base(estado=EstadoEvento.FINALIZADO)
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(EventoNoEditableException):
            self.use_case.execute(ActualizarEventoInputDTO(evento_id=1, nombre="X"), org)

    def test_sin_permiso(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento_base(organizador_id=99)
        otro = Usuario(
            email="o@test.com",
            nombre="Otro",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(PermisoInsuficienteException):
            self.use_case.execute(ActualizarEventoInputDTO(evento_id=1), otro)

    def test_nombre_duplicado(self) -> None:
        self.mock_evento.get_by_id.return_value = _evento_base()
        self.mock_evento.existe_otro_evento_con_nombre.return_value = True
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        with pytest.raises(NombreDeEventoDuplicadoException):
            self.use_case.execute(ActualizarEventoInputDTO(evento_id=1, nombre="Copiado"), org)

    def test_sesion_queda_fuera_tras_acortar_evento(self) -> None:
        ev = _evento_base()
        self.mock_evento.get_by_id.return_value = ev
        self.mock_evento.existe_otro_evento_con_nombre.return_value = False
        # Sesión al final del día del evento; si acortamos fecha_fin, queda fuera
        ses = Sesion(
            nombre="S1",
            ponente="P",
            hora_inicio=datetime(2026, 6, 1, 18, 0, 0),
            hora_fin=datetime(2026, 6, 1, 19, 30, 0),
            capacidad_maxima=10,
            sala="A",
            evento_id=1,
        )
        self.mock_sesion.get_by_evento_id.return_value = [ses]
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        dto = ActualizarEventoInputDTO(
            evento_id=1,
            fecha_fin=datetime(2026, 6, 1, 18, 0, 0),
        )
        with pytest.raises(ActualizacionEventoSesionesIncompatiblesException):
            self.use_case.execute(dto, org)

    def test_capacidad_sesion_supera_nueva_capacidad_evento(self) -> None:
        ev = _evento_base(capacidad_maxima=100)
        self.mock_evento.get_by_id.return_value = ev
        self.mock_evento.existe_otro_evento_con_nombre.return_value = False
        ses = Sesion(
            nombre="S1",
            ponente="P",
            hora_inicio=datetime(2026, 6, 1, 10, 0, 0),
            hora_fin=datetime(2026, 6, 1, 11, 0, 0),
            capacidad_maxima=80,
            sala="A",
            evento_id=1,
        )
        self.mock_sesion.get_by_evento_id.return_value = [ses]
        org = Usuario(
            email="o@test.com",
            nombre="Org",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=10,
        )
        dto = ActualizarEventoInputDTO(evento_id=1, capacidad_maxima=50)
        with pytest.raises(CapacidadSesionExcedeEventoException):
            self.use_case.execute(dto, org)
