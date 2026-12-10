import { CHART_CONFIG } from "../config/charts";
import { getEntity } from "../entities/registry";
import { loadCatalog, loadRelatedRows } from "../entities/queries";
import {
  getFieldParts,
  getGroupedParts,
  getInlineParts,
  getRowParts,
} from "./distribution";

// Partes que salen del propio registro (sin pedir nada a la API): una lista
// de campos o { field, value, label } con una lista del registro.
export function hasFieldParts(chart) {
  return Array.isArray(chart.parts) || chart.parts?.field !== undefined;
}

export function getChartFieldParts(chart, record) {
  return Array.isArray(chart.parts)
    ? getFieldParts(chart.parts, record)
    : getInlineParts(chart.parts, record);
}

export function getRowPartsKey(chart) {
  const { entity, value, groupBy, catalog } = chart.parts;
  return groupBy
    ? `${entity}/group:${groupBy}/${catalog ?? ""}`
    : `${entity}/${value}`;
}

export async function loadChartRowParts(chart, entity, record) {
  const { parts } = chart;
  const [rows, catalog] = await Promise.all([
    loadRelatedRows(entity.key, record.id, parts.entity),
    parts.catalog ? loadCatalog(parts.catalog) : null,
  ]);
  if (parts.groupBy) {
    const emptyLabel = parts.emptyLabel ?? CHART_CONFIG.emptyGroupLabel;
    return getGroupedParts(parts, rows, emptyLabel, catalog);
  }
  const { displayField } = getEntity(parts.entity);
  return getRowParts(parts, rows, displayField);
}