import { getFieldValue, toIdList } from "../columns/helpers";

const OPTIONS = ["title", "selected", "optionLabel", "groupLabel"];

function catalogRows(lookups, key) {
  return Object.values(lookups[key]?.rows ?? {});
}

// Una tarjeta por elemento de la lista: todas las opciones del catálogo
// (marcadas las del elemento) y, por cada opción marcada, sus detalles.
export function getChecklistCards(fragment, record, lookups) {
  const items = getFieldValue(record, fragment.field);
  if (!Array.isArray(items)) {
    return [];
  }
  const options = catalogRows(lookups, fragment.catalog);
  const optionLabel = fragment.optionLabel ?? lookups[fragment.catalog]?.displayField;
  const groupLabel = fragment.groupLabel ?? optionLabel;
  const { details } = fragment;
  const detailRows = details ? catalogRows(lookups, details.catalog) : [];
  const detailLabel = details?.text ?? lookups[details?.catalog]?.displayField;

  return items.map((item, index) => {
    const selected = new Set(toIdList(item?.[fragment.selected]).map(String));
    const chosen = options.filter((option) => selected.has(String(option.id)));
    return {
      key: String(item?.id ?? index),
      title: item?.[fragment.title] ?? "",
      options: options.map((option) => ({
        id: String(option.id),
        label: option[optionLabel],
        selected: selected.has(String(option.id)),
      })),
      groups: chosen
        .map((option) => ({
          id: String(option.id),
          label: option[groupLabel],
          details: detailRows
            .filter((row) => String(row[details.parent]) === String(option.id))
            .map((row) => ({ id: String(row.id), text: row[detailLabel] })),
        }))
        .filter((group) => group.details.length > 0),
    };
  });
}

export function isChecklistEmpty(fragment, record) {
  const items = getFieldValue(record, fragment.field);
  return !Array.isArray(items) || items.length === 0;
}

// Para que la ficha cargue los catálogos.
export function checklistValueDefs(fragment) {
  const defs = [
    { field: fragment.field, label: fragment.field, type: "chips", catalog: fragment.catalog },
  ];
  if (fragment.details?.catalog) {
    defs.push({
      field: fragment.field,
      label: fragment.field,
      type: "chips",
      catalog: fragment.details.catalog,
    });
  }
  return defs;
}

export function validateChecklist(fragment) {
  const errors = OPTIONS.filter(
    (option) => fragment[option] !== undefined && typeof fragment[option] !== "string",
  ).map((option) => `"${option}" debe ser el nombre de un campo`);
  const { details } = fragment;
  if (details !== undefined) {
    if (typeof details?.catalog !== "string" || typeof details?.parent !== "string") {
      errors.push('"details" necesita "catalog" y "parent"');
    }
    if (details?.text !== undefined && typeof details.text !== "string") {
      errors.push('"details.text" debe ser el nombre de un campo');
    }
  }
  return errors;
}