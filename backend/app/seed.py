"""Datos de prueba para desarrollo.

Uso (desde backend/, con la base de datos ya migrada):
    python -m app.seed
"""

import sys
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select

from app.config import get_settings
from app.db import SessionLocal
from app.models import (
    Actuacion,
    AgrupacionPai,
    Aue,
    ClimateProofingActuacion,
    Convocatoria,
    DnshActuacion,
    DocumentoProyecto,
    EstadoActuacion,
    EstadoIijj,
    HitoProyecto,
    Iijj,
    IndicadorActuacion,
    ObjetivoDnsh,
    ObjetivoProyecto,
    OtraFuenteActuacion,
    Proyecto,
    Subtema,
    Tema,
    TipoIijj,
    TipologiaActuacion,
    TipologiaIijj,
    UbicacionActuacion,
)

from app.services.recalculo import recalcular

CONVOCATORIAS = [Convocatoria(id="Orden HAC/1072/2024")]

TEMAS = [
    Tema(id="1", titulo="Medioambiente", color1="#E8F5E9", color2="#2E7D32"),
    Tema(id="2", titulo="Cultura", color1="#FCE4EC", color2="#AD1457"),
    Tema(id="3", titulo="Movilidad", color1="#FFF3E0", color2="#E65100"),
]

SUBTEMAS = [
    Subtema(id="1", id_tema="1", titulo="Infraestructura verde"),
    Subtema(id="2", id_tema="2", titulo="Patrimonio cultural"),
    Subtema(id="3", id_tema="3", titulo="Movilidad activa (bici y peatón)"),
]

AUE = [
    Aue(
        id="OE1", descripcion="Ordenar el territorio y hacer un uso racional del suelo"
    ),
    Aue(id="OE3", descripcion="Prevenir y reducir los efectos del cambio climático"),
    Aue(id="OE5", descripcion="Favorecer la proximidad y la movilidad sostenible"),
]


ESTADOS_ACTUACION = [
    EstadoActuacion(id="1", titulo="Planificada", color="#9E9E9E"),
    EstadoActuacion(id="2", titulo="Iniciada", color="#2E7D32"),
]

OBJETIVOS_DNSH = [
    ObjetivoDnsh(
        id="1", titulo="Mitigación del cambio climático", etiqueta="Mitigación"
    ),
    ObjetivoDnsh(
        id="2", titulo="Adaptación al cambio climático", etiqueta="Adaptación"
    ),
]

TIPOS_IIJJ = [
    TipoIijj(id="1", titulo="Obra", color="#1565C0"),
    TipoIijj(id="2", titulo="Servicio", color="#6A1B9A"),
]

ESTADOS_IIJJ = [
    EstadoIijj(id="1", titulo="Licitación", color="#EF6C00"),
    EstadoIijj(id="2", titulo="Formalizado", color="#2E7D32"),
]


def cents(euros: str) -> int:
    return int(Decimal(euros) * 100)


def objetivos(*descripciones: str) -> list[ObjetivoProyecto]:
    return [
        ObjetivoProyecto(orden=orden, descripcion=texto)
        for orden, texto in enumerate(descripciones, start=1)
    ]


PROYECTOS = [
    Proyecto(
        id="PAI",
        nombre="Plan de Actuación Integrado de ejemplo",
        nombre_corto="PAI de ejemplo",
        programa="FEDER Plurirregional de España 2021-2027",
        tipo_proyecto="PAI",
        es_pai=True,
        descripcion="Plan de ejemplo con varias actuaciones en barrios vulnerables.",
        area_coordinadora="Área de Fondos Europeos",
        convocatoria="Orden HAC/1072/2024",
        porcentaje_cofinanciacion=60,
        iva_financiable=True,
        fecha_inicio=date(2026, 1, 16),
        fecha_fin=date(2030, 12, 31),
        fecha_resolucion=date(2026, 1, 16),
        enlace_resolucion="https://www.boe.es/",
        objetivos=objetivos(
            "Impulsar la resiliencia climática mediante infraestructura verde.",
            "Favorecer la diversificación económica del turismo.",
        ),
        hitos=[
            HitoProyecto(
                titulo="Hito de gasto",
                fecha_fin=date(2027, 3, 31),
                descripcion="70 % del gasto seleccionado y 20 % de la ayuda justificada.",
            )
        ],
        documentos=[
            DocumentoProyecto(
                titulo="Plan de Actuación Integrado",
                enlace="https://example.org/pai.pdf",
            )
        ],
    ),
    Proyecto(
        id="MOV",
        nombre="Plan de movilidad sostenible",
        programa="Fondos propios",
        tipo_proyecto="Plan municipal",
        es_pai=False,
        descripcion="Actuaciones para reducir el uso del vehículo privado.",
        area_coordinadora="Área de Movilidad",
        convocatoria="Orden HAC/1072/2024",
        porcentaje_cofinanciacion=0,
        iva_financiable=False,
        fecha_inicio=date(2026, 3, 1),
        fecha_fin=date(2029, 6, 30),
    ),
]


