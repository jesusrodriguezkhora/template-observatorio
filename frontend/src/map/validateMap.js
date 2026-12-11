function isFieldName(value) {
  return typeof value === "string" && value !== "";
}

export function validatePoints(points) {
  if (points === undefined) {
    return [];
  }
  if (points === null || typeof points !== "object" || Array.isArray(points)) {
    return ['"points" debe ser { entity, lon, lat }'];
  }
  const errors = [];
  if (points.entity !== undefined && !isFieldName(points.entity)) {
    errors.push('"points.entity" debe ser el nombre de una entidad');
  }
  if (!isFieldName(points.lon) || !isFieldName(points.lat)) {
    errors.push('"points" necesita los campos "lon" y "lat"');
  }
  if (points.locations !== undefined && !isFieldName(points.locations)) {
    errors.push('"points.locations" debe ser el nombre de un campo');
  }
  if (points.label !== undefined && !isFieldName(points.label)) {
    errors.push('"points.label" debe ser el nombre de un campo');
  }
  return errors;
}