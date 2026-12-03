from typing import Any

from app.schemas.types import ApiModel, UtcDatetime


class ImportacionOut(ApiModel):
    id: int
    fichero: str
    estado: str
    creada_por: int | None
    creada_en: UtcDatetime
    aplicada_en: UtcDatetime | None


class ImportacionDetalleOut(ImportacionOut):
    resumen: dict[str, Any] | None