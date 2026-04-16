"""
Modelo SQLAlchemy: AsistenciaSesion

Representa la tabla 'asistencias_sesiones' en PostgreSQL.
Es la tabla intermedia que conecta usuarios con sesiones.
"""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import relationship

from mis_eventos.infrastructure.database.session import Base


class AsistenciaSesionModel(Base):
    __tablename__ = "asistencias_sesiones"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    sesion_id = Column(Integer, ForeignKey("sesiones.id"), nullable=False)
    fecha_registro = Column(DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("usuario_id", "sesion_id", name="uq_usuario_sesion"),
    )

    usuario = relationship("UsuarioModel")
    sesion = relationship("SesionModel")

    def __repr__(self) -> str:
        return f"<AsistenciaSesion(usuario_id={self.usuario_id}, sesion_id={self.sesion_id})>"
