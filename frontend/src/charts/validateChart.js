import { COLUMN_TYPES } from "../columns";
import { CATALOG_DEFINITIONS } from "../config/catalogs";

const CATALOG_KEYS = new Set(CATALOG_DEFINITIONS.map((catalog) => catalog.key));
function validateRelatedParts(parts) {
  const errors = [];
  if (!parts.entity) {
    errors.push('"parts" de registros relacionados necesita "entity"');
  }
  if ((parts.value === undefined) === (parts.groupBy === undefined)) {
    errors.push(
      '"parts" necesita "value" (sumar) o "groupBy" (contar), uno de los dos',
    );
  }
  if (parts.groups !== undefined) {
    if (!parts.groupBy) {
      errors.push('"groups" solo tiene sentido con "groupBy"');
    } else if (!Array.isArray(parts.groups)) {
      errors.push('"groups" debe ser una lista');
    } else {
      parts.groups.forEach((group, index) => {
        const value = typeof group === "string" ? group : group?.value;
        if (typeof value !== "string" || value === "") {
          errors.push(
            `grupo ${index + 1}: debe ser un texto o { value, label, color }`,
          );
        }
      });
    }
  }
  if (parts.catalog !== undefined) {
    if (!parts.groupBy) {
      errors.push('"catalog" solo tiene sentido con "groupBy"');
    }
    if (parts.groups !== undefined) {
      errors.push('usa "catalog" o "groups", no los dos');
    }
    if (!CATALOG_KEYS.has(parts.catalog)) {
      errors.push(`el catálogo "${parts.catalog}" no existe`);
    }
  }
  if (parts.color !== undefined && typeof parts.color !== "string") {
    errors.push('"color" debe ser el nombre de un campo');
  }
  return errors;
}

function validateInlineParts(parts) {
  const errors = [];
  if (parts.entity !== undefined) {
    errors.push('usa "field" (lista del registro) o "entity", no los dos');
  }
  for (const option of ["field", "value"]) {
    if (typeof parts[option] !== "string") {
      errors.push(`"parts.${option}" debe ser el nombre de un campo`);
    }
  }
  const labels = [parts.label].flat();
  if (labels.length === 0 || labels.some((label) => typeof label !== "string")) {
    errors.push('"parts.label" debe ser un campo o una lista de campos');
  }
  if (parts.color !== undefined && typeof parts.color !== "string") {
    errors.push('"color" debe ser el nombre de un campo');
  }
  return errors;
}

function validateParts(parts) {
  if (Array.isArray(parts)) {
    if (parts.length === 0) {
      return ['"parts" no puede estar vacío'];
    }
    return parts.flatMap((part, index) =>
      !part.label || !part.field
        ? [`parte ${index + 1}: necesita "label" y "field"`]
        : [],
    );
  }
   if (parts && typeof parts === "object") {
    return parts.field !== undefined
      ? validateInlineParts(parts)
      : validateRelatedParts(parts);
  }
  return [
    '"parts" debe ser una lista de campos, { entity, value } o { field, value, label }',
  ];
}

export function validateDistribution(chart) {
  const errors = chart.parts === undefined ? [] : validateParts(chart.parts);
  if (chart.total !== undefined && typeof chart.total !== "string") {
    errors.push('"total" debe ser el nombre de un campo');
  }
  if (
    chart.valueType !== undefined &&
    !COLUMN_TYPES[chart.valueType]?.numeric
  ) {
    errors.push(
      `"valueType" debe ser un tipo numérico (number, currency o percent)`,
    );
  }
  if (
    chart.showValues !== undefined &&
    !["percent", "value", true, false].includes(chart.showValues)
  ) {
    errors.push('"showValues" debe ser "percent" o "value"');
  }
  return errors;
}

export function validateDonut(chart) {
  const errors = validateDistribution(chart);
  if (chart.center !== undefined) {
    const { center } = chart;
    if (
      center === null ||
      typeof center !== "object" ||
      typeof center.field !== "string"
    ) {
      errors.push('"center" debe ser { field, valueType, caption }');
    } else if (
      center.valueType !== undefined &&
      !COLUMN_TYPES[center.valueType]?.numeric
    ) {
      errors.push('"center.valueType" debe ser un tipo numérico');
    }
  }
  return errors;
}

export function validateGoal(chart) {
  const errors = [];
  if (chart.target !== undefined && typeof chart.target !== "string") {
    errors.push('"target" debe ser el nombre de un campo');
  }
  if (chart.bars !== undefined) {
    if (!Array.isArray(chart.bars) || chart.bars.length === 0) {
      errors.push('"bars" debe ser una lista no vacía');
    } else {
      chart.bars.forEach((bar, index) => {
        if (!bar?.label || !bar?.field) {
          errors.push(`barra ${index + 1}: necesita "label" y "field"`);
        }
      });
    }
  }
  if (
    chart.valueType !== undefined &&
    !COLUMN_TYPES[chart.valueType]?.numeric
  ) {
    errors.push(
      `"valueType" debe ser un tipo numérico (number, currency o percent)`,
    );
  }
  return errors;
}