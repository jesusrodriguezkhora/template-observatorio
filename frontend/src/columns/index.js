import TextCell from "./TextCell";
import LinkCell from "./LinkCell";
import UrlCell from "./UrlCell";
import RefCell from "./RefCell";
import DateCell from "./DateCell";
import CurrencyCell from "./CurrencyCell";
import {
  getFieldValue,
  getRefLabel,
  getRefSourceKey,
  toIdList,
  validateRefTarget,
} from "./helpers";
import PercentCell from "./PercentCell";
import ProgressCell from "./ProgressCell";
import TagCell from "./TagCell";
import BooleanCell from "./BooleanCell";
import ChipsCell from "./ChipsCell";
import NumberCell from "./NumberCell";
import {
  formatBoolean,
  formatNumber,
  formatCurrency,
  formatDate,
  formatPercent,
} from "./formatters";
import { LOCALE_CONFIG } from "../config/locale";

export const DEFAULT_COLUMN_TYPE = "text";

export const COLUMN_TYPES = Object.freeze({
  text: { Cell: TextCell },
  link: { Cell: LinkCell },
  url: {
    Cell: UrlCell,
    validate: (column) =>
      column.linkText !== undefined && typeof column.linkText !== "string"
        ? ['"linkText" debe ser un texto']
        : [],
  },
  ref: {
    Cell: RefCell,
    requiresOneOf: ["entity", "catalog"],
    lookupSource: getRefSourceKey,
    toText: getRefLabel,
    validate: validateRefTarget,
  },
  date: {
    Cell: DateCell,
    toText: formatDate,
    validate: (column) =>
      column.format && !Object.hasOwn(LOCALE_CONFIG.dateFormats, column.format)
        ? [`el formato de fecha "${column.format}" no existe en config/locale.js`]
        : [],
  },
  number: {
    Cell: NumberCell,
    toText: formatNumber,
    align: "right",
    numeric: true,
  },
  tag: {
    Cell: TagCell,
    validate: (column) => [
      ...(column.color !== undefined && typeof column.color !== "string"
        ? ['"color" debe ser un color del tema, por ejemplo "primary"']
        : []),
      ...(column.colors !== undefined &&
      (typeof column.colors !== "object" ||
        Object.values(column.colors).some((color) => typeof color !== "string"))
        ? ['"colors" debe ser { valor: color del tema }']
        : []),
    ],
  },
  progress: {
    Cell: ProgressCell,
    requires: ["target"],
    toText: formatNumber,
    validate: (column) =>
      ["target", "unit", "emptyText"]
        .filter((option) => column[option] !== undefined && typeof column[option] !== "string")
        .map((option) => `"${option}" debe ser un texto`),
  },
  currency: {
    Cell: CurrencyCell,
    toText: formatCurrency,
    align: "right",
    numeric: true,
  },
  percent: {
    Cell: PercentCell,
    toText: formatPercent,
    align: "right",
    numeric: true,
    validate: (column) => [
      ...(column.decimals !== undefined &&
      !(Number.isInteger(column.decimals) && column.decimals >= 0 && column.decimals <= 20)
        ? ['"decimals" debe ser un número entero entre 0 y 20']
        : []),
      ...(column.bar !== undefined && typeof column.bar !== "boolean"
        ? ['"bar" debe ser true o false']
        : []),
      ...(column.barColor !== undefined && typeof column.barColor !== "string"
        ? ['"barColor" debe ser un color del tema, por ejemplo "primary"']
        : []),
    ],
  },
  boolean: {
    Cell: BooleanCell,
    toText: formatBoolean,
  },
  chips: {
    Cell: ChipsCell,
    requiresOneOf: ["entity", "catalog"],
    lookupSource: getRefSourceKey,
    toText: (value, column, lookups) =>
      toIdList(value)
        .map((id) => getRefLabel(id, column, lookups))
        .join(", "),
    validate: validateRefTarget,
  },
});

export function getColumnText(column, row, lookups) {
  const value = getFieldValue(row, column.field);
  const { toText } = getColumnType(column.type);
  return toText ? toText(value, column, lookups) : value;
}

export function formatValue(value, valueType, options = {}) {
  const { toText } = getColumnType(valueType);
  return toText ? toText(value, options, {}) : String(value);
}

export function getColumnAlign(column) {
  return column.align ?? getColumnType(column.type).align;
}

export function getColumnType(type = DEFAULT_COLUMN_TYPE) {
  const columnType = COLUMN_TYPES[type];
  if (!columnType) {
    throw new Error(`Tipo de columna desconocido: "${type}"`);
  }
  return columnType;
}