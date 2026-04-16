"""
Modelo SQLAlchemy: Sesion

Representa la tabla 'sesiones' en PostgreSQL.
Una sesión pertenece a un evento y tiene ponente, horarios y sala.
"""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from mis_eventos.infrastructure.database.session import Base


class SesionModel(Base):
    __tablename__ = "sesiones"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=False)
    nombre = Column(String(200), nullable=False)
    ponente = Column(String(150), nullable=False)
    hora_inicio = Column(DateTime, nullable=False)
    hora_fin = Column(DateTime, nullable=False)
    capacidad_maxima = Column(Integer, nullable=False)
    sala = Column(String(100), nullable=False)
    capacidad_actual = Column(Integer, nullable=False, server_default="0")

    # Relaciones
    evento = relationship("EventoModel", back_populates="sesiones")

    def __repr__(self) -> str:
        return f"<Sesion(id={self.id}, nombre='{self.nombre}', sala='{self.sala}')>"
