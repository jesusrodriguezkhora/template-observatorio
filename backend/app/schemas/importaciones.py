from datetime import datetime
from typing import Any

from app.schemas.types import ApiModel


class ImportacionOut(ApiModel):
    id: int
    fichero: str
    estado: str
    creada_por: int | None
    creada_en: datetime
    aplicada_en: datetime | None


class ImportacionDetalleOut(ImportacionOut):
    resumen: dict[str, Any] | None