from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.actuaciones import Actuacion
from app.models.base import Base, ControlColumns, iso_date, max_length, not_negative

IMPORTES = (
    "importe_licitacion_sin_iva",
    "importe_licitacion_con_iva",
    "importe_adjudicacion_sin_iva",
    "importe_adjudicacion_con_iva",
    "importe_imputado_pai",
)

FECHAS = (
    "fecha_inicio",
    "fecha_fin",
    "fecha_redaccion",
    "fecha_licitacion",
    "fecha_adjudicacion",
    "fecha_formalizado",
    "fecha_ejecucion",
    "fecha_modificado",
    "fecha_finalizacion",
)


class Iijj(ControlColumns, Base):
    __tablename__ = "iijj"
    __table_args__ = (
        max_length("id", 10),
        max_length("nombre", 200),
        max_length("numero_expediente", 30),
        max_length("descripcion", 1000),
        max_length("adjudicatario", 200),
        *(not_negative(importe) for importe in IMPORTES),
        not_negative("duracion_meses"),
        *(iso_date(fecha) for fecha in FECHAS),
        CheckConstraint("fecha_fin >= fecha_inicio", name="fechas_ordenadas"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    id_actuacion: Mapped[str] = mapped_column(
        ForeignKey("actuaciones.id", ondelete="CASCADE"), index=True
    )
    nombre: Mapped[str]
    tipo: Mapped[str] = mapped_column(
        ForeignKey("tipos_iijj.id", ondelete="RESTRICT"), index=True
    )
    estado: Mapped[str] = mapped_column(
        ForeignKey("estados_iijj.id", ondelete="RESTRICT"), index=True
    )
    numero_expediente: Mapped[str]
    descripcion: Mapped[str]
    enlace_placsp: Mapped[str | None]
    fecha_inicio: Mapped[date | None]
    fecha_fin: Mapped[date | None]
    adjudicatario: Mapped[str | None]

    # Importes en céntimos. importe_imputado_pai: solo proyectos PAI.
    importe_licitacion_sin_iva: Mapped[int | None]
    importe_licitacion_con_iva: Mapped[int | None]
    importe_adjudicacion_sin_iva: Mapped[int | None]
    importe_adjudicacion_con_iva: Mapped[int | None]
    importe_imputado_pai: Mapped[int | None]

    # Fechas de cada paso de la tramitación.
    fecha_redaccion: Mapped[date | None]
    fecha_licitacion: Mapped[date | None]
    fecha_adjudicacion: Mapped[date | None]
    fecha_formalizado: Mapped[date | None]
    fecha_ejecucion: Mapped[date | None]
    fecha_modificado: Mapped[date | None]
    fecha_finalizacion: Mapped[date | None]

    # Calculado (fase C4): meses entre fecha_inicio y fecha_fin.
    duracion_meses: Mapped[int | None]

    actuacion: Mapped[Actuacion] = relationship(back_populates="iijj")
    tipologias: Mapped[list["TipologiaIijj"]] = relationship(
        order_by="TipologiaIijj.id_dato",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class TipologiaIijj(ControlColumns, Base):
    __tablename__ = "tipologias_iijj"
    __table_args__ = (
        max_length("id_dato", 10),
        max_length("titulo", 200),
        max_length("tipo", 200),
        max_length("descripcion", 1000),
        not_negative("importe"),
    )

    id_iijj: Mapped[str] = mapped_column(
        ForeignKey("iijj.id", ondelete="CASCADE"), primary_key=True
    )
    id_dato: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str]
    tipo: Mapped[str]
    descripcion: Mapped[str]
    importe: Mapped[int]