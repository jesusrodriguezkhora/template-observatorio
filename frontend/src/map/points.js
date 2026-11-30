import { getDetailPath } from "../entities/paths";

function toCoordinate(value, min, max) {
  if (value === null || value === undefined || value === "") {
    return null;
  }
  const number = Number(value);
  return Number.isFinite(number) && number >= min && number <= max
    ? number
    : null;
}

export function getMapPoints(config, rows, displayField) {
  return rows.flatMap((row, index) => {
    const lon = toCoordinate(row[config.lon], -180, 180);
    const lat = toCoordinate(row[config.lat], -90, 90);
    if (lon === null || lat === null) {
      return [];
    }
    return [
      {
        key: String(row.id),
        label: String(row[config.label ?? displayField] ?? ""),
        path: getDetailPath(config.entity, row.id),
        position: [lat, lon],
        slot: index,
      },
    ];
  });
}