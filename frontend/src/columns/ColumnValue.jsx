import { getColumnType } from "./index";
import { getFieldValue, isEmptyValue } from "./helpers";

function ColumnValue({ def, row, entity, lookups }) {
  const value = getFieldValue(row, def.field);

  if (isEmptyValue(value)) {
    return def.emptyText ?? "—";
  }

  const { Cell } = getColumnType(def.type);
  return <Cell value={value} row={row} column={def} entity={entity} lookups={lookups} />;
}

export default ColumnValue;