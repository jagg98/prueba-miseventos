"""
Tests del caso de uso CrearEventoUseCase.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from mis_eventos.application.dtos.evento_dtos import CrearEventoInputDTO
from mis_eventos.application.use_cases.eventos.crear_evento import CrearEventoUseCase
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.exceptions.evento_exceptions import NombreDeEventoDuplicadoException
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento


class TestCrearEventoUseCase:
    """Nombre único + persistencia; la entidad valida ventana temporal (≥ duración mínima)."""

    def setup_method(self) -> None:
        self.mock_repo = MagicMock()
        self.use_case = CrearEventoUseCase(eventos_repo=self.mock_repo)

    def test_crear_evento_exitoso(self) -> None:
        self.mock_repo.validar_nombre_unico.return_value = False
        creado = Evento(
            nombre="PyCon",
            descripcion="Desc",
            fecha_inicio=datetime(2026, 6, 1, 10, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 14, 0, 0),
            capacidad_maxima=200,
            estado=EstadoEvento.PUBLICADO,
            organizador_id=7,
            id=99,
        )
        self.mock_repo.create.return_value = creado

        dto = CrearEventoInputDTO(
            nombre="PyCon",
            descripcion="Desc",
            fecha_inicio=datetime(2026, 6, 1, 10, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 14, 0, 0),
            capacidad_maxima=200,
            organizador_id=7,
        )

        out = self.use_case.execute(dto)

        assert out.id == 99
        assert out.nombre == "PyCon"
        assert out.organizador_id == 7
        self.mock_repo.create.assert_called_once()

    def test_nombre_duplicado_no_persiste(self) -> None:
        self.mock_repo.validar_nombre_unico.return_value = True

        dto = CrearEventoInputDTO(
            nombre="Duplicado",
            fecha_inicio=datetime(2026, 6, 1, 10, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 14, 0, 0),
            capacidad_maxima=50,
            organizador_id=1,
        )

        with pytest.raises(NombreDeEventoDuplicadoException):
            self.use_case.execute(dto)

        self.mock_repo.create.assert_not_called()
