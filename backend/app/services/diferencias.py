"""Compara las MasterView ya leídas con lo que hay en la base de datos.

Sirve para enseñar qué va a cambiar antes de cargar (altas, bajas y cambios
de campo) y para guardarlo en el historial (tabla cambios).
"""

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from app.excel.checks import SHEETS
from app.excel.mapping import Sheet
from app.excel.reader import ReadResult
from app.models import (
    Actuacion,
    AgrupacionPai,
    Aue,
    Cambio,
    ClimateProofingActuacion,
    Convocatoria,
    DnshActuacion,
    DocumentoDnsh,
    DocumentoProyecto,
    EstadoActuacion,
    EstadoIijj,
    HitoProyecto,
    Iijj,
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

# Modelo principal de cada hoja (las listas se leen de sus relaciones).
SHEET_MODELS = {
    "Convocatorias": Convocatoria,
    "Temas": Tema,
    "Subtemas": Subtema,
    "AUE": Aue,
    "ObjetivosDNSH": ObjetivoDnsh,
    "DocumentosDNSH": DocumentoDnsh,
    "TipoIIJJ": TipoIijj,
    "EstadosActuacion": EstadoActuacion,
    "EstadosIIJJ": EstadoIijj,
    "Proyectos": Proyecto,
    "Objetivos": ObjetivoProyecto,
    "Hitos": HitoProyecto,
    "Documentos": DocumentoProyecto,
    "Actuaciones": Actuacion,
    "Ubicaciones": UbicacionActuacion,
    "IndicadoresActuacion": IndicadorActuacion,
    "TipologiasActuacion": TipologiaActuacion,
    "CPActuacion": ClimateProofingActuacion,
    "DNSHActuacion": DnshActuacion,
    "OtrasFuentes": OtraFuenteActuacion,
    "AgrupacionesPai": AgrupacionPai,
    "IIJJ": Iijj,
    "TipologiasIIJJ": TipologiaIijj,
}

Key = tuple
Record = dict[str, Any]


@dataclass(frozen=True)
class Change:
    key: Key
    field: str
    before: Any
    after: Any
    kind: str | None = None

    @property
    def before_text(self) -> str | None:
        return _text(self.before, self.kind)

    @property
    def after_text(self) -> str | None:
        return _text(self.after, self.kind)


@dataclass
class SheetDiff:
    added: list[Key] = field(default_factory=list)
    removed: list[Key] = field(default_factory=list)
    changed: list[Change] = field(default_factory=list)

    @property
    def empty(self) -> bool:
        return not (self.added or self.removed or self.changed)


Diff = dict[str, SheetDiff]


def _normalize(value: Any) -> Any:
    """Listas de objetos o de ids → lista ordenada de ids."""
    if isinstance(value, list):
        return sorted(getattr(item, "id", item) for item in value)
    return value


def _fields(sheet: Sheet) -> list[str]:
    return [column.name for column in sheet.columns]


def _key(sheet: Sheet, record: Record) -> Key:
    """La clave de la hoja; sin clave, la fila entera es su identidad."""
    names = sheet.key or tuple(_fields(sheet))
    return tuple(record[name] for name in names)


def _from_excel(sheet: Sheet, result: ReadResult) -> dict[Key, Record]:
    records = (
        {name: _normalize(row.values[name]) for name in _fields(sheet)}
        for row in result.rows.get(sheet.name, [])
    )
    return {_key(sheet, record): record for record in records}


def _from_database(sheet: Sheet, session: Session) -> dict[Key, Record]:
    model = SHEET_MODELS[sheet.name]
    records = (
        {name: _normalize(getattr(row, name)) for name in _fields(sheet)}
        for row in session.scalars(select(model))
    )
    return {_key(sheet, record): record for record in records}


def _sort_key(key: Key) -> tuple[str, ...]:
    return tuple(str(part) for part in key)


def _compare(sheet: Sheet, old: dict, new: dict) -> SheetDiff:
    diff = SheetDiff(
        added=[key for key in new if key not in old],
        removed=[key for key in old if key not in new],
    )
    for key in sorted(new.keys() & old.keys(), key=_sort_key):
        for column in sheet.columns:
            before, after = old[key][column.name], new[key][column.name]
            if before != after:
                kind = getattr(column.parse, "kind", None)
                diff.changed.append(Change(key, column.name, before, after, kind))
    return diff


def diff_masterviews(session: Session, result: ReadResult) -> Diff:
    """Qué cambiaría en la base de datos si se cargan estas MasterView."""
    diff: Diff = {}
    for name in SHEET_MODELS:
        _, sheet = SHEETS[name]
        sheet_diff = _compare(
            sheet, _from_database(sheet, session), _from_excel(sheet, result)
        )
        if not sheet_diff.empty:
            diff[name] = sheet_diff
    return diff


def summarize(diff: Diff) -> dict[str, dict[str, int]]:
    return {
        sheet: {
            "altas": len(d.added),
            "bajas": len(d.removed),
            "cambios": len(d.changed),
        }
        for sheet, d in diff.items()
    }


def describe(diff: Diff) -> dict[str, dict[str, list]]:
    """El diff con cada alta, baja y cambio, para enseñarlo en la página de carga."""
    return {
        sheet: {
            "altas": [_registro(key) for key in d.added],
            "bajas": [_registro(key) for key in d.removed],
            "cambios": [
                {
                    "registro": _registro(change.key),
                    "campo": change.field,
                    "antes": change.before_text,
                    "despues": change.after_text,
                }
                for change in d.changed
            ],
        }
        for sheet, d in diff.items()
    }


def _text(value: Any, kind: str | None = None) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        return "; ".join(str(item) for item in value)
    if kind == "money":
        return f"{value / 100:.2f}"
    return str(value)


def _registro(key: Key) -> str:
    return " + ".join(_text(part) or "" for part in key)


def record_changes(
    session: Session, diff: Diff, importacion_id: int, usuario_id: int | None
) -> None:
    """Guarda el diff en la tabla cambios, una fila por alta, baja o campo."""
    rows = []
    for sheet, sheet_diff in diff.items():
        tabla = SHEET_MODELS[sheet].__tablename__
        base = {
            "tabla": tabla,
            "origen": "excel",
            "importacion_id": importacion_id,
            "usuario_id": usuario_id,
        }
        for key in sheet_diff.added:
            rows.append({**base, "registro": _registro(key), "campo": "(alta)"})
        for key in sheet_diff.removed:
            rows.append({**base, "registro": _registro(key), "campo": "(baja)"})
        for change in sheet_diff.changed:
            rows.append(
                {
                    **base,
                    "registro": _registro(change.key),
                    "campo": change.field,
                    "valor_anterior": change.before_text,
                    "valor_nuevo": change.after_text,
                }
            )
    if rows:
        session.execute(insert(Cambio), rows)