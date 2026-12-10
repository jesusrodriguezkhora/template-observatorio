"""Qué hojas y columnas tiene cada MasterView y cómo se lee cada una.

Es la única pieza que hay que tocar si cambia una columna: el lector y las
comprobaciones trabajan a partir de esta configuración.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.excel import parsers as p
from app.models.actuaciones import GENERA_INGRESOS


@dataclass(frozen=True)
class Column:
    header: str
    parse: p.Parser
    required: bool = False
    field: str | None = None
    ref: str | None = None
    default: Any = None

    @property
    def name(self) -> str:
        """Nombre del campo en la base de datos (si difiere de la cabecera)."""
        return self.field or self.header


RowCheck = Callable[[dict[str, Any]], str | None]


@dataclass(frozen=True)
class Sheet:
    name: str
    columns: tuple[Column, ...]
    key: tuple[str, ...] = ()
    calculated: tuple[str, ...] = ()
    checks: tuple[RowCheck, ...] = ()
    # Columna con el nombre legible: las referencias a esta hoja aceptan el id
    # o este nombre (sin distinguir mayúsculas, tildes ni singular/plural).
    titles: str | None = None


@dataclass(frozen=True)
class Workbook:
    name: str
    title: str  # nombre del fichero al exportar, sin extensión
    sheets: tuple[Sheet, ...]


def dates_in_order(start: str, end: str) -> RowCheck:
    def check(row: dict[str, Any]) -> str | None:
        if row.get(start) and row.get(end) and row[end] < row[start]:
            return f"{end} es anterior a {start}"
        return None

    return check


def required_if(column: str, condition: str) -> RowCheck:
    """column es obligatorio cuando condition es Sí."""

    def check(row: dict[str, Any]) -> str | None:
        if row.get(condition) and row.get(column) is None:
            return f"{column} es obligatorio si {condition} es Sí"
        return None

    return check


def required(header: str, parse: p.Parser, **options) -> Column:
    return Column(header, parse, required=True, **options)


# --- Auxiliar -----------------------------------------------------------------

AUXILIAR = Workbook(
    "auxiliar",
    "MasterViewAuxiliar",
    (
        Sheet(
            "Temas",
            (
                required("id", p.text(10)),
                required("titulo", p.text(200)),
                Column("color1", p.hex_color()),
                Column("color2", p.hex_color()),
            ),
            key=("id",),
        ),
        Sheet(
            "Subtemas",
            (
                required("id", p.text(10)),
                required("id_tema", p.text(10), ref="Temas"),
                required("titulo", p.text(200)),
            ),
            key=("id",),
        ),
        Sheet(
            "AUE",
            (required("id", p.text(10)), required("descripcion", p.text(300))),
            key=("id",),
        ),
        Sheet(
            "ObjetivosDNSH",
            (
                required("id", p.text(10)),
                required("titulo", p.text(200)),
                required("etiqueta", p.text(50)),
            ),
            key=("id",),
        ),
        Sheet(
            "DocumentosDNSH",
            (
                required("id", p.text(10)),
                required("id_objetivo", p.text(10), ref="ObjetivosDNSH"),
                required("titulo", p.text(300)),
            ),
            key=("id",),
        ),
        Sheet(
            "TipoIIJJ",
            (
                required("id", p.text(10)),
                required("titulo", p.text(100)),
                Column("color", p.hex_color()),
            ),
            key=("id",),
            titles="titulo",
        ),
        Sheet(
            "EstadosActuacion",
            (
                required("id", p.text(10)),
                required("titulo", p.text(50)),
                Column("color", p.hex_color()),
            ),
            key=("id",),
            titles="titulo",
        ),
        Sheet(
            "EstadosIIJJ",
            (
                required("id", p.text(10)),
                required("titulo", p.text(50)),
                Column("color", p.hex_color()),
            ),
            key=("id",),
            titles="titulo",
        ),
        Sheet("Convocatorias", (required("id", p.text(50)),), key=("id",)),
        Sheet(
            "AgrupacionesPai",
            (
                required("id_actuacion_pai", p.text(10)),
                required("id_actuacion", p.text(10), ref="Actuaciones"),
            ),
            key=("id_actuacion_pai",),
        ),
    ),
)

# --- Proyectos ----------------------------------------------------------------

PROYECTOS = Workbook(
    "proyectos",
    "MasterViewProyectos",
    (
        Sheet(
            "Proyectos",
            (
                required("id", p.text(10)),
                required("nombre", p.text(200)),
                Column("nombre_corto", p.text(60)),
                required("tipo", p.text(20), field="tipo_proyecto"),
                required("programa", p.text(50)),
                required("descripcion", p.text(1500)),
                required("area", p.text(100), field="area_coordinadora"),
                required("convocatoria", p.text(50), ref="Convocatorias"),
                required("porcentaje_cofinanciacion", p.percent()),
                required("iva_financiable", p.boolean()),
                required("fecha_inicio", p.date_()),
                required("fecha_fin", p.date_()),
                Column("fecha_resolucion", p.date_()),
                Column("enlace_resolucion", p.text()),
                required("es_pai", p.boolean()),
            ),
            key=("id",),
            calculated=(
                "n_actuaciones",
                "n_iijj",
                "presupuesto_ejecutado",
                "presupuesto_solicitado",
                "presupuesto_concedido",
                "feder_solicitado",
                "feder_concedido",
                "presupuesto_adjudicado",
                "pendiente_justificar",
                "porcentaje_ejecucion",
            ),
            checks=(dates_in_order("fecha_inicio", "fecha_fin"),),
        ),
        Sheet(
            "Objetivos",
            (
                required("id_proyecto", p.text(10), ref="Proyectos"),
                required("orden", p.integer(min_value=1)),
                required("descripcion", p.text(1500)),
            ),
            key=("id_proyecto", "orden"),
        ),
        Sheet(
            "Hitos",
            (
                required("id_proyecto", p.text(10), ref="Proyectos"),
                required("titulo", p.text(200)),
                required("fecha_fin", p.date_()),
                required("descripcion", p.text(1500)),
            ),
        ),
        Sheet(
            "Documentos",
            (
                required("id_proyecto", p.text(10), ref="Proyectos"),
                required("titulo", p.text(200)),
                Column("enlace", p.text()),
            ),
        ),
    ),
)

# --- Actuaciones --------------------------------------------------------------

ACTUACIONES = Workbook(
    "actuaciones",
    "MasterViewActuaciones",
    (
        Sheet(
            "Actuaciones",
            (
                required("id", p.text(10)),
                required("id_proyecto", p.text(10), ref="Proyectos"),
                required("nombre", p.text(200)),
                required("estado", p.text(100), ref="EstadosActuacion"),
                Column("operacion_destacada", p.boolean(), default=False),
                Column("fecha_inicio", p.date_()),
                Column("fecha_fin", p.date_()),
                required("descripcion", p.text(1000)),
                required("presupuesto_solicitado", p.money()),
                required("presupuesto_concedido", p.money()),
                Column("otras_fuentes", p.boolean(), default=False),
                required("iva_financiable", p.boolean()),
                required("porcentaje_costes_indirectos", p.percent()),
                required("genera_ingresos", p.choice(GENERA_INGRESOS)),
                required("concejalia", p.text(300)),
                Column("temas", p.text_list(10), ref="Temas"),
                Column("subtemas", p.text_list(10), ref="Subtemas"),
                Column("aue", p.text_list(10), ref="AUE"),
            ),
            key=("id",),
            calculated=(
                "coste_total",
                "feder_solicitado",
                "feder_concedido",
                "importe_adjudicacion_pai",
                "ejecutado",
                "aportacion_municipal",
            ),
            checks=(dates_in_order("fecha_inicio", "fecha_fin"),),
        ),
        Sheet(
            "Ubicaciones",
            (
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("latitud", p.number(-90, 90)),
                required("longitud", p.number(-180, 180)),
            ),
        ),
        Sheet(
            "IndicadoresActuacion",
            (
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("codigo", p.text(20)),
                required("descripcion", p.text(500)),
                required("tipo", p.text(50)),
                required("meta", p.number()),
                required("unidad", p.text(50)),
                Column("real", p.number()),
            ),
            key=("id_actuacion", "codigo"),
        ),
        Sheet(
            "TipologiasActuacion",
            (
                required("id_dato", p.text(10)),
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("titulo", p.text(200)),
                required("tipo", p.text(200)),
                required("descripcion", p.text(1000)),
                required("importe", p.money()),
                Column("ambito_territorial", p.text(200)),
            ),
            key=("id_dato", "ambito_territorial"),
            calculated=("porcentaje",),
        ),
        Sheet(
            "CPActuacion",
            (
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("vida_util", p.boolean()),
                required("evaluacion", p.boolean()),
                Column("firmado", p.boolean()),
                Column("documento", p.text(200)),
            ),
            key=("id_actuacion",),
            checks=(required_if("firmado", "evaluacion"),),
        ),
        Sheet(
            "DNSHActuacion",
            (
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("subtipo", p.text(200)),
                Column("objetivos", p.text_list(10), ref="ObjetivosDNSH", default=[]),
            ),
            key=("id_actuacion", "subtipo"),
        ),
        Sheet(
            "OtrasFuentes",
            (
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("nombre", p.text(300)),
                required("financiacion", p.money()),
            ),
        ),
    ),
)

# --- Instrumentos jurídicos ---------------------------------------------------

IIJJ = Workbook(
    "iijj",
    "MasterViewIIJJ",
    (
        Sheet(
            "IIJJ",
            (
                required("id", p.text(10)),
                required("id_actuacion", p.text(10), ref="Actuaciones"),
                required("nombre", p.text(500)),
                required("tipo", p.text(100), ref="TipoIIJJ"),
                required("estado", p.text(100), ref="EstadosIIJJ"),
                Column("fecha_redaccion", p.date_()),
                Column("fecha_licitacion", p.date_()),
                Column("fecha_adjudicacion", p.date_()),
                Column("fecha_formalizado", p.date_()),
                Column("fecha_modificado", p.date_()),
                Column("fecha_finalizacion", p.date_()),
                Column("numero_expediente", p.text(30)),
                Column("descripcion", p.text(1000)),
                Column("enlace_placsp", p.text()),
                Column("fecha_inicio", p.date_()),
                Column("fecha_fin", p.date_()),
                Column("adjudicatario", p.text(200)),
                Column("ejecutado", p.money()),
                Column("importe_licitacion_con_iva", p.money()),
                Column("importe_adjudicacion_con_iva", p.money()),
                Column("importe_imputado_pai", p.money()),
            ),
            key=("id",),
            calculated=("duracion_meses",),
            checks=(dates_in_order("fecha_inicio", "fecha_fin"),),
        ),
        Sheet(
            "TipologiasIIJJ",
            (
                required("id_iijj", p.text(10), ref="IIJJ"),
                required("titulo", p.text(200)),
                required("tipo", p.text(200)),
                Column("importe", p.money()),
                Column("ambito_territorial", p.text(200)),
            ),
            key=("id_iijj", "tipo", "ambito_territorial"),
        ),
    ),
)

WORKBOOKS: tuple[Workbook, ...] = (AUXILIAR, PROYECTOS, ACTUACIONES, IIJJ)