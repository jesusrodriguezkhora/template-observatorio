import { LOCALE_CONFIG } from "../config/locale";

const formatterCache = new Map();

function getFormatter(Formatter, options) {
  const cacheKey = `${Formatter.name}:${JSON.stringify(options)}`;
  if (!formatterCache.has(cacheKey)) {
    formatterCache.set(cacheKey, new Formatter(LOCALE_CONFIG.locale, options));
  }
  return formatterCache.get(cacheKey);
}

export function formatDate(value, column = {}) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return String(value);
  }
  const options = LOCALE_CONFIG.dateFormats[column.format ?? "short"];
  return getFormatter(Intl.DateTimeFormat, { ...options, timeZone: "UTC" }).format(date);
}

export function formatCurrency(value, column = {}) {
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return String(value);
  }
  const options = {
    style: "currency",
    currency: LOCALE_CONFIG.currency,
    useGrouping: "always",
    ...(column.compact && {
      notation: "compact",
      minimumFractionDigits: 0,
      maximumFractionDigits: 2,
    }),
  };
  return getFormatter(Intl.NumberFormat, options).format(number);
}

export function formatPercent(value, column = {}) {
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return String(value);
  }
  const ratio = column.fraction ? number : number / 100;
  const decimals = column.decimals ?? LOCALE_CONFIG.percentDecimals;
  return getFormatter(Intl.NumberFormat, {
    style: "percent",
    minimumFractionDigits: 0,
    maximumFractionDigits: decimals,
  }).format(ratio);
}

const TRUE_VALUES = new Set([true, 1, "1", "true", "si", "sí"]);
const FALSE_VALUES = new Set([false, 0, "0", "false", "no"]);

// true, false o null si el valor no es un Sí/No reconocible.
export function toBoolean(value) {
  const key = typeof value === "string" ? value.trim().toLowerCase() : value;
  if (TRUE_VALUES.has(key)) {
    return true;
  }
  if (FALSE_VALUES.has(key)) {
    return false;
  }
  return null;
}

export function formatBoolean(value, column = {}) {
  const labels = { ...LOCALE_CONFIG.booleanLabels, ...column.labels };
  const boolean = toBoolean(value);
  return boolean === null ? String(value) : labels[boolean];
}

export function formatNumber(value, column = {}) {
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return String(value);
  }
  return getFormatter(Intl.NumberFormat, {
    useGrouping: "always",
    maximumFractionDigits: column.decimals ?? 2,
  }).format(number);
}