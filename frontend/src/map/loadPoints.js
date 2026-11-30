import { getEntity } from "../entities/registry";
import { loadRelatedRows } from "../entities/queries";
import { getMapPoints } from "./points";

export function getPointsKey(points) {
  return `${points.entity}/${points.lon}/${points.lat}/${points.label ?? ""}`;
}

export async function loadMapPoints(points, entity, record) {
  const rows = await loadRelatedRows(entity.key, record.id, points.entity);
  const { displayField } = getEntity(points.entity);
  return getMapPoints(points, rows, displayField);
}