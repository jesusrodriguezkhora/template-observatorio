import { toNumber } from "../charts/distribution";
import { getFieldValue, isEmptyValue } from "../columns/helpers";

const AGGREGATES = ["count", "sum", "ratio"];
// Opciones de la tarjeta que pasan tal cual al fragmento stats.
const STAT_OPTIONS = ["label", "valueType", "compact", "color", "description", "decimals"];

function matches(row, where) {
  if (!where) {
    return true;
  }
  const value = getFieldValue(row, where.field);
  if (where.thisYear) {
    return !isEmptyValue(value) && String(value).slice(0, 4) === String(new Date().getFullYear());
  }
  return [where.equals].flat().map(String).includes(String(value));
}

function sum(rows, field) {
  return rows.reduce((total, row) => total + (toNumber(getFieldValue(row, field)) ?? 0), 0);
}

function aggregate(stat, rows) {
  const selected = rows.filter((row) => matches(row, stat.where));
  if (stat.aggregate === "count") {
    return selected.length;
  }
  if (stat.aggregate === "sum") {
    return sum(selected, stat.field);
  }
  const denominator = sum(selected, stat.of);
  return denominator ? (sum(selected, stat.field) / denominator) * 100 : null;
}

// Las tarjetas del buscador, calculadas sobre todas las filas, como un
// registro (stat0, stat1…) y sus items para el fragmento stats.
export function getBrowserStats(stats, rows) {
  const record = {};
  const items = stats.map((stat, index) => {
    const field = `stat${index}`;
    record[field] = aggregate(stat, rows);
    const options = Object.fromEntries(
      STAT_OPTIONS.filter((option) => stat[option] !== undefined).map((option) => [
        option,
        stat[option],
      ]),
    );
    return { valueType: "number", ...options, field };
  });
  return { record, items };
}

export function validateBrowserStats(stats, where) {
  if (stats === undefined) {
    return [];
  }
  if (!Array.isArray(stats) || stats.length === 0) {
    return [`${where}: "browser.stats" debe ser una lista de tarjetas`];
  }
  return stats.flatMap((stat, index) => {
    const statWhere = `${where}, tarjeta ${index + 1}`;
    const errors = [];
    if (typeof stat?.label !== "string") {
      errors.push(`${statWhere}: falta "label"`);
    }
    if (!AGGREGATES.includes(stat?.aggregate)) {
      errors.push(`${statWhere}: "aggregate" debe ser uno de: ${AGGREGATES.join(", ")}`);
    }
    if (stat?.aggregate !== "count" && typeof stat?.field !== "string") {
      errors.push(`${statWhere}: "${stat?.aggregate}" necesita "field"`);
    }
    if (stat?.aggregate === "ratio" && typeof stat?.of !== "string") {
      errors.push(`${statWhere}: "ratio" necesita "of" (el campo del denominador)`);
    }
    const { where: filter } = stat ?? {};
    if (filter !== undefined) {
      if (typeof filter?.field !== "string") {
        errors.push(`${statWhere}: "where" necesita "field"`);
      } else if (!filter.thisYear && filter.equals === undefined) {
        errors.push(`${statWhere}: "where" necesita "equals" o "thisYear: true"`);
      }
    }
    return errors;
  });
}