"""tipologias y campos opcionales

- iijj: nombre hasta 500; numero_expediente y descripcion opcionales; se quita
  fecha_ejecucion.
- cp_actuacion: firmado opcional.
- dnsh_actuacion: subtipo hasta 200.
- tipologias_actuacion: clave id automática (id_dato puede repetirse si la
  actuación se reparte en varios ámbitos territoriales).
- tipologias_iijj: clave id automática; sin id_dato ni descripcion; con
  ambito_territorial; importe opcional.

Revision ID: 3c5e9a1d7f20
Revises: 82b89cb5b549
Create Date: 2026-12-10 10:30:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "3c5e9a1d7f20"
down_revision: str | None = "82b89cb5b549"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# SQLite no sabe cambiar un CHECK ni la clave primaria de una tabla: el modo
# batch (y las tipologías, a mano) crean una tabla nueva y copian los datos.


def _control_columns() -> list:
    return [
        sa.Column("actualizado_en", sa.DateTime(), nullable=False),
        sa.Column("actualizado_por", sa.Integer(), nullable=True),
    ]


def _tipologias_actuacion(name: str) -> None:
    op.create_table(
        name,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("id_dato", sa.String(), nullable=False),
        sa.Column("id_actuacion", sa.String(), nullable=False),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("descripcion", sa.String(), nullable=False),
        sa.Column("importe", sa.Integer(), nullable=False),
        sa.Column("ambito_territorial", sa.String(), nullable=True),
        sa.Column("porcentaje", sa.Double(), nullable=False),
        *_control_columns(),
        sa.CheckConstraint(
            "importe >= 0", name=op.f("ck_tipologias_actuacion_importe_not_negative")
        ),
        sa.CheckConstraint(
            "length(ambito_territorial) <= 200",
            name=op.f("ck_tipologias_actuacion_ambito_territorial_max_length"),
        ),
        sa.CheckConstraint(
            "length(descripcion) <= 1000",
            name=op.f("ck_tipologias_actuacion_descripcion_max_length"),
        ),
        sa.CheckConstraint(
            "length(id_dato) <= 10",
            name=op.f("ck_tipologias_actuacion_id_dato_max_length"),
        ),
        sa.CheckConstraint(
            "length(tipo) <= 200", name=op.f("ck_tipologias_actuacion_tipo_max_length")
        ),
        sa.CheckConstraint(
            "length(titulo) <= 200",
            name=op.f("ck_tipologias_actuacion_titulo_max_length"),
        ),
        sa.CheckConstraint(
            "porcentaje >= 0",
            name=op.f("ck_tipologias_actuacion_porcentaje_not_negative"),
        ),
        sa.ForeignKeyConstraint(
            ["actualizado_por"],
            ["usuarios.id"],
            name=op.f("fk_tipologias_actuacion_actualizado_por_usuarios"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["id_actuacion"],
            ["actuaciones.id"],
            name=op.f("fk_tipologias_actuacion_id_actuacion_actuaciones"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_tipologias_actuacion")),
    )


def _tipologias_iijj(name: str) -> None:
    op.create_table(
        name,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("id_iijj", sa.String(), nullable=False),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("importe", sa.Integer(), nullable=True),
        sa.Column("ambito_territorial", sa.String(), nullable=True),
        *_control_columns(),
        sa.CheckConstraint(
            "importe >= 0", name=op.f("ck_tipologias_iijj_importe_not_negative")
        ),
        sa.CheckConstraint(
            "length(ambito_territorial) <= 200",
            name=op.f("ck_tipologias_iijj_ambito_territorial_max_length"),
        ),
        sa.CheckConstraint(
            "length(tipo) <= 200", name=op.f("ck_tipologias_iijj_tipo_max_length")
        ),
        sa.CheckConstraint(
            "length(titulo) <= 200", name=op.f("ck_tipologias_iijj_titulo_max_length")
        ),
        sa.ForeignKeyConstraint(
            ["actualizado_por"],
            ["usuarios.id"],
            name=op.f("fk_tipologias_iijj_actualizado_por_usuarios"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["id_iijj"],
            ["iijj.id"],
            name=op.f("fk_tipologias_iijj_id_iijj_iijj"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_tipologias_iijj")),
    )


def upgrade() -> None:
    with op.batch_alter_table("iijj", schema=None) as batch_op:
        batch_op.drop_constraint(op.f("ck_iijj_nombre_max_length"), type_="check")
        batch_op.create_check_constraint(
            op.f("ck_iijj_nombre_max_length"), "length(nombre) <= 500"
        )
        batch_op.alter_column(
            "numero_expediente", existing_type=sa.String(), nullable=True
        )
        batch_op.alter_column("descripcion", existing_type=sa.String(), nullable=True)
        batch_op.drop_constraint(
            op.f("ck_iijj_fecha_ejecucion_iso_date"), type_="check"
        )
        batch_op.drop_column("fecha_ejecucion")

    with op.batch_alter_table("cp_actuacion", schema=None) as batch_op:
        batch_op.alter_column("firmado", existing_type=sa.Boolean(), nullable=True)

    with op.batch_alter_table("dnsh_actuacion", schema=None) as batch_op:
        batch_op.drop_constraint(
            op.f("ck_dnsh_actuacion_subtipo_max_length"), type_="check"
        )
        batch_op.create_check_constraint(
            op.f("ck_dnsh_actuacion_subtipo_max_length"), "length(subtipo) <= 200"
        )

    # Tipologías de actuación: id automático como clave, en el orden de id_dato.
    _tipologias_actuacion("_tipologias_actuacion_nueva")
    op.execute(
        "INSERT INTO _tipologias_actuacion_nueva (id_dato, id_actuacion, titulo, "
        "tipo, descripcion, importe, ambito_territorial, porcentaje, "
        "actualizado_en, actualizado_por) "
        "SELECT id_dato, id_actuacion, titulo, tipo, descripcion, importe, "
        "ambito_territorial, porcentaje, actualizado_en, actualizado_por "
        "FROM tipologias_actuacion ORDER BY id_dato"
    )
    op.drop_table("tipologias_actuacion")
    op.rename_table("_tipologias_actuacion_nueva", "tipologias_actuacion")
    op.create_index(
        op.f("ix_tipologias_actuacion_id_actuacion"),
        "tipologias_actuacion",
        ["id_actuacion"],
        unique=False,
    )
    op.create_index(
        op.f("ix_tipologias_actuacion_id_dato"),
        "tipologias_actuacion",
        ["id_dato"],
        unique=False,
    )

    # Tipologías de IIJJ: se conservan título, tipo e importe; el ámbito queda
    # vacío hasta la próxima carga.
    _tipologias_iijj("_tipologias_iijj_nueva")
    op.execute(
        "INSERT INTO _tipologias_iijj_nueva (id_iijj, titulo, tipo, importe, "
        "actualizado_en, actualizado_por) "
        "SELECT id_iijj, titulo, tipo, importe, actualizado_en, actualizado_por "
        "FROM tipologias_iijj ORDER BY id_iijj, id_dato"
    )
    op.drop_table("tipologias_iijj")
    op.rename_table("_tipologias_iijj_nueva", "tipologias_iijj")
    op.create_index(
        op.f("ix_tipologias_iijj_id_iijj"),
        "tipologias_iijj",
        ["id_iijj"],
        unique=False,
    )


def downgrade() -> None:
    # Tipologías de IIJJ: id_dato sale del id y la descripción queda vacía.
    op.create_table(
        "_tipologias_iijj_antigua",
        sa.Column("id_iijj", sa.String(), nullable=False),
        sa.Column("id_dato", sa.String(), nullable=False),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("descripcion", sa.String(), nullable=False),
        sa.Column("importe", sa.Integer(), nullable=False),
        *_control_columns(),
        sa.CheckConstraint(
            "importe >= 0", name=op.f("ck_tipologias_iijj_importe_not_negative")
        ),
        sa.CheckConstraint(
            "length(descripcion) <= 1000",
            name=op.f("ck_tipologias_iijj_descripcion_max_length"),
        ),
        sa.CheckConstraint(
            "length(id_dato) <= 10", name=op.f("ck_tipologias_iijj_id_dato_max_length")
        ),
        sa.CheckConstraint(
            "length(tipo) <= 200", name=op.f("ck_tipologias_iijj_tipo_max_length")
        ),
        sa.CheckConstraint(
            "length(titulo) <= 200", name=op.f("ck_tipologias_iijj_titulo_max_length")
        ),
        sa.ForeignKeyConstraint(
            ["actualizado_por"],
            ["usuarios.id"],
            name=op.f("fk_tipologias_iijj_actualizado_por_usuarios"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["id_iijj"],
            ["iijj.id"],
            name=op.f("fk_tipologias_iijj_id_iijj_iijj"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id_iijj", "id_dato", name=op.f("pk_tipologias_iijj")),
    )
    op.execute(
        "INSERT INTO _tipologias_iijj_antigua (id_iijj, id_dato, titulo, tipo, "
        "descripcion, importe, actualizado_en, actualizado_por) "
        "SELECT id_iijj, CAST(id AS TEXT), titulo, tipo, '', COALESCE(importe, 0), "
        "actualizado_en, actualizado_por FROM tipologias_iijj"
    )
    op.drop_table("tipologias_iijj")
    op.rename_table("_tipologias_iijj_antigua", "tipologias_iijj")

    # Tipologías de actuación: si un id_dato está en varios ámbitos, se queda
    # el primero (la clave vuelve a ser id_dato).
    op.create_table(
        "_tipologias_actuacion_antigua",
        sa.Column("id_dato", sa.String(), nullable=False),
        sa.Column("id_actuacion", sa.String(), nullable=False),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("descripcion", sa.String(), nullable=False),
        sa.Column("importe", sa.Integer(), nullable=False),
        sa.Column("ambito_territorial", sa.String(), nullable=True),
        sa.Column("porcentaje", sa.Double(), nullable=False),
        *_control_columns(),
        sa.CheckConstraint(
            "importe >= 0", name=op.f("ck_tipologias_actuacion_importe_not_negative")
        ),
        sa.CheckConstraint(
            "length(ambito_territorial) <= 200",
            name=op.f("ck_tipologias_actuacion_ambito_territorial_max_length"),
        ),
        sa.CheckConstraint(
            "length(descripcion) <= 1000",
            name=op.f("ck_tipologias_actuacion_descripcion_max_length"),
        ),
        sa.CheckConstraint(
            "length(id_dato) <= 10",
            name=op.f("ck_tipologias_actuacion_id_dato_max_length"),
        ),
        sa.CheckConstraint(
            "length(tipo) <= 200", name=op.f("ck_tipologias_actuacion_tipo_max_length")
        ),
        sa.CheckConstraint(
            "length(titulo) <= 200",
            name=op.f("ck_tipologias_actuacion_titulo_max_length"),
        ),
        sa.CheckConstraint(
            "porcentaje >= 0",
            name=op.f("ck_tipologias_actuacion_porcentaje_not_negative"),
        ),
        sa.ForeignKeyConstraint(
            ["actualizado_por"],
            ["usuarios.id"],
            name=op.f("fk_tipologias_actuacion_actualizado_por_usuarios"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["id_actuacion"],
            ["actuaciones.id"],
            name=op.f("fk_tipologias_actuacion_id_actuacion_actuaciones"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id_dato", name=op.f("pk_tipologias_actuacion")),
    )
    op.execute(
        "INSERT OR IGNORE INTO _tipologias_actuacion_antigua (id_dato, "
        "id_actuacion, titulo, tipo, descripcion, importe, ambito_territorial, "
        "porcentaje, actualizado_en, actualizado_por) "
        "SELECT id_dato, id_actuacion, titulo, tipo, descripcion, importe, "
        "ambito_territorial, porcentaje, actualizado_en, actualizado_por "
        "FROM tipologias_actuacion ORDER BY id"
    )
    op.drop_table("tipologias_actuacion")
    op.rename_table("_tipologias_actuacion_antigua", "tipologias_actuacion")
    op.create_index(
        op.f("ix_tipologias_actuacion_id_actuacion"),
        "tipologias_actuacion",
        ["id_actuacion"],
        unique=False,
    )

    with op.batch_alter_table("dnsh_actuacion", schema=None) as batch_op:
        batch_op.drop_constraint(
            op.f("ck_dnsh_actuacion_subtipo_max_length"), type_="check"
        )
        batch_op.create_check_constraint(
            op.f("ck_dnsh_actuacion_subtipo_max_length"), "length(subtipo) <= 10"
        )

    with op.batch_alter_table("cp_actuacion", schema=None) as batch_op:
        batch_op.alter_column("firmado", existing_type=sa.Boolean(), nullable=False)

    with op.batch_alter_table("iijj", schema=None) as batch_op:
        batch_op.add_column(sa.Column("fecha_ejecucion", sa.Date(), nullable=True))
        batch_op.create_check_constraint(
            op.f("ck_iijj_fecha_ejecucion_iso_date"),
            "fecha_ejecucion = date(fecha_ejecucion)",
        )
        batch_op.alter_column("descripcion", existing_type=sa.String(), nullable=False)
        batch_op.alter_column(
            "numero_expediente", existing_type=sa.String(), nullable=False
        )
        batch_op.drop_constraint(op.f("ck_iijj_nombre_max_length"), type_="check")
        batch_op.create_check_constraint(
            op.f("ck_iijj_nombre_max_length"), "length(nombre) <= 200"
        )