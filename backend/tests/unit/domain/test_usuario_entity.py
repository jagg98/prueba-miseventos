"""
Tests unitarios de la entidad Usuario.

Estos tests son PUROS — no usan base de datos ni FastAPI.
Prueban las reglas de negocio de la entidad.
"""

import pytest

from mis_eventos.domain.entities.usuario_entity import Usuario
from mis_eventos.domain.value_objects.rol_usuario import RolUsuario


class TestUsuarioEntity:

    def test_crear_usuario_con_valores_por_defecto(self):
        usuario = Usuario(
            email="alejandro@test.com",
            nombre="Alejandro",
            hashed_password="hashed123",
        )
        assert usuario.rol == RolUsuario.ASISTENTE
        assert usuario.activo is True
        assert usuario.id is None

    def test_es_admin_cuando_rol_es_admin(self):
        usuario = Usuario(
            email="admin@test.com",
            nombre="Admin",
            hashed_password="hashed",
            rol=RolUsuario.ADMIN,
        )
        assert usuario.es_admin() is True
        assert usuario.es_organizador() is False

    def test_es_organizador_cuando_rol_es_organizador(self):
        usuario = Usuario(
            email="org@test.com",
            nombre="Organizador",
            hashed_password="hashed",
            rol=RolUsuario.ORGANIZADOR,
        )
        assert usuario.es_organizador() is True
        assert usuario.es_admin() is False

    def test_puede_crear_eventos_organizador(self):
        usuario = Usuario(
            email="org@test.com",
            nombre="Org",
            hashed_password="hashed",
            rol=RolUsuario.ORGANIZADOR,
        )
        assert usuario.puede_crear_eventos() is True

    def test_puede_crear_eventos_admin(self):
        usuario = Usuario(
            email="admin@test.com",
            nombre="Admin",
            hashed_password="hashed",
            rol=RolUsuario.ADMIN,
        )
        assert usuario.puede_crear_eventos() is True

    def test_no_puede_crear_eventos_asistente(self):
        usuario = Usuario(
            email="asistente@test.com",
            nombre="Asistente",
            hashed_password="hashed",
            rol=RolUsuario.ASISTENTE,
        )
        assert usuario.puede_crear_eventos() is False

    def test_desactivar_usuario(self):
        usuario = Usuario(
            email="test@test.com",
            nombre="Test",
            hashed_password="hashed",
        )
        usuario.desactivar()
        assert usuario.activo is False

    def test_activar_usuario(self):
        usuario = Usuario(
            email="test@test.com",
            nombre="Test",
            hashed_password="hashed",
            activo=False,
        )
        usuario.activar()
        assert usuario.activo is True
