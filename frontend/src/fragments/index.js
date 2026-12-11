import InfoFragment from "./InfoFragment";
import { getFieldValue, getRefSourceKey, isEmptyValue } from "../columns/helpers";
import { toValueDef } from "./helpers";
import { isTimelineEmpty } from "../timeline/loadRows";
import { validateTimeline } from "../timeline/validateTimeline";
import TitleFragment from "./TitleFragment";
import { resolveSlot, slotValueDefs, validateSlot } from "./slots";
import KeyValueFragment from "./KeyValueFragment";
import { isRowEmpty, validateRows } from "./keyvalueRows";
import ListFragment from "./ListFragment";
import { isListEmpty, toListValueDef, validateList } from "./listItems";
import ChartFragment from "./ChartFragment";
import TimelineFragment from "./TimelineFragment";
import TitleMapFragment from "./TitleMapFragment";
import { validatePoints } from "../map/validateMap";
import StatsFragment from "./StatsFragment";
import { badgeValueDefs, validateBadges } from "./titleBadges";
import { isStatEmpty, statsValueDefs, validateStats } from "./statsLayout";
import { CHART_TYPES } from "../charts";
import IconsFragment from "./IconsFragment";
import { validateIcons } from "./iconItems";
import MilestoneFragment from "./MilestoneFragment";
import { isMilestoneEmpty, validateMilestone } from "./milestone";
import TableFragment from "./TableFragment";
import ChecklistFragment from "./ChecklistFragment";
import StepsFragment from "./StepsFragment";
import { isStepsEmpty, validateSteps } from "./steps";
import AlertsFragment from "./AlertsFragment";
import { isAlertsEmpty, validateAlerts } from "./alerts";
import {
  checklistValueDefs,
  isChecklistEmpty,
  validateChecklist,
} from "./checklist";
import { getTableColumns, isTableEmpty, validateTable } from "./tableRows";

const TITLE_SLOTS = ["image", "overline", "title", "subtitle"];

const TITLEMAP_SLOTS = ["overline", "title", "subtitle"];

function validateChartFragment(fragment) {
  if (fragment.chart === undefined) {
    return [];
  }
  const chartType = CHART_TYPES[fragment.chart];
  if (!chartType) {
    return [`el tipo de gráfico "${fragment.chart}" no existe`];
  }
  const missing = (chartType.requires ?? [])
    .filter((option) => fragment[option] === undefined)
    .map(
      (option) =>
        `el gráfico "${fragment.chart}" necesita la opción "${option}"`,
    );
  return [...missing, ...(chartType.validate?.(fragment) ?? [])];
}

export const FRAGMENT_TYPES = Object.freeze({
  info: {
    Fragment: InfoFragment,
    requiresOneOf: ["field", "text"],
    valueDefs: (fragment) => (fragment.field ? [toValueDef(fragment)] : []),
    isEmpty: (fragment, record) =>
      fragment.field ? isEmptyValue(getFieldValue(record, fragment.field)) : isEmptyValue(fragment.text),
  },
  title: {
    Fragment: TitleFragment,
    requires: ["title"],
    valueDefs: (fragment) => [
      ...TITLE_SLOTS.flatMap((name) => slotValueDefs(fragment[name])),
      ...badgeValueDefs(fragment.badges),
    ],
    isEmpty: (fragment, record) =>
      TITLE_SLOTS.every((name) => resolveSlot(fragment[name], record) === null),
    validate: (fragment) => [
      ...TITLE_SLOTS.flatMap((name) => validateSlot(fragment[name], name)),
      ...validateBadges(fragment.badges),
    ],
  },
  titlemap: {
    Fragment: TitleMapFragment,
    requires: ["title", "points"],
    valueDefs: (fragment) => [
      ...TITLEMAP_SLOTS.flatMap((name) => slotValueDefs(fragment[name])),
      ...badgeValueDefs(fragment.badges),
    ],
    validate: (fragment) => [
      ...TITLEMAP_SLOTS.flatMap((name) => validateSlot(fragment[name], name)),
      ...validateBadges(fragment.badges),
      ...validatePoints(fragment.points),
    ],
  },
  stats: {
    Fragment: StatsFragment,
    requires: ["items"],
    valueDefs: (fragment) =>
      Array.isArray(fragment.items) ? statsValueDefs(fragment.items) : [],
    isEmpty: (fragment, record) =>
      fragment.items.every((item) => isStatEmpty(item, record)),
    validate: validateStats,
  },
  keyvalue: {
    Fragment: KeyValueFragment,
    requires: ["rows"],
    valueDefs: (fragment) =>
      (fragment.rows ?? []).filter((row) => row.field).map(toValueDef),
    isEmpty: (fragment, record) =>
      fragment.rows.every((row) => isRowEmpty(row, record)),
    validate: (fragment) =>
      fragment.rows === undefined ? [] : validateRows(fragment.rows),
  },
  list: {
    Fragment: ListFragment,
    requires: ["field"],
    valueDefs: (fragment) =>
      fragment.field && getRefSourceKey(fragment)
        ? [toListValueDef(fragment)]
        : [],
    isEmpty: isListEmpty,
    validate: validateList,
  },
  icons: {
    Fragment: IconsFragment,
    requires: ["field", "catalog"],
    valueDefs: (fragment) => [toListValueDef(fragment)],
    isEmpty: isListEmpty,
    validate: validateIcons,
  },
  milestone: {
    Fragment: MilestoneFragment,
    requires: ["field", "date"],
    isEmpty: isMilestoneEmpty,
    validate: validateMilestone,
  },
  table: {
    Fragment: TableFragment,
    requires: ["field", "columns"],
    valueDefs: (fragment) =>
      Array.isArray(fragment.columns) ? getTableColumns(fragment) : [],
    isEmpty: isTableEmpty,
    validate: validateTable,
  },
  alerts: {
    Fragment: AlertsFragment,
    requires: ["field"],
    isEmpty: isAlertsEmpty,
    validate: validateAlerts,
  },
  steps: {
    Fragment: StepsFragment,
    requires: ["steps"],
    isEmpty: isStepsEmpty,
    validate: validateSteps,
  },
  checklist: {
    Fragment: ChecklistFragment,
    requires: ["field", "title", "selected", "catalog"],
    valueDefs: checklistValueDefs,
    isEmpty: isChecklistEmpty,
    validate: validateChecklist,
  },
  chart: {
    Fragment: ChartFragment,
    requires: ["chart"],
    isEmpty: (fragment, record) =>
      CHART_TYPES[fragment.chart]?.isEmpty?.(fragment, record) ?? false,
    validate: validateChartFragment,
  },
  timeline: {
    Fragment: TimelineFragment,
    requires: ["rows"],
    isEmpty: isTimelineEmpty,
    validate: validateTimeline,
  },
});

export function getFragmentType(type) {
  const fragmentType = FRAGMENT_TYPES[type];
  if (!fragmentType) {
    throw new Error(`Tipo de fragmento desconocido: "${type}"`);
  }
  return fragmentType;
}

export function getFragmentValueDefs(fragments) {
  return fragments.flatMap((fragment) => getFragmentType(fragment.type).valueDefs?.(fragment) ?? []);
}