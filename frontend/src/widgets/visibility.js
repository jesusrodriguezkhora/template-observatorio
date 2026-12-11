import { getFragmentType } from "../fragments";
import { getFieldValue, isEmptyValue } from "../columns/helpers";

export function getVisibleFragments(widget, record, canAccess) {
  if (!canAccess(widget.roles)) {
    return [];
  }

  return widget.fragments
    .map((fragment, index) => ({ fragment, key: `${fragment.type}-${index}` }))
    .filter(({ fragment }) => {
      if (!canAccess(fragment.roles)) {
        return false;
      }
      // Se oculta si el registro tiene datos en ese campo (la alternativa a
      // otro fragmento que solo sale cuando los tiene).
      if (fragment.hideIfField && !isEmptyValue(getFieldValue(record, fragment.hideIfField))) {
        return false;
      }
      if (fragment.hideIfEmpty) {
        return !getFragmentType(fragment.type).isEmpty?.(fragment, record);
      }
      return true;
    });
}

export function isWidgetVisible(widget, record, canAccess) {
  return getVisibleFragments(widget, record, canAccess).length > 0;
}

export function getWidget(catalog, key) {
  const widget = catalog[key];
  if (!widget) {
    throw new Error(`Widget desconocido: "${key}"`);
  }
  return widget;
}

export function getGridWidgets(grids, catalog) {
  const keys = new Set(grids.flatMap((grid) => grid.columns.flatMap((column) => column.widgets)));
  return [...keys].map((key) => getWidget(catalog, key));
}