import { getEntity } from "../entities/registry";
import { loadRelatedRows } from "../entities/queries";
import { getMapPoints } from "./points";

export function getPointsKey(points) {
  return [
    points.entity,
    points.locations ?? "",
    points.lon,
    points.lat,
    points.label ?? "",
  ].join("/");
}

export async function loadMapPoints(points, entity, record) {
  // Sin "entity": los puntos son las ubicaciones del propio registro.
  if (!points.entity) {
    return getMapPoints({ ...points, entity: entity.key }, [record], entity.displayField);
  }
  const rows = await loadRelatedRows(entity.key, record.id, points.entity);
  const { displayField } = getEntity(points.entity);
  return getMapPoints(points, rows, displayField);
}