from dataclasses import dataclass, field

from sqlalchemy.orm import InstrumentedAttribute, selectinload
from sqlalchemy.orm.interfaces import LoaderOption

from app.models import (
    Aue,
    Base,
    Convocatoria,
    DocumentoDnsh,
    EstadoActuacion,
    EstadoIijj,
    ObjetivoDnsh,
    Proyecto,
    Subtema,
    Tema,
    TipoIijj,
)
from app.schemas.catalogos import (
    AueOut,
    CatalogoColorOut,
    ConvocatoriaOut,
    DocumentoDnshOut,
    ObjetivoDnshOut,
    SubtemaOut,
    TemaOut,
)
from app.schemas.proyectos import ProyectoDetalleOut, ProyectoOut
from app.schemas.types import ApiModel


@dataclass(frozen=True)
class Resource:
    model: type[Base]
    schema: type[ApiModel]
    detail_schema: type[ApiModel] | None = None
    filters: dict[str, InstrumentedAttribute] = field(default_factory=dict)
    order_by: tuple[InstrumentedAttribute, ...] = ()
    detail_options: tuple[LoaderOption, ...] = ()
    roles: tuple[str, ...] = ()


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
        ),
    ),
}