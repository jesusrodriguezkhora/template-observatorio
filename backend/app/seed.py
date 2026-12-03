"""Datos de prueba para desarrollo.

Uso (desde backend/, con la base de datos ya migrada):
    python -m app.seed
"""

import sys
from datetime import date

from sqlalchemy import func, select

from app.config import get_settings
from app.db import SessionLocal
from app.models import (
    Aue,
    Convocatoria,
    DocumentoProyecto,
    HitoProyecto,
    ObjetivoProyecto,
    Proyecto,
    Subtema,
    Tema,
)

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
    Aue(id="OE1", descripcion="Ordenar el territorio y hacer un uso racional del suelo"),
    Aue(id="OE3", descripcion="Prevenir y reducir los efectos del cambio climático"),
    Aue(id="OE5", descripcion="Favorecer la proximidad y la movilidad sostenible"),
]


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


def main() -> int:
    if get_settings().environment == "production":
        print("No se cargan datos de prueba en producción.")
        return 1

    with SessionLocal() as session:
        if session.scalar(select(func.count()).select_from(Proyecto)):
            print("La base de datos ya tiene datos; no se carga nada.")
            return 1
        session.add_all([*CONVOCATORIAS, *TEMAS, *AUE])
        session.flush()
        session.add_all([*SUBTEMAS, *PROYECTOS])
        session.commit()

    print(
        f"Cargados: {len(CONVOCATORIAS)} convocatoria, {len(TEMAS)} temas, "
        f"{len(SUBTEMAS)} subtemas, {len(AUE)} AUE y {len(PROYECTOS)} proyectos."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())