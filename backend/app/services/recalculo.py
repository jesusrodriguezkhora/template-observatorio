"""Recalcula los campos calculados a partir de los datos cargados a mano.

Se recalcula todo de una vez: son pocos registros y así nunca quedan totales
desactualizados. El orden importa: la actuación suma importes de sus
instrumentos jurídicos, y el proyecto suma los de sus actuaciones.
"""

from datetime import date, timedelta

from sqlalchemy import Integer, case, cast, func, select, update
from sqlalchemy.orm import Session

from app.models import (
    Actuacion,
    Iijj,
    OtraFuenteActuacion,
    Proyecto,
    TipologiaActuacion,
)


def _sum(column, *conditions):
    """Suma de una columna como subconsulta; 0 si no hay filas."""
    return (
        select(func.coalesce(func.sum(column), 0)).where(*conditions).scalar_subquery()
    )


def _count(*conditions):
    """Número de filas que cumplen las condiciones, como subconsulta."""
    return select(func.count()).where(*conditions).scalar_subquery()


def _percent(part, total):
    """part / total × 100 con 2 decimales; 0 si el total es 0."""
    return case(
        (total > 0, func.round(part * 100.0 / total, 2)),
        else_=0,
    )


def _update(model, **values):
    """UPDATE de toda la tabla sin tocar actualizado_en (no es una edición)."""
    return (
        update(model)
        .values(**values, actualizado_en=model.actualizado_en)
        .execution_options(synchronize_session=False)
    )


def _share(amount, percent):
    """amount × percent / 100, redondeado al céntimo (los importes van en céntimos)."""
    return cast(func.round(amount * percent / 100.0), Integer)


def _recalcular_actuaciones(session: Session) -> None:
    de_actuacion = Iijj.id_actuacion == Actuacion.id
    del_proyecto = Proyecto.id == Actuacion.id_proyecto
    cofinanciacion = (
        select(Proyecto.porcentaje_cofinanciacion).where(del_proyecto).scalar_subquery()
    )
    es_pai = select(Proyecto.es_pai).where(del_proyecto).scalar_subquery()
    session.execute(
        _update(
            Actuacion,
            coste_total=_sum(Iijj.importe_adjudicacion_con_iva, de_actuacion),
            ejecutado=_sum(Iijj.ejecutado, de_actuacion),
            feder_solicitado=_share(Actuacion.presupuesto_solicitado, cofinanciacion),
            feder_concedido=_share(Actuacion.presupuesto_concedido, cofinanciacion),
            importe_adjudicacion_pai=case(
                (es_pai, _sum(Iijj.importe_imputado_pai, de_actuacion)),
                else_=None,
            ),
        )
    )

    # Segunda pasada: usa coste_total y feder_concedido recién calculados.
    otras = _sum(
        OtraFuenteActuacion.financiacion,
        OtraFuenteActuacion.id_actuacion == Actuacion.id,
    )
    session.execute(
        _update(
            Actuacion,
            aportacion_municipal=case(
                (
                    Actuacion.otras_fuentes,
                    Actuacion.coste_total - Actuacion.feder_concedido - otras,
                ),
                else_=None,
            ),
        )
    )


def _recalcular_tipologias(session: Session) -> None:
    solicitado = (
        select(Actuacion.presupuesto_solicitado)
        .where(Actuacion.id == TipologiaActuacion.id_actuacion)
        .scalar_subquery()
    )
    session.execute(
        _update(
            TipologiaActuacion,
            porcentaje=_percent(TipologiaActuacion.importe, solicitado),
        )
    )


def duracion_meses(inicio: date | None, fin: date | None) -> int | None:
    """Meses completos entre inicio y fin, contando el día de fin.

    Del 01/01/2026 al 31/12/2026 son 12 meses; del 28/04 al 28/08, 4.
    """
    if inicio is None or fin is None:
        return None
    hasta = fin + timedelta(days=1)
    meses = (hasta.year - inicio.year) * 12 + hasta.month - inicio.month
    if hasta.day < inicio.day:
        meses -= 1
    return max(meses, 0)


def _recalcular_iijj(session: Session) -> None:
    filas = session.execute(select(Iijj.id, Iijj.fecha_inicio, Iijj.fecha_fin)).all()
    for id_, inicio, fin in filas:
        session.execute(
            _update(Iijj, duracion_meses=duracion_meses(inicio, fin)).where(
                Iijj.id == id_
            )
        )


def _recalcular_proyectos(session: Session) -> None:
    de_proyecto = Actuacion.id_proyecto == Proyecto.id
    iijj_de_proyecto = (Iijj.id_actuacion == Actuacion.id, de_proyecto)

    session.execute(
        _update(
            Proyecto,
            n_actuaciones=_count(de_proyecto),
            n_iijj=_count(*iijj_de_proyecto),
            presupuesto_ejecutado=_sum(Actuacion.ejecutado, de_proyecto),
            presupuesto_solicitado=_sum(Actuacion.presupuesto_solicitado, de_proyecto),
            presupuesto_concedido=_sum(Actuacion.presupuesto_concedido, de_proyecto),
            feder_solicitado=_sum(Actuacion.feder_solicitado, de_proyecto),
            feder_concedido=_sum(Actuacion.feder_concedido, de_proyecto),
            presupuesto_adjudicado=_sum(Actuacion.coste_total, de_proyecto),
        )
    )
    # Segunda pasada: usa los totales que acaba de escribir la primera.
    session.execute(
        _update(
            Proyecto,
            pendiente_justificar=Proyecto.presupuesto_concedido
            - Proyecto.presupuesto_ejecutado,
            porcentaje_ejecucion=_percent(
                Proyecto.presupuesto_ejecutado, Proyecto.presupuesto_concedido
            ),
        )
    )


def recalcular(session: Session) -> None:
    """Recalcula todos los campos calculados. No hace commit."""
    _recalcular_actuaciones(session)
    _recalcular_tipologias(session)
    _recalcular_iijj(session)
    _recalcular_proyectos(session)
    session.expire_all()