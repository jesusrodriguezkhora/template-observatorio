import { getLookupRow, toIdList } from "../columns/helpers";

export function getIconItems(fragment, record, lookups) {
  const source = lookups[fragment.catalog];
  const ids = [...new Set(toIdList(record[fragment.field]).map(String))];

  return ids.map((id) => {
    const row = getLookupRow(lookups, fragment.catalog, id);
    return {
      id,
      label: row ? row[fragment.displayField ?? source.displayField] : id,
      src: source?.image ? source.image.replaceAll("{id}", id) : null,
    };
  });
}

export function validateIcons(fragment) {
  const errors = [];
  if (fragment.entity !== undefined) {
    errors.push('los iconos salen de un catálogo: usa "catalog", no "entity"');
  }
  if (
    fragment.displayField !== undefined &&
    typeof fragment.displayField !== "string"
  ) {
    errors.push('"displayField" debe ser el nombre de un campo');
  }
  return errors;
}