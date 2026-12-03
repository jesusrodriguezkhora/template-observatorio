"""Lee las MasterView y valida cada hoja según el mapeo.

No toca la base de datos: devuelve las filas convertidas y la lista de
problemas (errores y avisos) con fichero, hoja, fila y columna.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, BinaryIO, Literal
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.worksheet.worksheet import Worksheet

from app.excel.mapping import WORKBOOKS, Column, Sheet, Workbook
from app.excel.parsers import CellError

Level = Literal["error", "warning"]
Source = str | BinaryIO


@dataclass(frozen=True)
class Issue:
    level: Level
    file: str
    message: str
    sheet: str | None = None
    row: int | None = None
    column: str | None = None


@dataclass(frozen=True)
class ParsedRow:
    number: int
    values: dict[str, Any]


@dataclass
class ReadResult:
    rows: dict[str, list[ParsedRow]] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return any(issue.level == "error" for issue in self.issues)


def _is_empty(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _normalize(header: Any) -> str:
    return "" if header is None else str(header).strip().lower()


def _cell_value(cell: Any) -> Any:
    """Valor tal como lo ve el usuario: 0,6 con formato % se lee como 60."""
    value = cell.value
    number_format = getattr(cell, "number_format", "") or ""
    is_number = isinstance(value, int | float) and not isinstance(value, bool)
    if is_number and "%" in number_format:
        return Decimal(str(value)) * 100
    return value


class _SheetReader:
    def __init__(
        self, workbook: Workbook, sheet: Sheet, ws: Worksheet, out: ReadResult
    ) -> None:
        self.workbook = workbook
        self.sheet = sheet
        self.ws = ws
        self.out = out

    def issue(self, level: Level, message: str, row=None, column=None) -> None:
        self.out.issues.append(
            Issue(level, self.workbook.name, message, self.sheet.name, row, column)
        )

    def read(self) -> list[ParsedRow]:
        rows = self.ws.iter_rows()
        headers = [_normalize(cell.value) for cell in next(rows, ())]
        positions = self._map_headers(headers)
        if positions is None:
            return []

        parsed: list[ParsedRow] = []
        seen: dict[tuple, int] = {}
        for number, cells in enumerate(rows, start=2):
            values = [_cell_value(cell) for cell in cells]
            if all(_is_empty(value) for value in values):
                continue
            row = self._read_row(number, values, positions)
            if row is None:
                continue
            if self.sheet.key:
                key = tuple(row.values[name] for name in self.sheet.key)
                if key in seen:
                    shown = " + ".join(str(part) for part in key)
                    self.issue(
                        "error",
                        f'"{shown}" repetido (ya está en la fila {seen[key]})',
                        number,
                        ", ".join(self.sheet.key),
                    )
                    continue
                seen[key] = number
            parsed.append(row)
        return parsed

    def _map_headers(self, headers: list[str]) -> dict[str, int] | None:
        positions: dict[str, int] = {}
        for index, header in enumerate(headers):
            if not header:
                continue
            if header in positions:
                self.issue("error", f'la columna "{header}" está repetida')
                continue
            positions[header] = index

        known = {column.header for column in self.sheet.columns}
        for column in self.sheet.columns:
            if column.header not in positions:
                level = "error" if column.required else "warning"
                self.issue(level, "falta la columna", column=column.header)
        for header in positions:
            if header in self.sheet.calculated:
                self.issue("warning", "campo calculado: se ignora", column=header)
            elif header not in known:
                self.issue("warning", "columna desconocida: se ignora", column=header)

        if any(c.required and c.header not in positions for c in self.sheet.columns):
            return None
        return {h: i for h, i in positions.items() if h in known}

    def _read_row(
        self, number: int, values: list[Any], positions: dict[str, int]
    ) -> ParsedRow | None:
        parsed: dict[str, Any] = {}
        valid = True
        for column in self.sheet.columns:
            index = positions.get(column.header)
            raw = values[index] if index is not None and index < len(values) else None
            value, ok = self._read_cell(number, column, raw)
            valid = valid and ok
            parsed[column.name] = value

        if not valid:
            return None
        for check in self.sheet.checks:
            message = check(parsed)
            if message:
                self.issue("error", message, number)
                valid = False
        return ParsedRow(number, parsed) if valid else None

    def _read_cell(self, number: int, column: Column, raw: Any) -> tuple[Any, bool]:
        if _is_empty(raw):
            if column.required:
                self.issue("error", "es obligatorio", number, column.header)
                return None, False
            return column.default, True
        try:
            return column.parse(raw), True
        except CellError as error:
            self.issue("error", str(error), number, column.header)
            return None, False


def _read_workbook(workbook: Workbook, source: Source, out: ReadResult) -> None:
    try:
        book = load_workbook(source, read_only=True, data_only=True)
    except (InvalidFileException, BadZipFile, KeyError, OSError):
        out.issues.append(
            Issue("error", workbook.name, "no es un fichero Excel (.xlsx) válido")
        )
        return

    try:
        for sheet in workbook.sheets:
            if sheet.name not in book.sheetnames:
                out.issues.append(
                    Issue("error", workbook.name, "falta la hoja", sheet.name)
                )
                continue
            reader = _SheetReader(workbook, sheet, book[sheet.name], out)
            out.rows[sheet.name] = reader.read()
    finally:
        book.close()


def read_masterviews(sources: Mapping[str, Source]) -> ReadResult:
    """Lee las MasterView. sources: {"auxiliar": fichero, "proyectos": …}."""
    result = ReadResult()
    for workbook in WORKBOOKS:
        source = sources.get(workbook.name)
        if source is None:
            result.issues.append(Issue("error", workbook.name, "falta el fichero"))
            continue
        _read_workbook(workbook, source, result)
    return result