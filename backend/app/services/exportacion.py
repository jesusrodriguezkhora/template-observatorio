"""Exporta los datos de la base de datos como MasterView.

Los ficheros tienen las mismas hojas y columnas que lee el importador, así que
se pueden editar y volver a subir. Las columnas calculadas no se exportan.
"""

from datetime import date
from io import BytesIO
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import Workbook as Book
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.excel.format import EXCEL_FORMAT as FMT
from app.excel.mapping import WORKBOOKS, Column, Sheet, Workbook
from app.services.diferencias import SHEET_MODELS

HEADER_FONT = Font(bold=True)
HEADER_FILL = PatternFill("solid", fgColor="D9E1F2")
MAX_COLUMN_WIDTH = 60

TRUE_TEXT = FMT.true_values[0].capitalize()
FALSE_TEXT = FMT.false_values[0].capitalize()

Cell = tuple[Any, str | None]  # valor y formato de la celda


def _cell(column: Column, value: Any) -> Cell:
    """Convierte un valor de la base de datos en lo que escribiría una persona."""
    if value is None:
        return None, None
    if isinstance(value, bool):
        return (TRUE_TEXT if value else FALSE_TEXT), None
    if isinstance(value, list):
        ids = sorted(getattr(item, "id", item) for item in value)
        return FMT.list_separator.join(str(id_) for id_ in ids), None
    if getattr(column.parse, "kind", None) == "money":
        return value / 100, FMT.excel_money_format
    if isinstance(value, date):
        return value, FMT.excel_date_format
    return value, None


def _rows(session: Session, sheet: Sheet) -> list[list[Cell]]:
    model = SHEET_MODELS[sheet.name]
    order = model.__table__.primary_key.columns
    return [
        [_cell(column, getattr(record, column.name)) for column in sheet.columns]
        for record in session.scalars(select(model).order_by(*order))
    ]


def _write_sheet(book: Book, session: Session, sheet: Sheet) -> None:
    ws = book.create_sheet(sheet.name)
    headers = [column.header for column in sheet.columns]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL

    widths = [len(header) for header in headers]
    for number, row in enumerate(_rows(session, sheet), start=2):
        for index, (value, number_format) in enumerate(row):
            cell = ws.cell(number, index + 1, value)
            if number_format:
                cell.number_format = number_format
            if value is not None:
                widths[index] = max(widths[index], len(str(value)))

    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(index)].width = min(
            width + 2, MAX_COLUMN_WIDTH
        )
    ws.freeze_panes = "A2"


def export_workbook(session: Session, workbook: Workbook) -> bytes:
    """Una MasterView (.xlsx) con los datos actuales."""
    book = Book()
    book.remove(book.active)
    for sheet in workbook.sheets:
        _write_sheet(book, session, sheet)
    buffer = BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def export_all(session: Session) -> bytes:
    """Las cuatro MasterView en un .zip."""
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for workbook in WORKBOOKS:
            archive.writestr(
                f"{workbook.title}.xlsx", export_workbook(session, workbook)
            )
    return buffer.getvalue()