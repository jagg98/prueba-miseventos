"""
Tests del caso de uso RegistrarUsuarioEventoUseCase.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.registro_dtos import RegistrarUsuarioEventoInputDTO
from mis_eventos.application.use_cases.registros.registrar_usuario_evento import (
    RegistrarUsuarioEventoUseCase,
)
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.registro_entity import Registro
from mis_eventos.domain.exceptions.evento_exceptions import (
    EventoCanceladoFinalizadoException,
    EventoLlenoException,
    EventoNoEncontradoException,
)
from mis_eventos.domain.exceptions.registro_exceptions import UsuarioYaRegistradoException
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class TestRegistrarUsuarioEventoUseCase:

    def setup_method(self) -> None:
        self.mock_reg = MagicMock()
        self.mock_ev = MagicMock()
        self.use_case = RegistrarUsuarioEventoUseCase(
            registro_repo=self.mock_reg,
            evento_repo=self.mock_ev,
        )

    def _evento_publicado(self, **kwargs: object) -> Evento:
        base: dict = {
            "nombre": "Meetup",
            "fecha_inicio": datetime(2026, 6, 1, 10, 0, 0),
            "fecha_fin": datetime(2026, 6, 1, 14, 0, 0),
            "capacidad_maxima": 10,
            "estado": EstadoEvento.PUBLICADO,
            "organizador_id": 1,
            "id": 5,
            "asistentes_registrados": 0,
        }
        base.update(kwargs)
        return Evento(**base)  # type: ignore[arg-type]

    def test_registro_exitoso(self) -> None:
        ev = self._evento_publicado()
        self.mock_ev.get_by_id.return_value = ev
        self.mock_reg.existe_registro.return_value = False
        fecha = datetime(2026, 6, 2, 12, 0, 0)
        self.mock_reg.create.return_value = Registro(
            usuario_id=3,
            evento_id=5,
            id=100,
            fecha_registro=fecha,
        )

        dto = RegistrarUsuarioEventoInputDTO(evento_id=5, usuario_id=3)
        out = self.use_case.execute(dto)

        assert out.registro_id == 100
        assert out.usuario_id == 3
        self.mock_ev.increment_capacidad_actual.assert_called_once_with(5)

    def test_evento_no_encontrado(self) -> None:
        self.mock_ev.get_by_id.return_value = None
        with pytest.raises(EventoNoEncontradoException):
            self.use_case.execute(RegistrarUsuarioEventoInputDTO(evento_id=1, usuario_id=1))

    def test_evento_no_publicado(self) -> None:
        self.mock_ev.get_by_id.return_value = self._evento_publicado(
            estado=EstadoEvento.BORRADOR,
        )
        with pytest.raises(EventoCanceladoFinalizadoException):
            self.use_case.execute(RegistrarUsuarioEventoInputDTO(evento_id=5, usuario_id=1))

    def test_evento_lleno(self) -> None:
        self.mock_ev.get_by_id.return_value = self._evento_publicado(
            capacidad_maxima=2,
            asistentes_registrados=2,
        )
        self.mock_reg.existe_registro.return_value = False
        with pytest.raises(EventoLlenoException):
            self.use_case.execute(RegistrarUsuarioEventoInputDTO(evento_id=5, usuario_id=9))

    def test_usuario_ya_registrado(self) -> None:
        self.mock_ev.get_by_id.return_value = self._evento_publicado()
        self.mock_reg.existe_registro.return_value = True
        with pytest.raises(UsuarioYaRegistradoException):
            self.use_case.execute(RegistrarUsuarioEventoInputDTO(evento_id=5, usuario_id=3))
