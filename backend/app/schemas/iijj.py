from datetime import date

from app.schemas.types import ApiModel, Euros


class TipologiaIijjOut(ApiModel):
    id_dato: str
    titulo: str
    tipo: str
    descripcion: str
    importe: Euros


class IijjOut(ApiModel):
    id: str
    id_actuacion: str
    nombre: str
    tipo: str
    estado: str
    numero_expediente: str
    descripcion: str
    enlace_placsp: str | None
    fecha_inicio: date | None
    fecha_fin: date | None
    duracion_meses: int | None
    adjudicatario: str | None
    importe_licitacion_sin_iva: Euros
    importe_licitacion_con_iva: Euros
    importe_adjudicacion_sin_iva: Euros
    importe_adjudicacion_con_iva: Euros
    importe_imputado_pai: Euros
    fecha_redaccion: date | None
    fecha_licitacion: date | None
    fecha_adjudicacion: date | None
    fecha_formalizado: date | None
    fecha_ejecucion: date | None
    fecha_modificado: date | None
    fecha_finalizacion: date | None


class IijjDetalleOut(IijjOut):
    tipologias: list[TipologiaIijjOut]