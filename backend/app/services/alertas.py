"""Alertas automáticas de una actuación (de importe y temporales).

Se calculan al pedir la ficha: no se guardan. Los umbrales están en
config.py (ALERTAS_*).
"""

from dataclasses import dataclass
from datetime import date

from app.config import Settings

AVISO = "aviso"
CRITICO = "critico"


@dataclass(frozen=True)
class Alerta:
    tipo: str  # "importe" o "temporal"
    nivel: str  # AVISO o CRITICO
    titulo: str
    detalle: str


def _euros(cents: int) -> str:
    """1234567 céntimos → "12.345,67 €"."""
    texto = f"{cents / 100:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return f"{texto} €"


def _fecha(valor: date) -> str:
    return valor.strftime("%d/%m/%Y")


def _plazo(dias: int) -> str:
    """Texto del tiempo que queda (o que ha pasado) hasta una fecha."""
    if dias < 0:
        return "Vencida hace 1 día" if dias == -1 else f"Vencida hace {-dias} días"
    if dias == 0:
        return "Vence hoy"
    if dias < 7:
        return "Queda 1 día" if dias == 1 else f"Quedan {dias} días"
    semanas = dias // 7
    return "Queda 1 semana" if semanas == 1 else f"Quedan {semanas} semanas"


def _distribucion(actuacion) -> Alerta | None:
    coste, adjudicado = actuacion.coste_total, actuacion.importe_adjudicacion_pai
    if coste is None or adjudicado is None:
        return None
    resto = coste - adjudicado
    if actuacion.otras_fuentes:
        otras = actuacion.importe_otras_fuentes
        if resto <= otras:
            return None
        detalle = (
            f"El coste total menos lo adjudicado al PAI ({_euros(resto)}) "
            f"supera las otras fuentes ({_euros(otras)})."
        )
    else:
        if resto == 0:
            return None
        detalle = (
            f"El coste total ({_euros(coste)}) no coincide con lo adjudicado "
            f"al PAI ({_euros(adjudicado)}): diferencia de {_euros(resto)}."
        )
    return Alerta("importe", AVISO, "Distribución de la financiación", detalle)


def _ejecucion(actuacion, umbral: float) -> Alerta | None:
    coste, ejecutado = actuacion.coste_total, actuacion.ejecutado
    if not coste or ejecutado is None or ejecutado < coste * umbral:
        return None
    porcentaje = ejecutado / coste * 100
    nivel = CRITICO if ejecutado > coste else AVISO
    detalle = (
        f"Ejecutado {_euros(ejecutado)}: {porcentaje:.0f} % del coste total "
        f"({_euros(coste)})."
    )
    return Alerta("importe", nivel, "Ejecución", detalle)


def _fin_plazo(actuacion, hoy: date, settings: Settings) -> Alerta | None:
    fin = actuacion.fecha_fin
    if fin is None or actuacion.estado in settings.alertas_estados_cierre:
        return None
    dias = (fin - hoy).days
    if dias >= settings.alertas_dias_aviso:
        return None
    nivel = CRITICO if dias < 0 else AVISO
    detalle = f"{_plazo(dias)} · fin {_fecha(fin)}"
    return Alerta("temporal", nivel, "Plazo de la actuación", detalle)


def _proximo_hito(actuacion, hoy: date, settings: Settings) -> Alerta | None:
    futuros = [hito for hito in actuacion.proyecto.hitos if hito.fecha_fin >= hoy]
    if not futuros:
        return None
    hito = min(futuros, key=lambda h: h.fecha_fin)
    dias = (hito.fecha_fin - hoy).days
    if dias >= settings.alertas_dias_aviso:
        return None
    detalle = f"{_plazo(dias)} · {hito.titulo} ({_fecha(hito.fecha_fin)})"
    return Alerta("temporal", AVISO, "Próximo hito del proyecto", detalle)


def calcular_alertas(actuacion, hoy: date, settings: Settings) -> list[Alerta]:
    """Necesita cargados: otras_fuentes_detalle y proyecto.hitos."""
    candidatas = [
        _distribucion(actuacion),
        _ejecucion(actuacion, settings.alertas_umbral_ejecutado),
        _fin_plazo(actuacion, hoy, settings),
        _proximo_hito(actuacion, hoy, settings),
    ]
    return [alerta for alerta in candidatas if alerta is not None]