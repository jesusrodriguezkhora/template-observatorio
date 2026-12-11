from datetime import date

from pydantic import model_validator

from app.schemas.types import ApiModel, Euros


class TipologiaIijjOut(ApiModel):
    titulo: str
    tipo: str
    importe: Euros | None
    ambito_territorial: str | None
    # Calculado en IijjDetalleOut: importe / adjudicación con IVA × 100.
    porcentaje: float | None = None


class IijjOut(ApiModel):
    id: str
    id_actuacion: str
    nombre: str
    tipo: str
    estado: str
    numero_expediente: str | None
    descripcion: str | None
    enlace_placsp: str | None
    fecha_inicio: date | None
    fecha_fin: date | None
    duracion_meses: int | None
    adjudicatario: str | None
    importe_licitacion_con_iva: Euros
    importe_adjudicacion_con_iva: Euros
    importe_imputado_pai: Euros
    ejecutado: Euros
    fecha_redaccion: date | None
    fecha_licitacion: date | None
    fecha_adjudicacion: date | None
    fecha_formalizado: date | None
    fecha_modificado: date | None
    fecha_finalizacion: date | None


class IijjDetalleOut(IijjOut):
    tipologias: list[TipologiaIijjOut]

    @model_validator(mode="after")
    def _porcentaje_tipologias(self) -> "IijjDetalleOut":
        """Peso de cada tipología en el contrato (sin adjudicación, vacío)."""
        total = self.importe_adjudicacion_con_iva
        for tipologia in self.tipologias:
            if total and tipologia.importe is not None:
                tipologia.porcentaje = round(tipologia.importe / total * 100, 2)
        return self