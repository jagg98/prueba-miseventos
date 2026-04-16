"""
Tests del caso de uso ListarEventosUseCase (filtro por rol + paginación delegada al repo).
"""

from datetime import datetime
from unittest.mock import MagicMock

from mis_eventos.application.dtos.pagination_dtos import PaginationInputDTO
from mis_eventos.application.use_cases.eventos.eventos import ListarEventosUseCase
from mis_eventos.domain.entities.evento_entity import Evento
from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.value_objects.estado_evento import EstadoEvento
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


class TestListarEventosUseCase:

    def setup_method(self) -> None:
        self.mock = MagicMock()
        self.uc = ListarEventosUseCase(evento_repo=self.mock)

    def test_asistente_solo_ve_filtro_publicados(self) -> None:
        ev = Evento(
            nombre="P",
            fecha_inicio=datetime(2026, 6, 1, 10, 0, 0),
            fecha_fin=datetime(2026, 6, 1, 14, 0, 0),
            capacidad_maxima=10,
            estado=EstadoEvento.PUBLICADO,
            organizador_id=1,
            id=1,
        )
        self.mock.list_paginated.return_value = [ev]
        self.mock.count.return_value = 1

        asistente = Usuario(
            email="u@test.com",
            nombre="U",
            hashed_password="x",
            rol=RolUsuario.ASISTENTE,
            id=5,
        )
        page = PaginationInputDTO(page=1, limit=10)

        self.uc.execute(page, asistente)

        self.mock.list_paginated.assert_called_once()
        assert self.mock.list_paginated.call_args.kwargs["solo_publicados"] is True
        assert self.mock.list_paginated.call_args.kwargs.get("nombre_contiene") is None
        self.mock.count.assert_called_once()
        assert self.mock.count.call_args.kwargs["solo_publicados"] is True
        assert self.mock.count.call_args.kwargs.get("nombre_contiene") is None

    def test_organizador_ve_todos_los_estados_en_repo(self) -> None:
        self.mock.list_paginated.return_value = []
        self.mock.count.return_value = 0
        org = Usuario(
            email="o@test.com",
            nombre="O",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=2,
        )
        self.uc.execute(PaginationInputDTO(page=2, limit=5), org)

        assert self.mock.list_paginated.call_args.kwargs["solo_publicados"] is False
        assert self.mock.list_paginated.call_args.kwargs["limit"] == 5
        assert self.mock.list_paginated.call_args.kwargs["offset"] == 5
        assert self.mock.list_paginated.call_args.kwargs.get("nombre_contiene") is None
        self.mock.count.assert_called_once()
        assert self.mock.count.call_args.kwargs["solo_publicados"] is False
        assert self.mock.count.call_args.kwargs.get("nombre_contiene") is None

    def test_busqueda_por_nombre_pasa_al_repositorio(self) -> None:
        self.mock.list_paginated.return_value = []
        self.mock.count.return_value = 0
        org = Usuario(
            email="o@test.com",
            nombre="O",
            hashed_password="x",
            rol=RolUsuario.ORGANIZADOR,
            id=2,
        )
        self.uc.execute(
            PaginationInputDTO(page=1, limit=10), org, nombre_contiene="Conf"
        )

        assert self.mock.list_paginated.call_args.kwargs["nombre_contiene"] == "Conf"
        assert self.mock.count.call_args.kwargs["nombre_contiene"] == "Conf"
