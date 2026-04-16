"""
Tests del caso de uso CancelarRegistroUseCase.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.registro_dtos import CancelarRegistroInputDTO
from mis_eventos.application.use_cases.registros.cancelar_registro import CancelarRegistroUseCase
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.exceptions.evento_exceptions import EventoNoEncontradoException
from mis_eventos.domain.exceptions.registro_exceptions import RegistroNoEncontradoException
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class TestCancelarRegistroUseCase:

    def setup_method(self) -> None:
        self.mock_reg = MagicMock()
        self.mock_ev = MagicMock()
        self.use_case = CancelarRegistroUseCase(
            registro_repo=self.mock_reg,
            evento_repo=self.mock_ev,
        )

    def test_cancelacion_exitosa(self) -> None:
        ev = Evento(
            nombre="E",
            fecha_inicio=datetime(2026, 6, 1, 10, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 14, 0, 0),
            capacidad_maxima=10,
            estado=EstadoEvento.PUBLICADO,
            organizador_id=1,
            id=5,
        )
        self.mock_ev.get_by_id.return_value = ev
        self.mock_reg.existe_registro.return_value = True

        out = self.use_case.execute(CancelarRegistroInputDTO(evento_id=5, usuario_id=3))

        assert out.evento_id == 5
        self.mock_reg.delete_by_usuario_evento.assert_called_once_with(3, 5)
        self.mock_ev.decrement_capacidad_actual.assert_called_once_with(5)

    def test_evento_no_existe(self) -> None:
        self.mock_ev.get_by_id.return_value = None
        with pytest.raises(EventoNoEncontradoException):
            self.use_case.execute(CancelarRegistroInputDTO(evento_id=1, usuario_id=1))

    def test_no_hay_registro(self) -> None:
        self.mock_ev.get_by_id.return_value = Evento(
            nombre="E",
            fecha_inicio=datetime(2026, 6, 1, 10, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 14, 0, 0),
            capacidad_maxima=10,
            estado=EstadoEvento.PUBLICADO,
            organizador_id=1,
            id=5,
        )
        self.mock_reg.existe_registro.return_value = False
        with pytest.raises(RegistroNoEncontradoException):
            self.use_case.execute(CancelarRegistroInputDTO(evento_id=5, usuario_id=3))
