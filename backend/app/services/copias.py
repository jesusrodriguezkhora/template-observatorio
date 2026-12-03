"""Copia de seguridad de la base de datos antes de cambios masivos."""

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.engine import make_url

from app.config import get_settings


def backup_database(label: str) -> Path | None:
    """Copia la base de datos SQLite a BACKUP_DIR y devuelve la ruta.

    Usa la API de copia de SQLite, que da una copia coherente aunque haya
    otras conexiones abiertas. Con otra base de datos devuelve None: la copia
    la hará su propio sistema (fase de copias de seguridad).
    """
    settings = get_settings()
    if not settings.is_sqlite:
        return None

    source = make_url(settings.database_url).database
    folder = Path(settings.backup_dir)
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    target = folder / f"{Path(source).stem}-{stamp}-{label}.db"

    with (
        closing(sqlite3.connect(source)) as origin,
        closing(sqlite3.connect(target)) as copy,
    ):
        origin.backup(copy)
    return target