import { getFieldValue } from "../columns/helpers";
import { WIDGET_CONFIG } from "../config/widgets";

const ALERTS_CONFIG = WIDGET_CONFIG.alerts;
const OPTIONS = ["title", "text", "level", "kind"];

// Campos de cada alerta; por defecto, los de la API.
function names(fragment) {
  return {
    title: fragment.title ?? "titulo",
    text: fragment.text ?? "detalle",
    level: fragment.level ?? "nivel",
    kind: fragment.kind ?? "tipo",
  };
}

// Las alertas de la lista, las más graves primero (según el orden de
// "levels" en config/widgets.js).
export function getAlerts(fragment, record) {
  const rows = getFieldValue(record, fragment.field);
  if (!Array.isArray(rows)) {
    return [];
  }
  const field = names(fragment);
  const levels = Object.keys(ALERTS_CONFIG.levels);
  const rank = (level) => {
    const index = levels.indexOf(level);
    return index === -1 ? levels.length : index;
  };
  return rows
    .map((row, index) => ({
      key: `${row?.[field.kind] ?? "alerta"}-${index}`,
      title: row?.[field.title] ?? "",
      text: row?.[field.text] ?? "",
      severity: ALERTS_CONFIG.levels[row?.[field.level]] ?? ALERTS_CONFIG.defaultSeverity,
      kind: row?.[field.kind],
      order: rank(row?.[field.level]),
    }))
    .sort((a, b) => a.order - b.order);
}

export function isAlertsEmpty(fragment, record) {
  return getAlerts(fragment, record).length === 0;
}

export function validateAlerts(fragment) {
  return OPTIONS.filter(
    (option) => fragment[option] !== undefined && typeof fragment[option] !== "string",
  ).map((option) => `"${option}" debe ser el nombre de un campo`);
}