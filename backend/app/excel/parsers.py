"""Convierten el valor de una celda al tipo de la base de datos.

Cada función pública es una fábrica: recibe la configuración (longitud,
rango…) y devuelve el parser. Un parser recibe el valor de la celda (nunca
vacío: de eso se encarga el lector) y devuelve el valor convertido o lanza
CellError con un mensaje para quien rellena el Excel.
"""

import re
import unicodedata
from collections.abc import Callable
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from app.excel.format import EXCEL_FORMAT

FMT = EXCEL_FORMAT
Parser = Callable[[Any], Any]

HEX_COLOR = re.compile(r"#?[0-9A-Fa-f]{6}")


class CellError(ValueError):
    pass


def _as_text(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _check_length(text: str, max_length: int | None) -> str:
    if max_length is not None and len(text) > max_length:
        raise CellError(f"máximo {max_length} caracteres (tiene {len(text)})")
    return text


def _plain(text: str) -> str:
    """Minúsculas y sin tildes, para comparar opciones."""
    decomposed = unicodedata.normalize("NFD", text.strip().lower())
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")


def _thousands_pattern() -> re.Pattern:
    sep = re.escape(FMT.thousands_separator or "")
    dec = re.escape(FMT.decimal_separator)
    return re.compile(rf"-?\d{{1,3}}({sep}\d{{3}})+({dec}\d+)?")


def _parse_decimal(value: Any) -> Decimal:
    if isinstance(value, bool):
        raise CellError("se esperaba un número")
    if isinstance(value, Decimal):
        return value
    if isinstance(value, int | float):
        return Decimal(str(value))

    text = _as_text(value).replace(" ", "")
    if FMT.thousands_separator and FMT.thousands_separator in text:
        if not _thousands_pattern().fullmatch(text):
            raise CellError(
                f'"{text}": separador de miles mal colocado '
                f'(usa "{FMT.thousands_separator}" cada 3 cifras y '
                f'"{FMT.decimal_separator}" para los decimales)'
            )
        text = text.replace(FMT.thousands_separator, "")
    try:
        return Decimal(text.replace(FMT.decimal_separator, "."))
    except InvalidOperation:
        raise CellError(f'"{text}" no es un número') from None


def _parse_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(_as_text(value), FMT.date_format).date()
    except ValueError:
        raise CellError(
            f'"{_as_text(value)}" no es una fecha {FMT.date_hint}'
        ) from None


def _check_range(number: Decimal, min_value, max_value) -> Decimal:
    if min_value is not None and number < min_value:
        raise CellError(f"no puede ser menor que {min_value}")
    if max_value is not None and number > max_value:
        raise CellError(f"no puede ser mayor que {max_value}")
    return number


def text(max_length: int | None = None) -> Parser:
    return lambda value: _check_length(_as_text(value), max_length)


def integer(min_value: int | None = None) -> Parser:
    def parse(value: Any) -> int:
        number = _parse_decimal(value)
        if number != number.to_integral_value():
            raise CellError("debe ser un número entero")
        return int(_check_range(number, min_value, None))

    return parse


def number(min_value: float | None = None, max_value: float | None = None) -> Parser:
    return lambda value: float(
        _check_range(_parse_decimal(value), min_value, max_value)
    )


def money() -> Parser:
    def parse(value: Any) -> int:
        amount = _parse_decimal(value)
        if amount < 0:
            raise CellError("no puede ser negativo")
        if amount != amount.quantize(Decimal("0.01")):
            raise CellError("como máximo 2 decimales")
        return int(amount * 100)

    parse.kind = "money"  # el diff lo muestra en euros, no en céntimos
    return parse


def percent() -> Parser:
    def parse(value: Any) -> float:
        if isinstance(value, str):
            value = value.replace(FMT.percent_sign, "")
        return float(_check_range(_parse_decimal(value), 0, 100))

    return parse


def date_() -> Parser:
    return _parse_date


def boolean() -> Parser:
    true_values = {_plain(v) for v in FMT.true_values}
    false_values = {_plain(v) for v in FMT.false_values}
    options = f"{FMT.true_values[0].capitalize()}/{FMT.false_values[0].capitalize()}"

    def parse(value: Any) -> bool:
        if isinstance(value, bool):
            return value
        normalized = _plain(_as_text(value))
        if normalized in true_values:
            return True
        if normalized in false_values:
            return False
        raise CellError(f'"{_as_text(value)}" no es {options}')

    return parse


def choice(values: tuple[str, ...]) -> Parser:
    by_plain = {_plain(v): v for v in values}

    def parse(value: Any) -> str:
        found = by_plain.get(_plain(_as_text(value)))
        if found is None:
            raise CellError(f'"{_as_text(value)}" no es {" / ".join(values)}')
        return found

    return parse


def text_list(max_length: int | None = None) -> Parser:
    def parse(value: Any) -> list[str]:
        items = (item.strip() for item in _as_text(value).split(FMT.list_separator))
        return [_check_length(item, max_length) for item in items if item]

    return parse


def hex_color() -> Parser:
    def parse(value: Any) -> str:
        text = _as_text(value)
        if not HEX_COLOR.fullmatch(text):
            raise CellError(f'"{text}" no es un color #RRGGBB')
        return "#" + text.lstrip("#").upper()

    return parse