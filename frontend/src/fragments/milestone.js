import { getToday, toTime } from "../timeline/timeline";

const DAY = 24 * 60 * 60 * 1000;
const OPTIONS = ["date", "title", "text"];

// El primer elemento con fecha igual o posterior a hoy.
export function getNextMilestone(fragment, record, now = new Date()) {
  const today = getToday(now);
  const rows = Array.isArray(record[fragment.field]) ? record[fragment.field] : [];
  const [next] = rows
    .map((row) => ({ row, time: toTime(row?.[fragment.date]) }))
    .filter(({ time }) => time !== null && time >= today)
    .sort((a, b) => a.time - b.time);

  if (!next) {
    return null;
  }
  return {
    date: next.row[fragment.date],
    title: fragment.title ? next.row[fragment.title] : null,
    text: fragment.text ? next.row[fragment.text] : null,
    daysLeft: Math.round((next.time - today) / DAY),
  };
}

export function getDaysLeftLabel(days) {
  if (days === 0) {
    return "Hoy";
  }
  return days === 1 ? "Queda 1 día" : `Quedan ${days} días`;
}

export function isMilestoneEmpty(fragment, record) {
  return getNextMilestone(fragment, record) === null;
}

export function validateMilestone(fragment) {
  return OPTIONS.filter(
    (option) =>
      fragment[option] !== undefined && typeof fragment[option] !== "string",
  ).map((option) => `"${option}" debe ser el nombre de un campo`);
}