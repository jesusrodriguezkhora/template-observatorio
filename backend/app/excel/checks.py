"""Comprobaciones entre hojas y ficheros, después de leer las MasterView.

Cada regla recibe un Index (los datos ya leídos, con búsquedas preparadas) y
devuelve la lista de problemas que encuentra. Para añadir una regla nueva se
escribe la función y se añade a RULES.
"""

import unicodedata
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field

from app.excel.mapping import WORKBOOKS, Column, Sheet, Workbook
from app.excel.reader import Issue, ParsedRow, ReadResult, Source, read_masterviews

SHEETS: dict[str, tuple[Workbook, Sheet]] = {
    sheet.name: (workbook, sheet) for workbook in WORKBOOKS for sheet in workbook.sheets
}


def _issue(level, sheet: str, message: str, row=None, column=None) -> Issue:
    workbook, _ = SHEETS[sheet]
    return Issue(level, workbook.name, message, sheet, row, column)


@dataclass
class Index:
    result: ReadResult
    _by_id: dict[str, dict] = field(default_factory=dict)

    def rows(self, sheet: str) -> list[ParsedRow]:
        return self.result.rows.get(sheet, [])

    def by_id(self, sheet: str) -> dict:
        """Filas de la hoja indexadas por id (se calcula una vez por hoja)."""
        if sheet not in self._by_id:
            self._by_id[sheet] = {
                row.values["id"]: row.values for row in self.rows(sheet)
            }
        return self._by_id[sheet]

    def es_pai(self, id_actuacion: str) -> bool | None:
        """Si la actuación es de un proyecto PAI (None si no se sabe)."""
        actuacion = self.by_id("Actuaciones").get(id_actuacion)
        if actuacion is None:
            return None
        proyecto = self.by_id("Proyectos").get(actuacion["id_proyecto"])
        return None if proyecto is None else proyecto["es_pai"]


Rule = Callable[[Index], list[Issue]]


def _ref_columns() -> Iterator[tuple[Sheet, Column]]:
    for _, sheet in SHEETS.values():
        for column in sheet.columns:
            if column.ref:
                yield sheet, column


def _forms(name) -> set[str]:
    """Formas con las que se compara un nombre: en minúsculas, sin tildes ni
    espacios de más, y también sin la «s» o «es» final (Servicios = Servicio).
    """
    decomposed = unicodedata.normalize("NFD", str(name).lower())
    plain = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    plain = " ".join(plain.split())
    forms = {plain}
    if plain.endswith("es"):
        forms.add(plain[:-2])
    if plain.endswith("s"):
        forms.add(plain[:-1])
    return forms


def _ids_by_form(index: Index, sheet: Sheet) -> dict[str, set]:
    """Para cada forma de un nombre, los ids de las filas que la tienen."""
    by_form: dict[str, set] = {}
    for row in index.rows(sheet.name):
        for form in _forms(row.values[sheet.titles]):
            by_form.setdefault(form, set()).add(row.values["id"])
    return by_form


def resolve_titles(index: Index) -> list[Issue]:
    """Las referencias a hojas con titles aceptan el nombre: se cambia por su id.

    Lo que no sea un id ni un nombre se deja tal cual y lo señala
    check_references. Tiene que ir antes que ella en RULES.
    """
    issues = []
    for sheet, column in _ref_columns():
        _, target = SHEETS[column.ref]
        if target.titles is None or column.ref not in index.result.rows:
            continue
        ids = set(index.by_id(column.ref))
        by_form = _ids_by_form(index, target)
        for row in index.rows(sheet.name):
            value = row.values[column.name]
            if value is None or isinstance(value, list) or value in ids:
                continue
            matches = set().union(*(by_form.get(form, set()) for form in _forms(value)))
            if len(matches) == 1:
                row.values[column.name] = matches.pop()
            elif matches:
                issues.append(
                    _issue(
                        "error",
                        sheet.name,
                        f'"{value}" coincide con varios registros de {column.ref}',
                        row.number,
                        column.header,
                    )
                )
                # Ya está señalado: check_references no lo repite.
                row.values[column.name] = None
    return issues


