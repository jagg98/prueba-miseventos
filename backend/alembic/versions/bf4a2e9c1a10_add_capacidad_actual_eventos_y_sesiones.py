"""add capacidad_actual a eventos y sesiones

Revision ID: bf4a2e9c1a10
Revises: d35e21828d35
Create Date: 2026-04-15

- Añade columna capacidad_actual (ocupación actual) en eventos y sesiones.
- Rellena eventos desde conteo de registros.
- Rellena sesiones desde conteo en asistencias_sesiones si esa tabla existe.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect, text


revision: str = "bf4a2e9c1a10"
down_revision: Union[str, Sequence[str], None] = "d35e21828d35"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "eventos",
        sa.Column(
            "capacidad_actual",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
    )
    op.add_column(
        "sesiones",
        sa.Column(
            "capacidad_actual",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
    )

    # Sincronizar con datos existentes
    op.execute(
        text(
            """
            UPDATE eventos
            SET capacidad_actual = (
                SELECT COUNT(*)::integer FROM registros r
                WHERE r.evento_id = eventos.id
            )
            """
        )
    )

    conn = op.get_bind()
    inspector = inspect(conn)
    tables = inspector.get_table_names()
    if "asistencias_sesiones" in tables:
        op.execute(
            text(
                """
                UPDATE sesiones
                SET capacidad_actual = (
                    SELECT COUNT(*)::integer
                    FROM asistencias_sesiones a
                    WHERE a.sesion_id = sesiones.id
                )
                """
            )
        )


def downgrade() -> None:
    op.drop_column("sesiones", "capacidad_actual")
    op.drop_column("eventos", "capacidad_actual")