def actuaciones(session) -> list[Actuacion]:
    """Dos actuaciones del PAI: una con todas sus tablas y otra mínima."""
    tema, subtema, aue = (
        session.get(Tema, "1"),
        session.get(Subtema, "1"),
        session.get(Aue, "OE3"),
    )
    completa = Actuacion(
        id="P1.O1",
        id_proyecto="PAI",
        nombre="Regeneración de un espacio patrimonial y su entorno",
        estado="2",
        operacion_destacada=True,
        fecha_inicio=date(2026, 6, 12),
        fecha_fin=date(2030, 12, 31),
        descripcion="Recuperación de un conjunto histórico como espacio cultural.",
        coste_total=cents("1500000"),
        coste_subvencionable=cents("1500000"),
        presupuesto_solicitado=cents("1000000"),
        feder_solicitado=cents("600000"),
        presupuesto_concedido=cents("726900"),
        feder_concedido=cents("436140"),
        ejecutado=cents("33797.47"),
        otras_fuentes=True,
        iva_financiable=True,
        porcentaje_costes_indirectos=7,
        genera_ingresos="Por confirmar",
        concejalia="Patrimonio y Cultura",
        ubicaciones=[
            UbicacionActuacion(orden=1, latitud=37.975586, longitud=-0.6847),
            UbicacionActuacion(orden=2, latitud=37.97412, longitud=-0.68305),
        ],
        temas=[tema],
        subtemas=[subtema],
        aue=[aue],
        indicadores=[
            IndicadorActuacion(
                codigo="RCO77",
                descripcion="Número de infraestructuras culturales y turísticas apoyadas",
                tipo="Realización",
                meta=1,
                unidad="unidad",
            )
        ],
        tipologias=[
            TipologiaActuacion(
                id_dato="P1.A1",
                titulo="Regeneración del edificio",
                tipo="4 Patrimonio urbano, turismo y cultura",
                descripcion="4.1 Rehabilitación y protección del patrimonio urbano",
                importe=cents("900000"),
                ambito_territorial="TI166",
            ),
            TipologiaActuacion(
                id_dato="P1.A2",
                titulo="Regeneración del entorno",
                tipo="2 Gestión sostenible de los recursos y medioambiente",
                descripcion="2.7 Lucha contra la contaminación",
                importe=cents("100000"),
                ambito_territorial="TI079",
            ),
        ],
        climate_proofing=ClimateProofingActuacion(
            vida_util=True, evaluacion=True, firmado=False
        ),
        dnsh=[DnshActuacion(subtipo="4.1", objetivos=[session.get(ObjetivoDnsh, "1")])],
        otras_fuentes_detalle=[
            OtraFuenteActuacion(
                nombre="Subvención autonómica", financiacion=cents("400000")
            )
        ],
        agrupaciones_pai=[
            AgrupacionPai(id_actuacion_pai="P1.A1"),
            AgrupacionPai(id_actuacion_pai="P1.A2"),
        ],
        iijj=[
            Iijj(
                id="21209/2021",
                nombre="Redacción del proyecto y dirección de obra",
                tipo="2",
                estado="2",
                numero_expediente="21209/2021",
                descripcion="Redacción del proyecto, dirección de obra y coordinación.",
                fecha_inicio=date(2022, 4, 28),
                fecha_fin=date(2022, 8, 28),
                adjudicatario="Estudio de arquitectura de ejemplo",
                importe_licitacion_sin_iva=cents("600000"),
                importe_licitacion_con_iva=cents("726000"),
                importe_adjudicacion_sin_iva=cents("546000"),
                importe_adjudicacion_con_iva=cents("660660"),
                importe_imputado_pai=cents("337974.76"),
                fecha_licitacion=date(2021, 11, 15),
                fecha_adjudicacion=date(2022, 3, 1),
                fecha_formalizado=date(2022, 4, 28),
                tipologias=[
                    TipologiaIijj(
                        id_dato="P1.A1",
                        titulo="Regeneración del edificio",
                        tipo="4 Patrimonio urbano, turismo y cultura",
                        descripcion="4.1 Rehabilitación y protección del patrimonio urbano",
                        importe=cents("337974.76"),
                    )
                ],
            ),
            Iijj(
                id="70080/2026",
                nombre="Dirección facultativa de la obra",
                tipo="2",
                estado="1",
                numero_expediente="70080/2026",
                descripcion="Dirección facultativa y coordinación de seguridad y salud.",
            ),
        ],
    )
    minima = Actuacion(
        id="P1.O2",
        id_proyecto="PAI",
        nombre="Programa de dinamización sociocultural",
        estado="1",
        descripcion="Programa cultural con asociaciones de los barrios.",
        coste_total=cents("580800"),
        coste_subvencionable=cents("580800"),
        presupuesto_solicitado=cents("580800"),
        feder_solicitado=cents("348480"),
        presupuesto_concedido=cents("422156.89"),
        feder_concedido=cents("253294.14"),
        ejecutado=0,
        iva_financiable=True,
        porcentaje_costes_indirectos=7,
        genera_ingresos="No",
        concejalia="Cultura",
    )
    return [completa, minima]


def main() -> int:
    if get_settings().environment == "production":
        print("No se cargan datos de prueba en producción.")
        return 1

    with SessionLocal() as session:
        if session.scalar(select(func.count()).select_from(Proyecto)):
            print("La base de datos ya tiene datos; no se carga nada.")
            return 1
        session.add_all(
            [
                *CONVOCATORIAS,
                *TEMAS,
                *AUE,
                *ESTADOS_ACTUACION,
                *OBJETIVOS_DNSH,
                *TIPOS_IIJJ,
                *ESTADOS_IIJJ,
            ]
        )
        session.flush()
        session.add_all([*SUBTEMAS, *PROYECTOS])
        session.flush()
        session.add_all(actuaciones(session))
        session.flush()
        recalcular(session)
        session.commit()

    print(
        f"Cargados: {len(CONVOCATORIAS)} convocatoria, {len(TEMAS)} temas, "
        f"{len(SUBTEMAS)} subtemas, {len(AUE)} AUE, {len(PROYECTOS)} proyectos "
        "y 2 actuaciones con 2 instrumentos jurídicos."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())