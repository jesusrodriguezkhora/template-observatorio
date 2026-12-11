import { toNumber } from "../charts/distribution";
import { getFieldValue } from "../columns/helpers";
import { toValueDef } from "./helpers";

export function getTableRows(fragment, record) {
  const rows = getFieldValue(record, fragment.field);
  return Array.isArray(rows) ? rows : [];
}

export function getTableColumns(fragment) {
  return fragment.columns.map(toValueDef);
}

// Fila de total: suma de las columnas indicadas (las vacías no cuentan).
export function getTableTotals(fragment, rows) {
  return Object.fromEntries(
    (fragment.total?.fields ?? []).map((field) => {
      const values = rows
        .map((row) => toNumber(getFieldValue(row, field)))
        .filter((value) => value !== null);
      return [field, values.length > 0 ? values.reduce((a, b) => a + b, 0) : null];
    }),
  );
}

export function isTableEmpty(fragment, record) {
  return getTableRows(fragment, record).length === 0;
}

export function validateTable(fragment) {
  if (!Array.isArray(fragment.columns) || fragment.columns.length === 0) {
    return ['"columns" debe ser una lista con al menos una columna'];
  }
  const errors = fragment.columns.flatMap((column, index) =>
    typeof column?.field === "string" && typeof column?.label === "string"
      ? []
      : [`columna ${index + 1}: necesita "field" y "label"`],
  );
  if (fragment.total !== undefined) {
    const fields = fragment.total?.fields;
    const columnFields = new Set(fragment.columns.map((column) => column?.field));
    if (!Array.isArray(fields) || fields.length === 0) {
      errors.push('"total.fields" debe ser una lista de campos');
    } else {
      errors.push(
        ...fields
          .filter((field) => !columnFields.has(field))
          .map((field) => `"total.fields": "${field}" no es una columna de la tabla`),
      );
    }
  }
  return errors;
}