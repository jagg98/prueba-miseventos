"""
Modelo SQLAlchemy: Evento

Representa la tabla 'eventos' en PostgreSQL.
Incluye relaciones con Usuario (organizador), Sesiones y Registros.
"""

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from mis_eventos.domain.value_objects.estado_evento import EstadoEvento
from mis_eventos.infrastructure.database.session import Base


class EventoModel(Base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(200), nullable=False, index=True)
    descripcion = Column(Text, nullable=True)
    fecha_inicio = Column(DateTime, nullable=False)
    fecha_fin = Column(DateTime, nullable=False)
    capacidad_maxima = Column(Integer, nullable=False)
    estado = Column(Enum(EstadoEvento), default=EstadoEvento.BORRADOR, nullable=False)
    organizador_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    capacidad_actual = Column(Integer, nullable=False, server_default="0")

    # Relaciones
    organizador = relationship("UsuarioModel", back_populates="eventos_organizados")
    sesiones = relationship(
        "SesionModel", back_populates="evento", cascade="all, delete-orphan"
    )
    registros = relationship(
        "RegistroModel", back_populates="evento", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Evento(id={self.id}, nombre='{self.nombre}', estado={self.estado})>"
