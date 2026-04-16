"""
Tests de los DTOs de paginación.
"""

import pytest

from mis_eventos.application.dtos.pagination_dtos import (
    PaginatedOutputDTO,
    PaginationInputDTO,
    create_paginated_response,
)


class TestPaginationInputDTO:

    def test_valores_por_defecto(self):
        params = PaginationInputDTO()
        assert params.page == 1
        assert params.limit == 10

    def test_offset_pagina_1(self):
        params = PaginationInputDTO(page=1, limit=10)
        assert params.offset == 0

    def test_offset_pagina_3(self):
        params = PaginationInputDTO(page=3, limit=10)
        assert params.offset == 20

    def test_page_minimo_es_1(self):
        params = PaginationInputDTO(page=0, limit=10)
        assert params.page == 1

    def test_page_negativo_se_corrige(self):
        params = PaginationInputDTO(page=-5, limit=10)
        assert params.page == 1

    def test_limit_maximo_es_100(self):
        params = PaginationInputDTO(page=1, limit=500)
        assert params.limit == 100

    def test_limit_minimo_es_1(self):
        params = PaginationInputDTO(page=1, limit=0)
        assert params.limit == 1


class TestPaginatedOutputDTO:

    def test_pages_calcula_correctamente(self):
        result = PaginatedOutputDTO(
            items=["a", "b", "c"],
            total=25,
            page=1,
            limit=10,
        )
        assert result.pages == 3  # 25/10 = 2.5 → 3

    def test_pages_con_total_exacto(self):
        result = PaginatedOutputDTO(
            items=["a"],
            total=30,
            page=1,
            limit=10,
        )
        assert result.pages == 3  # 30/10 = 3 exacto

    def test_pages_con_total_cero(self):
        result = PaginatedOutputDTO(
            items=[],
            total=0,
            page=1,
            limit=10,
        )
        assert result.pages == 1  # mínimo 1 página

    def test_has_previous_en_pagina_1(self):
        result = PaginatedOutputDTO(items=[], total=50, page=1, limit=10)
        assert result.has_previous is False

    def test_has_previous_en_pagina_2(self):
        result = PaginatedOutputDTO(items=[], total=50, page=2, limit=10)
        assert result.has_previous is True

    def test_has_next_en_ultima_pagina(self):
        result = PaginatedOutputDTO(items=[], total=50, page=5, limit=10)
        assert result.has_next is False

    def test_has_next_en_pagina_intermedia(self):
        result = PaginatedOutputDTO(items=[], total=50, page=3, limit=10)
        assert result.has_next is True


class TestCreatePaginatedResponse:

    def test_crea_respuesta_correctamente(self):
        pagination = PaginationInputDTO(page=2, limit=5)
        items = ["item1", "item2", "item3"]

        result = create_paginated_response(items, total=13, pagination=pagination)

        assert result.items == items
        assert result.total == 13
        assert result.page == 2
        assert result.limit == 5
        assert result.pages == 3
        assert result.has_previous is True
        assert result.has_next is True