def check_references(index: Index) -> list[Issue]:
    """Cada valor con ref tiene que existir como id en la hoja de destino."""
    issues = []
    for sheet, column in _ref_columns():
        if column.ref not in index.result.rows:
            continue  # la hoja de destino no se pudo leer: ya hay un error
        ids = set(index.by_id(column.ref))
        for row in index.rows(sheet.name):
            value = row.values[column.name]
            values = value if isinstance(value, list) else [value]
            for missing in (v for v in values if v is not None and v not in ids):
                issues.append(
                    _issue(
                        "error",
                        sheet.name,
                        f'"{missing}" no existe en {column.ref} (o tiene errores)',
                        row.number,
                        column.header,
                    )
                )
    return issues


def pai_only(sheet: str, column: str) -> Rule:
    """Un campo exclusivo del PAI tiene que ir vacío en el resto de proyectos."""

    def check(index: Index) -> list[Issue]:
        issues = []
        for row in index.rows(sheet):
            if row.values[column] is None:
                continue
            if index.es_pai(row.values["id_actuacion"]) is False:
                issues.append(
                    _issue(
                        "error",
                        sheet,
                        "solo se rellena en proyectos PAI",
                        row.number,
                        column,
                    )
                )
        return issues

    return check


def check_agrupaciones_pai(index: Index) -> list[Issue]:
    """La actuación es de un PAI y coincide con la de su tipología."""
    tipologias = {
        row.values["id_dato"]: row.values["id_actuacion"]
        for row in index.rows("TipologiasActuacion")
    }
    issues = []
    for row in index.rows("AgrupacionesPai"):
        id_pai = row.values["id_actuacion_pai"]
        id_actuacion = row.values["id_actuacion"]
        if index.es_pai(id_actuacion) is False:
            issues.append(
                _issue(
                    "error",
                    "AgrupacionesPai",
                    f"la actuación {id_actuacion} no es de un proyecto PAI",
                    row.number,
                    "id_actuacion",
                )
            )
        en_tipologia = tipologias.get(id_pai)
        if en_tipologia is not None and en_tipologia != id_actuacion:
            issues.append(
                _issue(
                    "error",
                    "AgrupacionesPai",
                    f"{id_pai} está en {id_actuacion}, pero en TipologiasActuacion "
                    f"está en {en_tipologia}",
                    row.number,
                    "id_actuacion",
                )
            )
    return issues


def check_tipologias_pai(index: Index) -> list[Issue]:
    """Un id_dato puede repetirse (varios ámbitos), pero en una sola actuación."""
    primera: dict[str, str] = {}
    issues = []
    for row in index.rows("TipologiasActuacion"):
        id_dato, id_actuacion = row.values["id_dato"], row.values["id_actuacion"]
        anterior = primera.setdefault(id_dato, id_actuacion)
        if anterior != id_actuacion:
            issues.append(
                _issue(
                    "error",
                    "TipologiasActuacion",
                    f"{id_dato} ya está en {anterior}: solo puede estar en una actuación",
                    row.number,
                    "id_actuacion",
                )
            )
    return issues


def check_otras_fuentes(index: Index) -> list[Issue]:
    """Las otras fuentes solo existen si la actuación dice que las tiene."""
    actuaciones = index.by_id("Actuaciones")
    con_fuentes = {row.values["id_actuacion"] for row in index.rows("OtrasFuentes")}
    issues = []
    for row in index.rows("OtrasFuentes"):
        actuacion = actuaciones.get(row.values["id_actuacion"])
        if actuacion is not None and not actuacion["otras_fuentes"]:
            issues.append(
                _issue(
                    "error",
                    "OtrasFuentes",
                    "la actuación no tiene otras_fuentes = Sí",
                    row.number,
                    "id_actuacion",
                )
            )
    for row in index.rows("Actuaciones"):
        if row.values["otras_fuentes"] and row.values["id"] not in con_fuentes:
            issues.append(
                _issue(
                    "warning",
                    "Actuaciones",
                    "otras_fuentes = Sí, pero no tiene filas en OtrasFuentes",
                    row.number,
                    "otras_fuentes",
                )
            )
    return issues


RULES: tuple[Rule, ...] = (
    resolve_titles,
    check_references,
    pai_only("TipologiasActuacion", "ambito_territorial"),
    pai_only("IIJJ", "importe_imputado_pai"),
    check_tipologias_pai,
    check_agrupaciones_pai,
    check_otras_fuentes,
)


def validate_masterviews(sources: Mapping[str, Source]) -> ReadResult:
    """Lee las MasterView y aplica todas las comprobaciones."""
    result = read_masterviews(sources)
    index = Index(result)
    for rule in RULES:
        result.issues.extend(rule(index))
    return result