from datetime import date

from app.schemas.types import ApiModel, Euros, Ids


class ObjetivoProyectoOut(ApiModel):
    orden: int
    descripcion: str


class HitoProyectoOut(ApiModel):
    id: int
    titulo: str
    fecha_fin: date
    descripcion: str


class TipologiaProyectoOut(ApiModel):
    id_dato: str
    titulo: str
    importe: Euros


class DocumentoProyectoOut(ApiModel):
    id: int
    titulo: str
    enlace: str | None


class ProyectoOut(ApiModel):
    id: str
    nombre: str
    nombre_corto: str | None
    programa: str
    tipo_proyecto: str
    es_pai: bool
    descripcion: str
    area_coordinadora: str
    convocatoria: str
    porcentaje_cofinanciacion: float
    iva_financiable: bool
    fecha_inicio: date
    fecha_fin: date
    fecha_resolucion: date | None
    enlace_resolucion: str | None
    n_actuaciones: int
    n_iijj: int
    presupuesto_solicitado: Euros
    presupuesto_concedido: Euros
    feder_solicitado: Euros
    feder_concedido: Euros
    presupuesto_adjudicado: Euros
    presupuesto_ejecutado: Euros
    pendiente_justificar: Euros
    porcentaje_ejecucion: float


class ProyectoDetalleOut(ProyectoOut):
    objetivos: list[ObjetivoProyectoOut]
    hitos: list[HitoProyectoOut]
    documentos: list[DocumentoProyectoOut]
    # Reunidos de sus actuaciones.
    temas: Ids
    subtemas: Ids
    aue: Ids
    tipologias: list[TipologiaProyectoOut]