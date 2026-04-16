"""
Tests del caso de uso RegistrarAsistenciaSesionUseCase.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.sesion_dtos import RegistrarAsistenciaSesionInputDTO
from mis_eventos.application.use_cases.sesiones.registrar_asistencia_sesion import (
    RegistrarAsistenciaSesionUseCase,
)
from mis_eventos.domain.entities.asistencia_sesion_entity import AsistenciaSesion
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.sesion_entity import Sesion
from mis_eventos.domain.exceptions.evento_exceptions import EventoCanceladoFinalizadoException
from mis_eventos.domain.exceptions.registro_exceptions import UsuarioNoInscritoEnEventoException
from mis_eventos.domain.exceptions.sesion_exceptions import (
    SesionLlenaException,
    SesionNoEncontradaException,
    UsuarioYaRegistradoEnSesionException,
)
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class TestRegistrarAsistenciaSesionUseCase:

    def setup_method(self) -> None:
        self.mock_asist = MagicMock()
        self.mock_ses = MagicMock()
        self.mock_ev = MagicMock()
        self.mock_reg = MagicMock()
        self.mock_reg.existe_registro.return_value = True
        self.uc = RegistrarAsistenciaSesionUseCase(
            asistencia_repo=self.mock_asist,
            sesion_repo=self.mock_ses,
            evento_repo=self.mock_ev,
            registro_repo=self.mock_reg,
        )

    def _sesion_con_cupo(self) -> Sesion:
        return Sesion(
            nombre="Taller",
            ponente="P",
            hora_inicio=datetime(2026, 6, 1, 10, 0, 0),
            hora_fin=datetime(2026, 6, 1, 11, 0, 0),
            capacidad_maxima=20,
            sala="B",
            evento_id=7,
            id=3,
            asistentes_registrados=0,
        )

    def _evento_publicado(self) -> Evento:
        return Evento(
            nombre="E",
            fecha_inicio=datetime(2026, 6, 1, 8, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 20, 0, 0),
            capacidad_maxima=100,
            estado=EstadoEvento.PUBLICADO,
            organizador_id=1,
            id=7,
        )

    def test_registro_asistencia_exitoso(self) -> None:
        ses = self._sesion_con_cupo()
        self.mock_ses.get_by_id.return_value = ses
        self.mock_ev.get_by_id.return_value = self._evento_publicado()
        self.mock_asist.existe_asistencia.return_value = False
        fecha = datetime(2026, 6, 3, 9, 0, 0)
        self.mock_asist.create.return_value = AsistenciaSesion(
            usuario_id=5,
            sesion_id=3,
            id=50,
            fecha_registro=fecha,
        )

        dto = RegistrarAsistenciaSesionInputDTO(sesion_id=3, usuario_id=5)
        out = self.uc.execute(dto)

        assert out.asistencia_id == 50
        self.mock_reg.existe_registro.assert_called_once_with(5, 7)
        self.mock_ses.increment_capacidad_actual.assert_called_once_with(3)

    def test_sesion_no_existe(self) -> None:
        self.mock_ses.get_by_id.return_value = None
        with pytest.raises(SesionNoEncontradaException):
            self.uc.execute(RegistrarAsistenciaSesionInputDTO(sesion_id=1, usuario_id=1))

    def test_no_inscrito_en_evento(self) -> None:
        self.mock_ses.get_by_id.return_value = self._sesion_con_cupo()
        self.mock_ev.get_by_id.return_value = self._evento_publicado()
        self.mock_reg.existe_registro.return_value = False
        with pytest.raises(UsuarioNoInscritoEnEventoException):
            self.uc.execute(RegistrarAsistenciaSesionInputDTO(sesion_id=3, usuario_id=5))

    def test_evento_no_acepta_registros(self) -> None:
        self.mock_ses.get_by_id.return_value = self._sesion_con_cupo()
        self.mock_ev.get_by_id.return_value = Evento(
            nombre="E",
            fecha_inicio=datetime(2026, 6, 1, 8, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 20, 0, 0),
            capacidad_maxima=100,
            estado=EstadoEvento.FINALIZADO,
            organizador_id=1,
            id=7,
        )
        with pytest.raises(EventoCanceladoFinalizadoException):
            self.uc.execute(RegistrarAsistenciaSesionInputDTO(sesion_id=3, usuario_id=1))

    def test_sesion_llena(self) -> None:
        llena = self._sesion_con_cupo()
        llena.asistentes_registrados = 20
        self.mock_ses.get_by_id.return_value = llena
        self.mock_ev.get_by_id.return_value = self._evento_publicado()
        with pytest.raises(SesionLlenaException):
            self.uc.execute(RegistrarAsistenciaSesionInputDTO(sesion_id=3, usuario_id=1))

    def test_usuario_ya_en_sesion(self) -> None:
        self.mock_ses.get_by_id.return_value = self._sesion_con_cupo()
        self.mock_ev.get_by_id.return_value = self._evento_publicado()
        self.mock_asist.existe_asistencia.return_value = True
        with pytest.raises(UsuarioYaRegistradoEnSesionException):
            self.uc.execute(RegistrarAsistenciaSesionInputDTO(sesion_id=3, usuario_id=5))
