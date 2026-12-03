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

function getLocations(config, row) {
  if (!config.locations) {
    return [row];
  }
  const locations = row[config.locations];
  return Array.isArray(locations) ? locations : [];
}

export function getMapPoints(config, rows, displayField) {
  return rows.flatMap((row, slot) =>
    getLocations(config, row).flatMap((location, index) => {
      const lon = toCoordinate(location[config.lon], -180, 180);
      const lat = toCoordinate(location[config.lat], -90, 90);
      if (lon === null || lat === null) {
        return [];
      }
      return [
        {
          key: `${row.id}/${index}`,
          label: String(row[config.label ?? displayField] ?? ""),
          path: getDetailPath(config.entity, row.id),
          position: [lat, lon],
          slot,
        },
      ];
    }),
  );
}