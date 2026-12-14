import { getResource, listResource } from "../services/dataService";
import { getColumnType } from "../columns";
import { NotFoundError } from "../services/errors";
import { getAncestors, getEntity, getRelationPath } from "./registry";
import { getLookupSource } from "./lookupSources";

function getLookupKeys(defs) {
  const keys = defs
    .map((def) => getColumnType(def.type).lookupSource?.(def))
    .filter(Boolean);
  return [...new Set(keys)];
}

const catalogCache = new Map();

function listLookupSource(source) {
  if (source.kind !== "catalog") {
    return listResource(source.key);
  }
  if (!catalogCache.has(source.key)) {
    const request = listResource(source.key).catch((error) => {
      catalogCache.delete(source.key);
      throw error;
    });
    catalogCache.set(source.key, request);
  }
  return catalogCache.get(source.key);
}

export function clearCatalogCache() {
  catalogCache.clear();
}

export async function loadCatalog(key) {
  const source = getLookupSource(key);
  return { ...source, rows: await listLookupSource(source) };
}

// Un catálogo con colorsFrom toma los colores de la fila de otro catálogo
// (por ejemplo, cada subtema el de su tema a través de id_tema).
function inheritColors(lookup, parent) {
  const { field } = lookup.colorsFrom;
  const { colors } = parent;
  const rows = Object.fromEntries(
    Object.entries(lookup.rows).map(([id, row]) => {
      const parentRow = parent.rows[String(row[field])];
      return [
        id,
        parentRow
          ? {
              ...row,
              [colors.background]: parentRow[colors.background],
              [colors.text]: parentRow[colors.text],
            }
          : row,
      ];
    }),
  );
  return { ...lookup, colors, rows };
}

export async function loadLookups(defs) {
  const keys = getLookupKeys(defs);
  // Se cargan también los catálogos de los que otros toman los colores.
  const parentKeys = keys
    .map((key) => getLookupSource(key).colorsFrom?.catalog)
    .filter(Boolean);
  const sources = [...new Set([...keys, ...parentKeys])].map(getLookupSource);
  const results = await Promise.all(sources.map(listLookupSource));

  const lookups = Object.fromEntries(
    sources.map((source, index) => [
      source.key,
      {
        ...source,
        rows: Object.fromEntries(results[index].map((row) => [String(row.id), row])),
      },
    ]),
  );
  for (const lookup of Object.values(lookups)) {
    if (lookup.colorsFrom) {
      lookups[lookup.key] = inheritColors(lookup, lookups[lookup.colorsFrom.catalog]);
    }
  }
  return lookups;
}

export async function loadBrowserData(entityKey) {
  const entity = getEntity(entityKey);
  const [rows, lookups] = await Promise.all([
    listResource(entity.key),
    loadLookups(entity.columns),
  ]);
  return { rows, lookups };
}

export async function loadTrail(entityKey, record) {
  const trail = [{ entity: getEntity(entityKey), record }];
  const ancestors = getAncestors(entityKey).reverse();

  for (const ancestor of ancestors) {
    const child = trail[0];
    const parentId = child.record[child.entity.parent.field];
    if (parentId === null || parentId === undefined) {
      break;
    }

    try {
      const parentRecord = await getResource(ancestor.key, parentId);
      trail.unshift({ entity: ancestor, record: parentRecord });
    } catch (error) {
      if (error instanceof NotFoundError) {
        break;
      }
      throw error;
    }
  }

  return trail;
}

export async function loadDetailData(entityKey, id, valueDefs) {
  const [record, lookups] = await Promise.all([
    getResource(entityKey, id),
    loadLookups(valueDefs),
  ]);
  const trail = await loadTrail(entityKey, record);
  return { record, lookups, trail };
}

export async function loadRelatedRows(fromKey, id, toKey) {
  const path = getRelationPath(fromKey, toKey);
  if (!path) {
    throw new Error(`"${toKey}" no está relacionado con "${fromKey}"`);
  }

  let ids = [id];
  let rows = [];
  for (const step of path) {
    rows = ids.length > 0 ? await listResource(step.entity, { [step.field]: ids }) : [];
    ids = rows.map((row) => row.id);
  }
  return rows;
}

export async function loadRelatedData(fromKey, id, toKey) {
  const target = getEntity(toKey);
  const [rows, lookups] = await Promise.all([
    loadRelatedRows(fromKey, id, toKey),
    loadLookups(target.columns),
  ]);
  return { rows, lookups };
}