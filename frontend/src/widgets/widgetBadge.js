import { getFieldValue, isEmptyValue } from "../columns/helpers";

// Etiqueta en la cabecera del widget. n es el número de elementos del campo
// (si es una lista) o su valor. Con n = 0 o vacío, no sale.
export function getWidgetBadgeText(badge, record) {
  if (!badge) {
    return null;
  }
  const value = getFieldValue(record, badge.field);
  const n = Array.isArray(value) ? value.length : value;
  if (isEmptyValue(n) || n === 0) {
    return null;
  }
  const text = n === 1 && badge.textOne ? badge.textOne : badge.text;
  return text.replaceAll("{n}", String(n));
}

export function validateWidgetBadge(badge) {
  if (badge === undefined) {
    return [];
  }
  const errors = [];
  if (typeof badge?.field !== "string") {
    errors.push('"badge.field" debe ser el nombre de un campo');
  }
  if (typeof badge?.text !== "string") {
    errors.push('"badge.text" debe ser un texto, por ejemplo "Agrupa {n} actuaciones"');
  }
  if (badge?.textOne !== undefined && typeof badge.textOne !== "string") {
    errors.push('"badge.textOne" debe ser un texto');
  }
  return errors;
}