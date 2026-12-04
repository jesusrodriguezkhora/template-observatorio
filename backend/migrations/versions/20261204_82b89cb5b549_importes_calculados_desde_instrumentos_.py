"""importes calculados desde instrumentos juridicos

Actuaciones: coste_total, feder_solicitado, feder_concedido y ejecutado pasan a
ser calculados (mismas columnas); se añade importe_adjudicacion_pai y se quita
coste_subvencionable. IIJJ: se quitan los importes sin IVA y se añade
ejecutado. Después de migrar hay que recalcular (docker-entrypoint.sh lo hace).

Revision ID: 82b89cb5b549
Revises: 8ed9be8e0b01
Create Date: 2026-12-04 12:59:41.285983
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "82b89cb5b549"
down_revision: str | None = "8ed9be8e0b01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# SQLite reconstruye la tabla al quitar una columna: antes hay que quitar el
# CHECK que la usa, o la tabla nueva no se puede crear.


def upgrade() -> None:
    with op.batch_alter_table("actuaciones", schema=None) as batch_op:
        batch_op.drop_constraint(
            op.f("ck_actuaciones_coste_subvencionable_not_negative"), type_="check"
        )
        batch_op.drop_column("coste_subvencionable")
        batch_op.add_column(
            sa.Column("importe_adjudicacion_pai", sa.Integer(), nullable=True)
        )
        batch_op.create_check_constraint(
            op.f("ck_actuaciones_importe_adjudicacion_pai_not_negative"),
            "importe_adjudicacion_pai >= 0",
        )

    with op.batch_alter_table("iijj", schema=None) as batch_op:
        batch_op.drop_constraint(
            op.f("ck_iijj_importe_licitacion_sin_iva_not_negative"), type_="check"
        )
        batch_op.drop_constraint(
            op.f("ck_iijj_importe_adjudicacion_sin_iva_not_negative"), type_="check"
        )
        batch_op.drop_column("importe_licitacion_sin_iva")
        batch_op.drop_column("importe_adjudicacion_sin_iva")
        batch_op.add_column(sa.Column("ejecutado", sa.Integer(), nullable=True))
        batch_op.create_check_constraint(
            op.f("ck_iijj_ejecutado_not_negative"), "ejecutado >= 0"
        )


def downgrade() -> None:
    with op.batch_alter_table("iijj", schema=None) as batch_op:
        batch_op.drop_constraint(op.f("ck_iijj_ejecutado_not_negative"), type_="check")
        batch_op.drop_column("ejecutado")
        batch_op.add_column(
            sa.Column("importe_licitacion_sin_iva", sa.Integer(), nullable=True)
        )
        batch_op.add_column(
            sa.Column("importe_adjudicacion_sin_iva", sa.Integer(), nullable=True)
        )
        batch_op.create_check_constraint(
            op.f("ck_iijj_importe_licitacion_sin_iva_not_negative"),
            "importe_licitacion_sin_iva >= 0",
        )
        batch_op.create_check_constraint(
            op.f("ck_iijj_importe_adjudicacion_sin_iva_not_negative"),
            "importe_adjudicacion_sin_iva >= 0",
        )

    with op.batch_alter_table("actuaciones", schema=None) as batch_op:
        batch_op.drop_constraint(
            op.f("ck_actuaciones_importe_adjudicacion_pai_not_negative"),
            type_="check",
        )
        batch_op.drop_column("importe_adjudicacion_pai")
        # Sin dato de origen: se rellena con 0 para poder volver a NOT NULL.
        batch_op.add_column(
            sa.Column(
                "coste_subvencionable",
                sa.Integer(),
                nullable=False,
                server_default="0",
            )
        )
        batch_op.create_check_constraint(
            op.f("ck_actuaciones_coste_subvencionable_not_negative"),
            "coste_subvencionable >= 0",
        )