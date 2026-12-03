import { LOCALE_CONFIG } from "../config/locale";
import { CARGA_CONFIG } from "../config/carga";

const dateTimeFormatter = new Intl.DateTimeFormat(LOCALE_CONFIG.locale, {
  dateStyle: "short",
  timeStyle: "short",
});

export function formatDateTime(value) {
  if (!value) {
    return "—";
  }
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? String(value)
    : dateTimeFormatter.format(date);
}

export function formatValue(value) {
  return value === null || value === undefined || value === ""
    ? CARGA_CONFIG.texts.empty
    : value;
}

export function workbookLabel(field) {
  return (
    CARGA_CONFIG.workbooks.find((workbook) => workbook.field === field)?.label ??
    field
  );
}

export function getEstado(estado) {
  return CARGA_CONFIG.estados[estado] ?? { label: estado, color: "default" };
}