from dataclasses import dataclass, field

from sqlalchemy.orm import InstrumentedAttribute, selectinload
from sqlalchemy.orm.interfaces import LoaderOption

from app.models import (
    Actuacion,
    Aue,
    Base,
    Convocatoria,
    DnshActuacion,
    DocumentoDnsh,
    EstadoActuacion,
    EstadoIijj,
    Iijj,
    ObjetivoDnsh,
    Proyecto,
    Subtema,
    Tema,
    TipoIijj,
)
from app.schemas.actuaciones import ActuacionDetalleOut, ActuacionOut
from app.schemas.catalogos import (
    AueOut,
    CatalogoColorOut,
    ConvocatoriaOut,
    DocumentoDnshOut,
    ObjetivoDnshOut,
    SubtemaOut,
    TemaOut,
)
from app.schemas.iijj import IijjDetalleOut, IijjOut
from app.schemas.proyectos import ProyectoDetalleOut, ProyectoOut
from app.schemas.types import ApiModel


@dataclass(frozen=True)
class Resource:
    model: type[Base]
    schema: type[ApiModel]
    detail_schema: type[ApiModel] | None = None
    filters: dict[str, InstrumentedAttribute] = field(default_factory=dict)
    order_by: tuple[InstrumentedAttribute, ...] = ()
    list_options: tuple[LoaderOption, ...] = ()
    detail_options: tuple[LoaderOption, ...] = ()
    roles: tuple[str, ...] = ()


# Lo que lleva cada actuación en el listado (mapas, etiquetas de temas…).
ACTUACION_LIST_OPTIONS = (
    selectinload(Actuacion.temas),
    selectinload(Actuacion.subtemas),
    selectinload(Actuacion.aue),
    selectinload(Actuacion.ubicaciones),
)

RESOURCES: dict[str, Resource] = {
    "temas": Resource(model=Tema, schema=TemaOut, order_by=(Tema.titulo,)),
    "subtemas": Resource(
        model=Subtema,
        schema=SubtemaOut,
        filters={"id_tema": Subtema.id_tema},
        order_by=(Subtema.titulo,),
    ),
    "aue": Resource(model=Aue, schema=AueOut, order_by=(Aue.id,)),
    "objetivos_dnsh": Resource(
        model=ObjetivoDnsh, schema=ObjetivoDnshOut, order_by=(ObjetivoDnsh.id,)
    ),
    "documentos_dnsh": Resource(
        model=DocumentoDnsh,
        schema=DocumentoDnshOut,
        filters={"id_objetivo": DocumentoDnsh.id_objetivo},
        order_by=(DocumentoDnsh.id,),
    ),
    "tipos_iijj": Resource(
        model=TipoIijj, schema=CatalogoColorOut, order_by=(TipoIijj.id,)
    ),
    "estados_actuacion": Resource(
        model=EstadoActuacion,
        schema=CatalogoColorOut,
        order_by=(EstadoActuacion.id,),
    ),
    "estados_iijj": Resource(
        model=EstadoIijj, schema=CatalogoColorOut, order_by=(EstadoIijj.id,)
    ),
    "convocatorias": Resource(
        model=Convocatoria, schema=ConvocatoriaOut, order_by=(Convocatoria.id,)
    ),
    "proyectos": Resource(
        model=Proyecto,
        schema=ProyectoOut,
        detail_schema=ProyectoDetalleOut,
        filters={"convocatoria": Proyecto.convocatoria},
        order_by=(Proyecto.id,),
        detail_options=(
            selectinload(Proyecto.objetivos),
            selectinload(Proyecto.hitos),
            selectinload(Proyecto.documentos),
            selectinload(Proyecto.actuaciones).options(
                *ACTUACION_LIST_OPTIONS, selectinload(Actuacion.tipologias)
            ),
        ),
    ),
    "actuaciones": Resource(
        model=Actuacion,
        schema=ActuacionOut,
        detail_schema=ActuacionDetalleOut,
        filters={
            "id_proyecto": Actuacion.id_proyecto,
            "estado": Actuacion.estado,
        },
        order_by=(Actuacion.id,),
        list_options=ACTUACION_LIST_OPTIONS,
        detail_options=(
            *ACTUACION_LIST_OPTIONS,
            selectinload(Actuacion.indicadores),
            selectinload(Actuacion.tipologias),
            selectinload(Actuacion.climate_proofing),
            selectinload(Actuacion.dnsh).selectinload(DnshActuacion.objetivos),
            selectinload(Actuacion.otras_fuentes_detalle),
            selectinload(Actuacion.agrupaciones_pai),
            selectinload(Actuacion.proyecto).selectinload(Proyecto.hitos),
        ),
    ),
    "iijj": Resource(
        model=Iijj,
        schema=IijjOut,
        detail_schema=IijjDetalleOut,
        filters={
            "id_actuacion": Iijj.id_actuacion,
            "tipo": Iijj.tipo,
            "estado": Iijj.estado,
        },
        order_by=(Iijj.id,),
        detail_options=(selectinload(Iijj.tipologias),),
    ),
}