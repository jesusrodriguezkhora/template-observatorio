import { getFieldValue, isEmptyValue } from "../columns/helpers";

// Etiquetas junto al título. Con catálogo: el valor es un id y sale su
// texto. Sin catálogo: sale "label" (o el propio valor) si el valor es Sí o
// tiene texto.
export function getVisibleBadges(badges = [], record) {
  return badges.filter((badge) => {
    const value = getFieldValue(record, badge.field);
    return badge.catalog ? !isEmptyValue(value) : value !== false && !isEmptyValue(value);
  });
}

export function badgeValueDefs(badges = []) {
  return badges
    .filter((badge) => badge.catalog)
    .map((badge) => ({
      field: badge.field,
      label: badge.field,
      type: "chips",
      catalog: badge.catalog,
    }));
}

export function validateBadges(badges) {
  if (badges === undefined) {
    return [];
  }
  if (!Array.isArray(badges)) {
    return ['"badges" debe ser una lista'];
  }
  return badges.flatMap((badge, index) => {
    const where = `badges[${index}]`;
    if (typeof badge?.field !== "string") {
      return [`${where}: falta "field"`];
    }
    return ["label", "catalog"]
      .filter(
        (option) =>
          badge[option] !== undefined && typeof badge[option] !== "string",
      )
      .map((option) => `${where}: "${option}" debe ser un texto`);
  });
}