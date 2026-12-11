from datetime import date

from app.schemas.types import ApiModel, Euros, Ids


class UbicacionOut(ApiModel):
    orden: int
    latitud: float
    longitud: float


class IndicadorOut(ApiModel):
    codigo: str
    descripcion: str
    tipo: str
    meta: float
    unidad: str
    real: float | None


class TipologiaActuacionOut(ApiModel):
    id_dato: str
    titulo: str
    tipo: str
    descripcion: str
    importe: Euros
    porcentaje: float
    ambito_territorial: str | None


class AlertaOut(ApiModel):
    tipo: str
    nivel: str
    titulo: str
    detalle: str


class ClimateProofingOut(ApiModel):
    vida_util: bool
    evaluacion: bool
    firmado: bool | None
    documento: str | None


class DnshOut(ApiModel):
    subtipo: str
    objetivos: Ids


class OtraFuenteOut(ApiModel):
    id: int
    nombre: str
    financiacion: Euros


class AgrupacionPaiOut(ApiModel):
    id_actuacion_pai: str


class ActuacionOut(ApiModel):
    id: str
    id_proyecto: str
    nombre: str
    estado: str
    operacion_destacada: bool
    fecha_inicio: date | None
    fecha_fin: date | None
    descripcion: str
    coste_total: Euros
    presupuesto_solicitado: Euros
    feder_solicitado: Euros
    presupuesto_concedido: Euros
    feder_concedido: Euros
    importe_adjudicacion_pai: Euros
    ejecutado: Euros
    otras_fuentes: bool
    iva_financiable: bool
    aportacion_municipal: Euros
    porcentaje_costes_indirectos: float
    genera_ingresos: str
    concejalia: str
    temas: Ids
    subtemas: Ids
    aue: Ids
    ubicaciones: list[UbicacionOut]


class ActuacionDetalleOut(ActuacionOut):
    indicadores: list[IndicadorOut]
    tipologias: list[TipologiaActuacionOut]
    climate_proofing: ClimateProofingOut | None
    dnsh: list[DnshOut]
    otras_fuentes_detalle: list[OtraFuenteOut]
    importe_otras_fuentes: Euros
    alertas: list[AlertaOut]
    agrupaciones_pai: list[AgrupacionPaiOut]