"""Gestión de usuarios desde la aplicación. Solo para el rol de
administración, y solo sobre usuarios de los otros roles: los
administradores se gestionan con la CLI (python -m app.cli crear-usuario).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.auth.passwords import hash_password
from app.config import get_settings
from app.db import get_session
from app.models import Sesion, Usuario
from app.schemas.usuarios import UsuarioCrear, UsuarioEditar, UsuarioOut

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

SessionDep = Annotated[Session, Depends(get_session)]
AdminUser = Annotated[Usuario, Depends(require_roles([get_settings().super_role]))]


def gestionable_roles() -> list[str]:
    """Roles que se pueden asignar desde aquí: todos menos el de administración."""
    settings = get_settings()
    return [rol for rol in settings.roles if rol != settings.super_role]


def _check_rol(rol: str) -> None:
    if rol not in gestionable_roles():
        raise HTTPException(
            status_code=422,
            detail=f"Rol no válido: {rol}. Válidos: {', '.join(gestionable_roles())}",
        )


def _check_email_libre(db: Session, email: str, excepto: int | None = None) -> None:
    query = select(Usuario.id).where(func.lower(Usuario.email) == email)
    if excepto is not None:
        query = query.where(Usuario.id != excepto)
    if db.scalar(query) is not None:
        raise HTTPException(
            status_code=409, detail=f"Ya existe un usuario con el correo {email}"
        )


def _get(db: Session, usuario_id: int) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None or usuario.rol not in gestionable_roles():
        raise HTTPException(status_code=404, detail=f"usuarios/{usuario_id} no existe")
    return usuario


@router.get("/roles", response_model=list[str])
def list_roles(_: AdminUser):
    return gestionable_roles()


@router.get("", response_model=list[UsuarioOut])
def list_usuarios(db: SessionDep, _: AdminUser):
    return db.scalars(
        select(Usuario)
        .where(Usuario.rol.in_(gestionable_roles()))
        .order_by(func.lower(Usuario.nombre))
    ).all()


@router.post("", response_model=UsuarioOut, status_code=201)
def create_usuario(data: UsuarioCrear, db: SessionDep, _: AdminUser):
    _check_rol(data.rol)
    email = data.email.strip().lower()
    _check_email_libre(db, email)
    usuario = Usuario(
        nombre=data.nombre.strip(),
        email=email,
        rol=data.rol,
        password_hash=hash_password(data.password),
    )
    db.add(usuario)
    db.commit()
    return usuario


@router.patch("/{usuario_id}", response_model=UsuarioOut)
def update_usuario(usuario_id: int, data: UsuarioEditar, db: SessionDep, _: AdminUser):
    usuario = _get(db, usuario_id)
    if data.nombre is not None:
        usuario.nombre = data.nombre.strip()
    if data.email is not None:
        email = data.email.strip().lower()
        _check_email_libre(db, email, excepto=usuario.id)
        usuario.email = email
    if data.rol is not None:
        _check_rol(data.rol)
        usuario.rol = data.rol
    if data.activo is not None:
        usuario.activo = data.activo
        if not data.activo:
            # Pierde el acceso ya, no cuando caduque su sesión.
            db.execute(delete(Sesion).where(Sesion.usuario_id == usuario.id))
    db.commit()
    return usuario


@router.delete("/{usuario_id}", status_code=204)
def delete_usuario(usuario_id: int, db: SessionDep, _: AdminUser):
    # Sus sesiones se borran en cascada; en cargas e historial queda sin usuario.
    db.delete(_get(db, usuario_id))
    db.commit()
    return Response(status_code=204)