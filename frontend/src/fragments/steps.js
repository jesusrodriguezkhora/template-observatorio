import { formatDate } from "../columns/formatters";
import { getFieldValue, isEmptyValue } from "../columns/helpers";

// Pasos de un proceso. Un paso está hecho si su campo de fecha tiene valor;
// si no, sale como pendiente. Los "optional" sin fecha no salen.
export function getSteps(fragment, record) {
  return fragment.steps
    .map((step, index) => {
      const start = getFieldValue(record, step.field);
      const end = step.end ? getFieldValue(record, step.end) : null;
      const done = !isEmptyValue(start);
      return {
        key: `${step.field}-${index}`,
        label: step.label,
        done,
        optional: Boolean(step.optional),
        date: done ? formatStepDate(start, end, step) : null,
      };
    })
    .filter((step) => step.done || !step.optional);
}

function formatStepDate(start, end, step) {
  const from = formatDate(start, { format: step.format });
  return isEmptyValue(end) ? from : `${from} – ${formatDate(end, { format: step.format })}`;
}

export function isStepsEmpty(fragment, record) {
  return fragment.steps.every((step) => isEmptyValue(getFieldValue(record, step.field)));
}

export function validateSteps(fragment) {
  if (!Array.isArray(fragment.steps) || fragment.steps.length === 0) {
    return ['"steps" debe ser una lista con al menos un paso'];
  }
  return fragment.steps.flatMap((step, index) => {
    const where = `paso ${index + 1}`;
    const errors = [];
    if (typeof step?.label !== "string" || typeof step?.field !== "string") {
      errors.push(`${where}: necesita "label" y "field"`);
    }
    if (step?.end !== undefined && typeof step.end !== "string") {
      errors.push(`${where}: "end" debe ser el nombre de un campo`);
    }
    if (step?.optional !== undefined && typeof step.optional !== "boolean") {
      errors.push(`${where}: "optional" debe ser true o false`);
    }
    return errors;
  });
}