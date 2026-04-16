"""
Modelo SQLAlchemy: Usuario

Este es el modelo de INFRAESTRUCTURA (no es la entidad de dominio).
Representa la tabla 'usuarios' en PostgreSQL.
SQLAlchemy usa este modelo para generar SQL automáticamente.
"""

from sqlalchemy import Boolean, Column, Enum, Integer, String
from sqlalchemy.orm import relationship

from mis_eventos.domain.value_objects.rol_usuario import RolUsuario
from mis_eventos.infrastructure.database.session import Base


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    nombre = Column(String(150), nullable=False)
    rol = Column(Enum(RolUsuario), default=RolUsuario.ASISTENTE, nullable=False)
    activo = Column(Boolean, default=True, nullable=False)
    numero_eventos = Column(Integer, default=1, nullable=False)

    # Relaciones: un usuario puede organizar muchos eventos
    eventos_organizados = relationship(
        "EventoModel", back_populates="organizador", cascade="all, delete-orphan"
    )
    registros = relationship(
        "RegistroModel", back_populates="usuario", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Usuario(id={self.id}, email='{self.email}', rol={self.rol})>"
