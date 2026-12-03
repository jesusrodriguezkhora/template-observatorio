"""Endpoints de la página de Carga: subir las MasterView, previsualizar,
aplicar y descartar. Solo para el rol de administración.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.config import get_settings
from app.db import get_session
from app.models import Importacion, Usuario
from app.schemas.importaciones import ImportacionDetalleOut, ImportacionOut
from app.services.cargas import CargaError, Upload, apply, discard, preview
from app.storage import FileStore, get_store

logger = logging.getLogger("app.cargas")

router = APIRouter(prefix="/importaciones", tags=["importaciones"])

SessionDep = Annotated[Session, Depends(get_session)]
StoreDep = Annotated[FileStore, Depends(get_store)]
AdminUser = Annotated[Usuario, Depends(require_roles([get_settings().super_role]))]


def _get(db: Session, importacion_id: int) -> Importacion:
    importacion = db.get(Importacion, importacion_id)
    if importacion is None:
        raise HTTPException(
            status_code=404, detail=f"importaciones/{importacion_id} no existe"
        )
    return importacion


@router.get("", response_model=list[ImportacionOut])
def list_importaciones(db: SessionDep, _: AdminUser):
    return db.scalars(select(Importacion).order_by(Importacion.id.desc())).all()


@router.get("/{importacion_id}", response_model=ImportacionDetalleOut)
def get_importacion(importacion_id: int, db: SessionDep, _: AdminUser):
    return _get(db, importacion_id)


@router.post("", response_model=ImportacionDetalleOut, status_code=201)
def create_importacion(
    db: SessionDep,
    store: StoreDep,
    user: AdminUser,
    auxiliar: Annotated[UploadFile | None, File()] = None,
    proyectos: Annotated[UploadFile | None, File()] = None,
    actuaciones: Annotated[UploadFile | None, File()] = None,
    iijj: Annotated[UploadFile | None, File()] = None,
):
    files = {
        "auxiliar": auxiliar,
        "proyectos": proyectos,
        "actuaciones": actuaciones,
        "iijj": iijj,
    }
    uploads = [
        Upload(workbook, file.filename or f"{workbook}.xlsx", file.file.read())
        for workbook, file in files.items()
        if file is not None
    ]
    try:
        importacion = preview(db, store, uploads, user.id)
    except CargaError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    db.commit()
    return importacion


@router.post("/{importacion_id}/aplicar", response_model=ImportacionDetalleOut)
def apply_importacion(
    importacion_id: int, db: SessionDep, store: StoreDep, user: AdminUser
):
    importacion = _get(db, importacion_id)
    try:
        apply(db, store, importacion, user.id)
        db.commit()
    except CargaError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except Exception as error:
        db.rollback()
        logger.exception("Ha fallado la importación %s", importacion_id)
        importacion = _get(db, importacion_id)
        importacion.estado = "fallida"
        db.commit()
        raise HTTPException(
            status_code=500,
            detail="La carga ha fallado y no se ha cambiado ningún dato",
        ) from error
    return importacion


@router.post("/{importacion_id}/descartar", response_model=ImportacionDetalleOut)
def discard_importacion(
    importacion_id: int, db: SessionDep, store: StoreDep, _: AdminUser
):
    importacion = _get(db, importacion_id)
    try:
        discard(db, store, importacion)
    except CargaError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    db.commit()
    return importacion