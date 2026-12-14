from pydantic import BaseModel, Field

from app.auth.passwords import MIN_PASSWORD_LENGTH
from app.schemas.types import ApiModel, UtcDatetime


class UsuarioOut(ApiModel):
    id: int
    nombre: str
    email: str
    rol: str
    activo: bool
    creado_en: UtcDatetime
    ultimo_acceso: UtcDatetime | None


class UsuarioCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    email: str = Field(min_length=3, max_length=254)
    rol: str
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=1024)


class UsuarioEditar(BaseModel):
    """Solo los campos que se envían cambian."""

    nombre: str | None = Field(default=None, min_length=1, max_length=200)
    email: str | None = Field(default=None, min_length=3, max_length=254)
    rol: str | None = None
    activo: bool | None = None