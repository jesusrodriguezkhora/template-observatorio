import re

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import (
    Base,
    ControlColumns,
    boolean,
    iso_date,
    max_length,
    not_negative,
)

if TYPE_CHECKING:
    from app.models.actuaciones import Actuacion
    from app.models.catalogos import Aue, Subtema, Tema

# Importes calculados a partir de las actuaciones y sus IIJJ, en céntimos.
IMPORTES_CALCULADOS = (
    "presupuesto_ejecutado",
    "presupuesto_solicitado",
    "presupuesto_concedido",
    "feder_solicitado",
    "feder_concedido",
    "presupuesto_adjudicado",
)


def _orden_natural(id_: str) -> list:
    """Ordena los ids con números por su valor: OE2 antes que OE10."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", id_)]


class Proyecto(ControlColumns, Base):
    __tablename__ = "proyectos"
    __table_args__ = (
        max_length("id", 10),
        max_length("nombre", 200),
        max_length("programa", 50),
        max_length("tipo_proyecto", 20),
        max_length("nombre_corto", 60),
        max_length("area_coordinadora", 100),
        max_length("descripcion", 1500),
        boolean("es_pai"),
        boolean("iva_financiable"),
        CheckConstraint(
            "porcentaje_cofinanciacion BETWEEN 0 AND 100",
            name="porcentaje_cofinanciacion_range",
        ),
        *(not_negative(importe) for importe in IMPORTES_CALCULADOS),
        not_negative("n_actuaciones"),
        not_negative("n_iijj"),
        not_negative("porcentaje_ejecucion"),
        iso_date("fecha_inicio"),
        iso_date("fecha_fin"),
        iso_date("fecha_resolucion"),
        CheckConstraint("fecha_fin >= fecha_inicio", name="fechas_ordenadas"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    nombre: Mapped[str]
    programa: Mapped[str]
    tipo_proyecto: Mapped[str]
    es_pai: Mapped[bool]
    nombre_corto: Mapped[str | None]
    porcentaje_cofinanciacion: Mapped[float]
    area_coordinadora: Mapped[str]
    descripcion: Mapped[str]
    convocatoria: Mapped[str] = mapped_column(
        ForeignKey("convocatorias.id", ondelete="RESTRICT"), index=True
    )
    iva_financiable: Mapped[bool]
    fecha_inicio: Mapped[date]
    fecha_fin: Mapped[date]
    fecha_resolucion: Mapped[date | None]
    enlace_resolucion: Mapped[str | None]

    # Calculados: no se cargan del Excel, los rellena el recálculo (fase C4).
    n_actuaciones: Mapped[int] = mapped_column(default=0)
    n_iijj: Mapped[int] = mapped_column(default=0)
    presupuesto_ejecutado: Mapped[int] = mapped_column(default=0)
    presupuesto_solicitado: Mapped[int] = mapped_column(default=0)
    presupuesto_concedido: Mapped[int] = mapped_column(default=0)
    feder_solicitado: Mapped[int] = mapped_column(default=0)
    feder_concedido: Mapped[int] = mapped_column(default=0)
    presupuesto_adjudicado: Mapped[int] = mapped_column(default=0)
    pendiente_justificar: Mapped[int] = mapped_column(default=0)
    porcentaje_ejecucion: Mapped[float] = mapped_column(default=0)

    objetivos: Mapped[list["ObjetivoProyecto"]] = relationship(
        back_populates="proyecto",
        order_by="ObjetivoProyecto.orden",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    hitos: Mapped[list["HitoProyecto"]] = relationship(
        back_populates="proyecto",
        order_by="HitoProyecto.fecha_fin",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    documentos: Mapped[list["DocumentoProyecto"]] = relationship(
        back_populates="proyecto",
        order_by="DocumentoProyecto.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    actuaciones: Mapped[list["Actuacion"]] = relationship(
        back_populates="proyecto",
        order_by="Actuacion.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    
    # Lo que el proyecto reúne de sus actuaciones (sin repetir, por id). Para
    # la ficha: hay que cargar actuaciones con estas relaciones.
    def _de_actuaciones(self, relacion: str) -> list:
        unicos = {
            item.id: item
            for actuacion in self.actuaciones
            for item in getattr(actuacion, relacion)
        }
        return [unicos[id_] for id_ in sorted(unicos, key=_orden_natural)]

    @property
    def temas(self) -> list["Tema"]:
        return self._de_actuaciones("temas")

    @property
    def subtemas(self) -> list["Subtema"]:
        return self._de_actuaciones("subtemas")

    @property
    def aue(self) -> list["Aue"]:
        return self._de_actuaciones("aue")

    @property
    def tipologias(self) -> list[dict]:
        """Tipologías de sus actuaciones por id_dato: los ámbitos se suman."""
        por_dato: dict[str, dict] = {}
        for actuacion in self.actuaciones:
            for tipologia in actuacion.tipologias:
                dato = por_dato.setdefault(
                    tipologia.id_dato,
                    {
                        "id_dato": tipologia.id_dato,
                        "titulo": tipologia.titulo,
                        "importe": 0,
                    },
                )
                dato["importe"] += tipologia.importe
        return [por_dato[id_dato] for id_dato in sorted(por_dato, key=_orden_natural)]


class ObjetivoProyecto(ControlColumns, Base):
    __tablename__ = "objetivos_proyecto"
    __table_args__ = (
        max_length("descripcion", 1500),
        CheckConstraint("orden >= 1", name="orden_positive"),
    )

    id_proyecto: Mapped[str] = mapped_column(
        ForeignKey("proyectos.id", ondelete="CASCADE"), primary_key=True
    )
    orden: Mapped[int] = mapped_column(primary_key=True)
    descripcion: Mapped[str]

    proyecto: Mapped[Proyecto] = relationship(back_populates="objetivos")


class HitoProyecto(ControlColumns, Base):
    __tablename__ = "hitos_proyecto"
    __table_args__ = (
        max_length("titulo", 200),
        max_length("descripcion", 1500),
        iso_date("fecha_fin"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    id_proyecto: Mapped[str] = mapped_column(
        ForeignKey("proyectos.id", ondelete="CASCADE"), index=True
    )
    titulo: Mapped[str]
    fecha_fin: Mapped[date]
    descripcion: Mapped[str]

    proyecto: Mapped[Proyecto] = relationship(back_populates="hitos")


class DocumentoProyecto(ControlColumns, Base):
    __tablename__ = "documentos_proyecto"
    __table_args__ = (max_length("titulo", 200),)

    id: Mapped[int] = mapped_column(primary_key=True)
    id_proyecto: Mapped[str] = mapped_column(
        ForeignKey("proyectos.id", ondelete="CASCADE"), index=True
    )
    titulo: Mapped[str]
    enlace: Mapped[str | None]

    proyecto: Mapped[Proyecto] = relationship(back_populates="documentos")