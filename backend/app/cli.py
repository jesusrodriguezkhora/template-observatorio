"""Comandos de administración desde la terminal.

Uso (desde backend/):
    python -m app.cli crear-usuario --email admin@ayto.es --nombre "Ana" --rol administracion
    python -m app.cli recalcular
    python -m app.cli validar-excel --auxiliar A.xlsx --proyectos P.xlsx \\
        --actuaciones AC.xlsx --iijj I.xlsx
    python -m app.cli importar-excel (mismos argumentos que validar-excel)
"""

import argparse
import getpass
import sys
from pathlib import Path

from sqlalchemy import func, select

from app.auth.passwords import MIN_PASSWORD_LENGTH, hash_password
from app.config import get_settings
from app.db import SessionLocal
from app.excel.checks import validate_masterviews
from app.excel.mapping import WORKBOOKS
from app.excel.reader import Issue
from app.models import Importacion, Usuario
from app.services.copias import backup_database
from app.services.diferencias import Diff, diff_masterviews
from app.services.importacion import apply_masterviews
from app.services.recalculo import recalcular


def _ask_password() -> str:
    password = getpass.getpass("Contraseña: ")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise SystemExit(
            f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres."
        )
    if getpass.getpass("Repite la contraseña: ") != password:
        raise SystemExit("Las contraseñas no coinciden.")
    return password


def create_user(email: str, nombre: str, rol: str) -> int:
    roles = get_settings().roles
    if rol not in roles:
        raise SystemExit(f"Rol desconocido: {rol}. Roles válidos: {', '.join(roles)}")

    email = email.strip().lower()
    with SessionLocal() as db:
        exists = db.scalar(select(Usuario.id).where(func.lower(Usuario.email) == email))
        if exists:
            raise SystemExit(f"Ya existe un usuario con el correo {email}.")
        db.add(
            Usuario(
                email=email,
                nombre=nombre.strip(),
                rol=rol,
                password_hash=hash_password(_ask_password()),
            )
        )
        db.commit()
    print(f"Usuario {email} creado con rol {rol}.")
    return 0


def recalculate() -> int:
    with SessionLocal() as db:
        recalcular(db)
        db.commit()
    print("Campos calculados actualizados.")
    return 0


def _where(issue: Issue) -> str:
    parts = [issue.file]
    if issue.sheet:
        parts.append(issue.sheet)
    if issue.row:
        parts.append(f"fila {issue.row}")
    if issue.column:
        parts.append(f"columna {issue.column}")
    return " · ".join(parts)


def _print_issues(issues: list[Issue]) -> None:
    for issue in issues:
        label = "ERROR" if issue.level == "error" else "AVISO"
        print(f"{label} [{_where(issue)}] {issue.message}")
    errors = sum(issue.level == "error" for issue in issues)
    print(f"{errors} errores, {len(issues) - errors} avisos.")


def _print_diff(diff: Diff) -> None:
    if not diff:
        print("Sin cambios respecto a la base de datos.")
        return
    for sheet, sheet_diff in diff.items():
        print(
            f"{sheet}: {len(sheet_diff.added)} altas, "
            f"{len(sheet_diff.removed)} bajas, {len(sheet_diff.changed)} cambios"
        )
        for change in sheet_diff.changed:
            registro = " + ".join(str(part) for part in change.key)
            print(
                f"  {registro} · {change.field}: "
                f"{change.before_text} → {change.after_text}"
            )


def validate_excel(sources: dict[str, str]) -> int:
    result = validate_masterviews(sources)
    for sheet, rows in result.rows.items():
        print(f"{sheet}: {len(rows)} filas válidas")
    _print_issues(result.issues)
    if result.has_errors:
        return 1

    print("\nSi se carga, cambiaría:")
    with SessionLocal() as db:
        _print_diff(diff_masterviews(db, result))
    return 0


def import_excel(sources: dict[str, str]) -> int:
    result = validate_masterviews(sources)
    _print_issues(result.issues)
    if result.has_errors:
        print("No se ha cargado nada: corrige los errores y vuelve a intentarlo.")
        return 1

    backup = backup_database("antes-de-cargar")
    if backup:
        print(f"Copia de seguridad: {backup}")

    fichero = ", ".join(Path(name).name for name in sources.values())
    with SessionLocal() as db:
        importacion = Importacion(fichero=fichero)
        apply_masterviews(db, result, importacion)
        db.commit()
        filas = importacion.resumen["filas"]
    for sheet, count in filas.items():
        print(f"{sheet}: {count} filas cargadas")
    print(f"Carga aplicada (importación {importacion.id}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("crear-usuario", help="Crea un usuario")
    create.add_argument("--email", required=True)
    create.add_argument("--nombre", required=True)
    create.add_argument("--rol", required=True)

    commands.add_parser("recalcular", help="Recalcula los campos calculados")

    validate = commands.add_parser(
        "validar-excel", help="Comprueba las MasterView sin cargarlas"
    )
    load = commands.add_parser(
        "importar-excel", help="Valida las MasterView y las carga en la base de datos"
    )
    for command in (validate, load):
        for workbook in WORKBOOKS:
            command.add_argument(f"--{workbook.name}", required=True, metavar="FICHERO")

    args = parser.parse_args()
    if args.command == "crear-usuario":
        return create_user(args.email, args.nombre, args.rol)
    if args.command == "recalcular":
        return recalculate()
    if args.command in ("validar-excel", "importar-excel"):
        sources = {w.name: getattr(args, w.name) for w in WORKBOOKS}
        if args.command == "validar-excel":
            return validate_excel(sources)
        return import_excel(sources)
    return 1


if __name__ == "__main__":
    sys.exit(main())