"""Descarga de los datos actuales como MasterView. Solo para administración."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.config import get_settings
from app.db import get_session
from app.excel.mapping import WORKBOOKS
from app.models import Usuario
from app.services.exportacion import export_all, export_workbook

router = APIRouter(prefix="/exportacion", tags=["exportacion"])

SessionDep = Annotated[Session, Depends(get_session)]
AdminUser = Annotated[Usuario, Depends(require_roles([get_settings().super_role]))]

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
WORKBOOKS_BY_NAME = {workbook.name: workbook for workbook in WORKBOOKS}


def _download(content: bytes, media_type: str, filename: str) -> Response:
    return Response(
        content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("")
def download_all(db: SessionDep, _: AdminUser):
    filename = f"MasterView-{date.today():%Y-%m-%d}.zip"
    return _download(export_all(db), "application/zip", filename)


@router.get("/{libro}")
def download_workbook(libro: str, db: SessionDep, _: AdminUser):
    workbook = WORKBOOKS_BY_NAME.get(libro)
    if workbook is None:
        raise HTTPException(status_code=404, detail=f"El libro {libro} no existe")
    return _download(export_workbook(db, workbook), XLSX, f"{workbook.title}.xlsx")