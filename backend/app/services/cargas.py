"""Carga de las MasterView desde la web: subir, previsualizar, aplicar o descartar.

Cada carga es una fila de importaciones. Los ficheros subidos se guardan en el
almacén de ficheros, así lo que se aplica es exactamente lo que se previsualizó.
Ninguna función hace commit: lo hace quien la llama.
"""

from dataclasses import dataclass
from datetime import datetime
from io import BytesIO

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.excel.checks import validate_masterviews
from app.excel.reader import Issue
from app.models import Cambio, Importacion
from app.services.copias import backup_database
from app.services.diferencias import describe, diff_masterviews, summarize
from app.services.importacion import apply_masterviews
from app.storage import FileStore


@dataclass(frozen=True)
class Upload:
    workbook: str  # auxiliar, proyectos, actuaciones o iijj
    filename: str
    data: bytes


class CargaError(Exception):
    """La importación no se puede aplicar o descartar. No se ha cambiado nada."""


def _key(importacion: Importacion, workbook: str) -> str:
    return f"{importacion.clave_objeto}/{workbook}.xlsx"


def _last_change(session: Session) -> datetime | None:
    """Fecha del último cambio registrado: si se mueve, los datos han cambiado."""
    return session.scalar(select(func.max(Cambio.fecha)))


def _issue(issue: Issue) -> dict:
    return {
        "nivel": issue.level,
        "fichero": issue.file,
        "hoja": issue.sheet,
        "fila": issue.row,
        "columna": issue.column,
        "mensaje": issue.message,
    }


def preview(
    session: Session, store: FileStore, uploads: list[Upload], usuario_id: int
) -> Importacion:
    """Guarda los ficheros, los valida y calcula qué cambiaría si se aplican."""
    importacion = Importacion(
        fichero=", ".join(upload.filename for upload in uploads),
        version_base=_last_change(session),
        creada_por=usuario_id,
    )
    session.add(importacion)
    session.flush()
    importacion.clave_objeto = f"importaciones/{importacion.id}"
    for upload in uploads:
        store.save(_key(importacion, upload.workbook), upload.data)

    result = validate_masterviews(
        {upload.workbook: BytesIO(upload.data) for upload in uploads}
    )
    resumen = {
        "ficheros": {upload.workbook: upload.filename for upload in uploads},
        "filas": {sheet: len(rows) for sheet, rows in result.rows.items()},
        "incidencias": [_issue(issue) for issue in result.issues],
    }
    if result.has_errors:
        importacion.estado = "fallida"
    else:
        diff = diff_masterviews(session, result)
        resumen["cambios"] = summarize(diff)
        resumen["detalle"] = describe(diff)
    importacion.resumen = resumen
    return importacion


def apply(
    session: Session, store: FileStore, importacion: Importacion, usuario_id: int
) -> None:
    """Aplica una previsualización, si los datos no han cambiado desde entonces."""
    if importacion.estado != "previsualizada":
        raise CargaError(
            f"La importación está {importacion.estado}: "
            "solo se puede aplicar una previsualizada"
        )
    if _last_change(session) != importacion.version_base:
        raise CargaError(
            "Los datos han cambiado desde la previsualización: "
            "vuelve a subir los ficheros"
        )

    sources = {
        workbook: BytesIO(store.read(_key(importacion, workbook)))
        for workbook in importacion.resumen["ficheros"]
    }
    result = validate_masterviews(sources)
    backup_database("antes-de-cargar")
    apply_masterviews(session, result, importacion, usuario_id)


def discard(session: Session, store: FileStore, importacion: Importacion) -> None:
    """Descarta una previsualización y borra sus ficheros."""
    if importacion.estado != "previsualizada":
        raise CargaError(
            f"La importación está {importacion.estado}: "
            "solo se puede descartar una previsualizada"
        )
    for workbook in importacion.resumen["ficheros"]:
        store.delete(_key(importacion, workbook))
    importacion.estado = "descartada"
    session.add(importacion)