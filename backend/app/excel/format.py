"""Convenciones de escritura de las MasterView. Se cambian solo aquí."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExcelFormat:
    decimal_separator: str = ","
    thousands_separator: str | None = "."
    list_separator: str = ";"
    percent_sign: str = "%"
    date_format: str = "%d/%m/%Y"
    date_hint: str = "dd/mm/aaaa"
    true_values: tuple[str, ...] = ("sí", "si")
    false_values: tuple[str, ...] = ("no",)
    # Formatos de celda al exportar (códigos de formato de Excel).
    excel_date_format: str = "dd/mm/yyyy"
    excel_money_format: str = '#,##0.00 "€"'


EXCEL_FORMAT = ExcelFormat()