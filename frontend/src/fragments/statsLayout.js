import { getFieldValue, isEmptyValue } from "../columns/helpers";
import { WIDGET_CONFIG } from "../config/widgets";
import { COMPACT } from "../widgets/compactQuery";
import { toValueDef } from "./helpers";

const STATS_CONFIG = WIDGET_CONFIG.stats;

export const STATS_LAYOUTS = ["row", "column", "grid"];

function isPositiveInteger(value) {
  return Number.isInteger(value) && value > 0;
}

function getSpan(item) {
  return item.span ?? 1;
}

function getColumns(fragment) {
  const layout = fragment.layout ?? STATS_CONFIG.layout;
  if (layout === "column") {
    return "1fr";
  }
  if (layout === "row") {
    const total = fragment.items.reduce((sum, item) => sum + getSpan(item), 0);
    return `repeat(${total}, 1fr)`;
  }
  if (fragment.columns) {
    return `repeat(${fragment.columns}, 1fr)`;
  }
  return `repeat(auto-fit, minmax(min(${STATS_CONFIG.minWidth}px, 100%), 1fr))`;
}

export function getGridSx(fragment) {
  return {
    display: "grid",
    gridTemplateColumns: getColumns(fragment),
    gridAutoRows: "1fr",
    gap: STATS_CONFIG.gap,
    flexGrow: 1,
    [COMPACT]: { gridTemplateColumns: "1fr" },
  };
}

export function getItemSx(fragment, item) {
  const layout = fragment.layout ?? STATS_CONFIG.layout;
  const span = getSpan(item);
  if (layout === "column" || span === 1) {
    return {};
  }
  return {
    gridColumn: `span ${span}`,
    [COMPACT]: { gridColumn: "auto" },
  };
}

// Las tarjetas con hideIfEmpty y sin dato no salen (ni ocupan columna).
export function getVisibleStats(fragment, record) {
  return fragment.items.filter((item) => !(item.hideIfEmpty && isStatEmpty(item, record)));
}

export function isStatEmpty(item, record) {
  return item.field ? isEmptyValue(getFieldValue(record, item.field)) : isEmptyValue(item.text);
}

export function statsValueDefs(items) {
  return items.filter((item) => item.field).map((item) => toValueDef(item));
}

function validateItem(item, index, fragment) {
  const where = `dato ${index + 1}`;
  const errors = [];
  if (item.field === undefined && item.text === undefined) {
    errors.push(`${where}: necesita la opción "field" o "text"`);
  }
  for (const option of ["label", "description", "color"]) {
    if (item[option] !== undefined && typeof item[option] !== "string") {
      errors.push(`${where}: "${option}" debe ser un texto`);
    }
  }
  if (item.span !== undefined) {
    if (!isPositiveInteger(item.span)) {
      errors.push(`${where}: "span" debe ser un número entero mayor que 0`);
    } else if (fragment.columns && item.span > fragment.columns) {
      errors.push(`${where}: "span" no puede ser mayor que "columns" (${fragment.columns})`);
    }
  }
  return errors;
}

export function validateStats(fragment) {
  const errors = [];
  const layout = fragment.layout ?? STATS_CONFIG.layout;

  if (!STATS_LAYOUTS.includes(layout)) {
    errors.push(`"layout" debe ser uno de: ${STATS_LAYOUTS.join(", ")}`);
  }
  if (
    fragment.valueScale !== undefined &&
    !(typeof fragment.valueScale === "number" && fragment.valueScale > 0)
  ) {
    errors.push('"valueScale" debe ser un número mayor que 0');
  }
  if (fragment.columns !== undefined) {
    if (layout !== "grid") {
      errors.push('"columns" solo se usa con layout "grid"');
    } else if (!isPositiveInteger(fragment.columns)) {
      errors.push('"columns" debe ser un número entero mayor que 0');
    }
  }
  if (fragment.items === undefined) {
    return errors;
  }
  if (!Array.isArray(fragment.items) || fragment.items.length === 0) {
    return [...errors, '"items" debe ser una lista con al menos un dato'];
  }
  return [
    ...errors,
    ...fragment.items.flatMap((item, index) => validateItem(item, index, fragment)),
  ];
}