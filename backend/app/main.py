from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.exportacion import router as exportacion_router
from app.api.importaciones import router as importaciones_router
from app.api.router import build_router
from app.api.usuarios import router as usuarios_router
from app.auth.router import router as auth_router
from app.config import get_settings
from app.db import get_session

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)


@app.get("/api/health")
def health(session: Annotated[Session, Depends(get_session)]):
    session.execute(text("SELECT 1"))
    return {"status": "ok", "app": settings.app_name}

app.include_router(build_router(), prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(importaciones_router, prefix="/api")
app.include_router(usuarios_router, prefix="/api")
app.include_router(exportacion_router, prefix="/api")