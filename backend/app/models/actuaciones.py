from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Column,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Table,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.config import get_settings

from app.models.base import (
    Base,
    ControlColumns,
    boolean,
    iso_date,
    max_length,
    not_negative,
    one_of,
)
from app.models.catalogos import Aue, ObjetivoDnsh, Subtema, Tema
from app.models.proyectos import Proyecto
from app.services.alertas import Alerta, calcular_alertas

if TYPE_CHECKING:
    from app.models.iijj import Iijj

GENERA_INGRESOS = ("Sí", "No", "Por confirmar")

# Importes de la actuación, en céntimos (manuales y calculados).
IMPORTES = (
    "coste_total",
    "presupuesto_solicitado",
    "feder_solicitado",
    "presupuesto_concedido",
    "feder_concedido",
    "importe_adjudicacion_pai",
    "ejecutado",
)


def link_table(name: str, column: str, target: str) -> Table:
    """Tabla de relación pura entre una actuación y un catálogo."""
    return Table(
        name,
        Base.metadata,
        Column(
            "id_actuacion",
            ForeignKey("actuaciones.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        Column(
            column,
            ForeignKey(target, ondelete="RESTRICT"),
            primary_key=True,
            index=True,
        ),
    )


temas_actuacion = link_table("temas_actuacion", "id_tema", "temas.id")
subtemas_actuacion = link_table("subtemas_actuacion", "id_subtema", "subtemas.id")
aue_actuacion = link_table("aue_actuacion", "id_aue", "aue.id")


class Actuacion(ControlColumns, Base):
    __tablename__ = "actuaciones"
    __table_args__ = (
        max_length("id", 10),
        max_length("nombre", 200),
        max_length("descripcion", 1000),
        max_length("concejalia", 300),
        boolean("operacion_destacada"),
        boolean("otras_fuentes"),
        boolean("iva_financiable"),
        one_of("genera_ingresos", GENERA_INGRESOS),
        CheckConstraint(
            "porcentaje_costes_indirectos BETWEEN 0 AND 100",
            name="porcentaje_costes_indirectos_range",
        ),
        *(not_negative(importe) for importe in IMPORTES),
        iso_date("fecha_inicio"),
        iso_date("fecha_fin"),
        CheckConstraint("fecha_fin >= fecha_inicio", name="fechas_ordenadas"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    id_proyecto: Mapped[str] = mapped_column(
        ForeignKey("proyectos.id", ondelete="CASCADE"), index=True
    )
    nombre: Mapped[str]
    estado: Mapped[str] = mapped_column(
        ForeignKey("estados_actuacion.id", ondelete="RESTRICT"), index=True
    )
    operacion_destacada: Mapped[bool] = mapped_column(default=False)
    fecha_inicio: Mapped[date | None]
    fecha_fin: Mapped[date | None]
    descripcion: Mapped[str]
    presupuesto_solicitado: Mapped[int]
    presupuesto_concedido: Mapped[int]
    otras_fuentes: Mapped[bool] = mapped_column(default=False)
    iva_financiable: Mapped[bool]
    porcentaje_costes_indirectos: Mapped[float]
    genera_ingresos: Mapped[str]
    concejalia: Mapped[str]

    # Calculados (services/recalculo.py) a partir de los instrumentos jurídicos
    # y del porcentaje de cofinanciación del proyecto.
    coste_total: Mapped[int] = mapped_column(default=0)
    feder_solicitado: Mapped[int] = mapped_column(default=0)
    feder_concedido: Mapped[int] = mapped_column(default=0)
    ejecutado: Mapped[int] = mapped_column(default=0)
    # Solo proyectos PAI; vacío en el resto.
    importe_adjudicacion_pai: Mapped[int | None]
    # Solo con otras fuentes; vacío en el resto.
    aportacion_municipal: Mapped[int | None]

    proyecto: Mapped[Proyecto] = relationship(back_populates="actuaciones")
    ubicaciones: Mapped[list["UbicacionActuacion"]] = relationship(
        order_by="UbicacionActuacion.orden",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    temas: Mapped[list[Tema]] = relationship(
        secondary=temas_actuacion, order_by=Tema.id, passive_deletes=True
    )
    subtemas: Mapped[list[Subtema]] = relationship(
        secondary=subtemas_actuacion, order_by=Subtema.id, passive_deletes=True
    )
    aue: Mapped[list[Aue]] = relationship(
        secondary=aue_actuacion, order_by=Aue.id, passive_deletes=True
    )
    indicadores: Mapped[list["IndicadorActuacion"]] = relationship(
        order_by="IndicadorActuacion.codigo",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    tipologias: Mapped[list["TipologiaActuacion"]] = relationship(
        order_by="TipologiaActuacion.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    climate_proofing: Mapped["ClimateProofingActuacion | None"] = relationship(
        cascade="all, delete-orphan", passive_deletes=True
    )
    dnsh: Mapped[list["DnshActuacion"]] = relationship(
        order_by="DnshActuacion.subtipo",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    otras_fuentes_detalle: Mapped[list["OtraFuenteActuacion"]] = relationship(
        order_by="OtraFuenteActuacion.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    agrupaciones_pai: Mapped[list["AgrupacionPai"]] = relationship(
        order_by="AgrupacionPai.id_actuacion_pai",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    # Para la ficha: hay que cargar otras_fuentes_detalle y proyecto.hitos.
    @property
    def alertas(self) -> list[Alerta]:
        return calcular_alertas(self, date.today(), get_settings())
    # Suma de otras_fuentes_detalle. Para la ficha: hay que cargar la relación.
    @property
    def importe_otras_fuentes(self) -> int:
        return sum(fuente.financiacion for fuente in self.otras_fuentes_detalle)
    
    iijj: Mapped[list["Iijj"]] = relationship(
        back_populates="actuacion",
        order_by="Iijj.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


def actuacion_fk(primary_key: bool = True):
    """Clave foránea a la actuación: las hijas se borran con ella."""
    return mapped_column(
        ForeignKey("actuaciones.id", ondelete="CASCADE"),
        primary_key=primary_key,
        index=not primary_key,
    )


class UbicacionActuacion(ControlColumns, Base):
    __tablename__ = "ubicaciones_actuacion"
    __table_args__ = (
        CheckConstraint("orden >= 1", name="orden_positive"),
        CheckConstraint("latitud BETWEEN -90 AND 90", name="latitud_range"),
        CheckConstraint("longitud BETWEEN -180 AND 180", name="longitud_range"),
    )

    id_actuacion: Mapped[str] = actuacion_fk()
    orden: Mapped[int] = mapped_column(primary_key=True)
    latitud: Mapped[float]
    longitud: Mapped[float]


class IndicadorActuacion(ControlColumns, Base):
    __tablename__ = "indicadores_actuacion"
    __table_args__ = (
        max_length("codigo", 20),
        max_length("descripcion", 500),
        max_length("tipo", 50),
        max_length("unidad", 50),
    )

    id_actuacion: Mapped[str] = actuacion_fk()
    codigo: Mapped[str] = mapped_column(String, primary_key=True)
    descripcion: Mapped[str]
    tipo: Mapped[str]
    meta: Mapped[float]
    unidad: Mapped[str]
    real: Mapped[float | None]


class TipologiaActuacion(ControlColumns, Base):
    __tablename__ = "tipologias_actuacion"
    __table_args__ = (
        max_length("id_dato", 10),
        max_length("titulo", 200),
        max_length("tipo", 200),
        max_length("descripcion", 1000),
        max_length("ambito_territorial", 200),
        not_negative("importe"),
        not_negative("porcentaje"),
    )

    # Una actuación PAI (id_dato) puede repartirse en varios ámbitos
    # territoriales: en el Excel no se repite id_dato + ambito_territorial. El id
    # lo pone la base de datos porque ambito_territorial puede ir vacío.
    id: Mapped[int] = mapped_column(primary_key=True)
    id_dato: Mapped[str] = mapped_column(String, index=True)
    id_actuacion: Mapped[str] = actuacion_fk(primary_key=False)
    titulo: Mapped[str]
    tipo: Mapped[str]
    descripcion: Mapped[str]
    importe: Mapped[int]
    ambito_territorial: Mapped[str | None]

    # Calculado (fase C4): importe / presupuesto_solicitado de la actuación × 100.
    porcentaje: Mapped[float] = mapped_column(default=0)


class ClimateProofingActuacion(ControlColumns, Base):
    __tablename__ = "cp_actuacion"
    __table_args__ = (
        boolean("vida_util"),
        boolean("evaluacion"),
        boolean("firmado"),
        max_length("documento", 200),
    )

    id_actuacion: Mapped[str] = actuacion_fk()
    vida_util: Mapped[bool]
    evaluacion: Mapped[bool]
    # Obligatorio si evaluacion es Sí (lo comprueba la validación del Excel).
    firmado: Mapped[bool | None]
    documento: Mapped[str | None]


dnsh_objetivos_actuacion = Table(
    "dnsh_objetivos_actuacion",
    Base.metadata,
    Column("id_actuacion", String, primary_key=True),
    Column("subtipo", String, primary_key=True),
    Column(
        "id_objetivo",
        ForeignKey("objetivos_dnsh.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    ),
    ForeignKeyConstraint(
        ["id_actuacion", "subtipo"],
        ["dnsh_actuacion.id_actuacion", "dnsh_actuacion.subtipo"],
        ondelete="CASCADE",
    ),
)


class DnshActuacion(ControlColumns, Base):
    __tablename__ = "dnsh_actuacion"
    __table_args__ = (max_length("subtipo", 200),)

    id_actuacion: Mapped[str] = actuacion_fk()
    subtipo: Mapped[str] = mapped_column(String, primary_key=True)

    objetivos: Mapped[list[ObjetivoDnsh]] = relationship(
        secondary=dnsh_objetivos_actuacion,
        order_by=ObjetivoDnsh.id,
        passive_deletes=True,
    )


class OtraFuenteActuacion(ControlColumns, Base):
    __tablename__ = "otras_fuentes_actuacion"
    __table_args__ = (max_length("nombre", 300), not_negative("financiacion"))

    id: Mapped[int] = mapped_column(primary_key=True)
    id_actuacion: Mapped[str] = actuacion_fk(primary_key=False)
    nombre: Mapped[str]
    financiacion: Mapped[int]


class AgrupacionPai(ControlColumns, Base):
    __tablename__ = "agrupaciones_pai"
    __table_args__ = (max_length("id_actuacion_pai", 10),)

    id_actuacion_pai: Mapped[str] = mapped_column(String, primary_key=True)
    id_actuacion: Mapped[str] = actuacion_fk(primary_key=False)