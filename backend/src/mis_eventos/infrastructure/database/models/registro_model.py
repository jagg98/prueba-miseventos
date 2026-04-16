"""
Modelo SQLAlchemy: Registro

Representa la tabla 'registros' en PostgreSQL.
Es la tabla intermedia que conecta usuarios con eventos (asistencia).
"""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import relationship

from mis_eventos.infrastructure.database.session import Base


class RegistroModel(Base):
    __tablename__ = "registros"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=False)
    fecha_registro = Column(DateTime, server_default=func.now(), nullable=False)

    # Constraint: un usuario solo puede registrarse una vez por evento
    __table_args__ = (
        UniqueConstraint("usuario_id", "evento_id", name="uq_usuario_evento"),
    )

    # Relaciones
    usuario = relationship("UsuarioModel", back_populates="registros")
    evento = relationship("EventoModel", back_populates="registros")

    def __repr__(self) -> str:
        return f"<Registro(usuario_id={self.usuario_id}, evento_id={self.evento_id})>"
