from app.schemas.types import ApiModel


class TemaOut(ApiModel):
    id: str
    titulo: str
    color1: str | None
    color2: str | None


class SubtemaOut(ApiModel):
    id: str
    id_tema: str
    titulo: str


class AueOut(ApiModel):
    id: str
    descripcion: str


class ObjetivoDnshOut(ApiModel):
    id: str
    titulo: str
    etiqueta: str


class DocumentoDnshOut(ApiModel):
    id: str
    id_objetivo: str
    titulo: str


class CatalogoColorOut(ApiModel):
    id: str
    titulo: str
    color: str | None


class ConvocatoriaOut(ApiModel):
    id: str