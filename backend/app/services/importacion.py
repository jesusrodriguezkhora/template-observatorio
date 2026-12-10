"""Aplica las MasterView ya validadas a la base de datos.

Las MasterView siempre vienen completas, así que la carga sustituye todos los
datos de contenido: borra las tablas y vuelve a insertar lo leído, en una sola
transacción. Si algo falla, no queda nada a medias.
"""

from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import Table, insert
from sqlalchemy.orm import Session

from app.excel.reader import ParsedRow, ReadResult
from app.models import (
    Actuacion,
    AgrupacionPai,
    Aue,
    Base,
    ClimateProofingActuacion,
    Convocatoria,
    DnshActuacion,
    DocumentoDnsh,
    DocumentoProyecto,
    EstadoActuacion,
    EstadoIijj,
    HitoProyecto,
    Iijj,
    Importacion,
    IndicadorActuacion,
    ObjetivoDnsh,
    ObjetivoProyecto,
    OtraFuenteActuacion,
    Proyecto,
    Subtema,
    Tema,
    TipoIijj,
    TipologiaActuacion,
    TipologiaIijj,
    UbicacionActuacion,
)
from app.models.actuaciones import (
    aue_actuacion,
    dnsh_objetivos_actuacion,
    subtemas_actuacion,
    temas_actuacion,
)
from app.services.diferencias import diff_masterviews, record_changes, summarize

from app.services.recalculo import recalcular

Rows = list[dict[str, Any]]
Transform = Callable[[list[ParsedRow]], dict[Any, Rows]]


def _plain(rows: list[ParsedRow], model) -> dict[Any, Rows]:
    """La hoja va tal cual a su tabla."""
    return {model: [row.values for row in rows]}


def _actuaciones(rows: list[ParsedRow]) -> dict[Any, Rows]:
    """Separa las listas de temas, subtemas y AUE en sus tablas de relación."""
    links = {
        "temas": (temas_actuacion, "id_tema"),
        "subtemas": (subtemas_actuacion, "id_subtema"),
        "aue": (aue_actuacion, "id_aue"),
    }
    result: dict[Any, Rows] = {Actuacion: []}
    for table, _ in links.values():
        result[table] = []

    for row in rows:
        values = dict(row.values)
        for field, (table, column) in links.items():
            for id_ in values.pop(field) or []:
                result[table].append({"id_actuacion": values["id"], column: id_})
        result[Actuacion].append(values)
    return result


def _ubicaciones(rows: list[ParsedRow]) -> dict[Any, Rows]:
    """Numera los puntos de cada actuación en el orden de las filas."""
    counter: dict[str, int] = defaultdict(int)
    result: Rows = []
    for row in rows:
        counter[row.values["id_actuacion"]] += 1
        result.append({**row.values, "orden": counter[row.values["id_actuacion"]]})
    return {UbicacionActuacion: result}


def _dnsh(rows: list[ParsedRow]) -> dict[Any, Rows]:
    """Separa la lista de objetivos en su tabla de relación."""
    dnsh: Rows = []
    objetivos: Rows = []
    for row in rows:
        values = dict(row.values)
        for id_objetivo in values.pop("objetivos") or []:
            objetivos.append(
                {
                    "id_actuacion": values["id_actuacion"],
                    "subtipo": values["subtipo"],
                    "id_objetivo": id_objetivo,
                }
            )
        dnsh.append(values)
    return {DnshActuacion: dnsh, dnsh_objetivos_actuacion: objetivos}


def _sheet(model) -> Transform:
    return lambda rows: _plain(rows, model)


# Orden de inserción: cada hoja después de las que referencia.
IMPORT_PLAN: tuple[tuple[str, Transform], ...] = (
    ("Convocatorias", _sheet(Convocatoria)),
    ("Temas", _sheet(Tema)),
    ("Subtemas", _sheet(Subtema)),
    ("AUE", _sheet(Aue)),
    ("ObjetivosDNSH", _sheet(ObjetivoDnsh)),
    ("DocumentosDNSH", _sheet(DocumentoDnsh)),
    ("TipoIIJJ", _sheet(TipoIijj)),
    ("EstadosActuacion", _sheet(EstadoActuacion)),
    ("EstadosIIJJ", _sheet(EstadoIijj)),
    ("Proyectos", _sheet(Proyecto)),
    ("Objetivos", _sheet(ObjetivoProyecto)),
    ("Hitos", _sheet(HitoProyecto)),
    ("Documentos", _sheet(DocumentoProyecto)),
    ("Actuaciones", _actuaciones),
    ("Ubicaciones", _ubicaciones),
    ("IndicadoresActuacion", _sheet(IndicadorActuacion)),
    ("TipologiasActuacion", _sheet(TipologiaActuacion)),
    ("CPActuacion", _sheet(ClimateProofingActuacion)),
    ("DNSHActuacion", _dnsh),
    ("OtrasFuentes", _sheet(OtraFuenteActuacion)),
    ("AgrupacionesPai", _sheet(AgrupacionPai)),
    ("IIJJ", _sheet(Iijj)),
    ("TipologiasIIJJ", _sheet(TipologiaIijj)),
)


def _content_tables() -> list[Table]:
    """Tablas que se cargan desde el Excel, de hijas a padres."""
    names = set()
    for _, transform in IMPORT_PLAN:
        for target in transform([]):
            names.add(
                target.name if isinstance(target, Table) else target.__tablename__
            )
    return [t for t in reversed(Base.metadata.sorted_tables) if t.name in names]


def _insert(session: Session, target, rows: Rows, usuario_id: int | None) -> None:
    if not rows:
        return
    if not isinstance(target, Table):
        rows = [{**row, "actualizado_por": usuario_id} for row in rows]
    session.execute(insert(target), rows)


def apply_masterviews(
    session: Session,
    result: ReadResult,
    importacion: Importacion,
    usuario_id: int | None = None,
) -> None:
    """Sustituye el contenido por el de las MasterView. No hace commit.

    El resultado tiene que venir de validate_masterviews y sin errores. La
    importación queda aplicada, con el recuento de filas y de cambios en su
    resumen, y los cambios guardados en el historial.
    """
    if result.has_errors:
        raise ValueError("No se puede cargar un Excel con errores")

    diff = diff_masterviews(session, result)

    for table in _content_tables():
        session.execute(table.delete())

    counts: dict[str, int] = {}
    for sheet, transform in IMPORT_PLAN:
        rows = result.rows.get(sheet, [])
        for target, target_rows in transform(rows).items():
            _insert(session, target, target_rows, usuario_id)
        counts[sheet] = len(rows)

    recalcular(session)

    importacion.estado = "aplicada"
    importacion.aplicada_en = datetime.now(UTC)
    importacion.resumen = {
        **(importacion.resumen or {}),
        "filas": counts,
        "cambios": summarize(diff),
    }
    session.add(importacion)
    session.flush()
    record_changes(session, diff, importacion.id, usuario_id)