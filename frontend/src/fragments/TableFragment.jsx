import {
  Box,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import ColumnValue from "../columns/ColumnValue";
import { getColumnAlign } from "../columns";
import { WIDGET_CONFIG } from "../config/widgets";
import FragmentSubtitle from "./FragmentSubtitle";
import { getTableColumns, getTableRows, getTableTotals } from "./tableRows";

const TABLE_FRAGMENT_CONFIG = WIDGET_CONFIG.table;

function TableFragment({ fragment, entity, record, lookups }) {
  const rows = getTableRows(fragment, record);
  const columns = getTableColumns(fragment);
  const totals = fragment.total ? getTableTotals(fragment, rows) : null;

  return (
    <Box>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      {rows.length === 0 ? (
        <Typography variant={WIDGET_CONFIG.textVariant}>—</Typography>
      ) : (
        <TableContainer>
          <Table size={TABLE_FRAGMENT_CONFIG.dense ? "small" : "medium"}>
            <TableHead>
              <TableRow>
                {columns.map((column) => (
                  <TableCell
                    key={column.field}
                    align={getColumnAlign(column)}
                    sx={{
                      fontWeight: 600,
                      color: "text.secondary",
                      width: column.width,
                    }}
                  >
                    {column.label}
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {rows.map((row, index) => (
                <TableRow key={row?.id ?? index}>
                  {columns.map((column) => (
                    <TableCell key={column.field} align={getColumnAlign(column)}>
                      <ColumnValue
                        def={column}
                        row={row}
                        entity={entity}
                        lookups={lookups}
                      />
                    </TableCell>
                  ))}
                </TableRow>
              ))}
              {totals && (
                <TableRow>
                  {columns.map((column, index) => (
                    <TableCell
                      key={column.field}
                      align={getColumnAlign(column)}
                      sx={{ fontWeight: 600, borderBottom: 0 }}
                    >
                      {Object.hasOwn(totals, column.field) ? (
                        <ColumnValue
                          def={{ ...column, bar: false }}
                          row={totals}
                          entity={entity}
                          lookups={lookups}
                        />
                      ) : (
                        index === 0 && (fragment.total.label ?? "Total")
                      )}
                    </TableCell>
                  ))}
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Box>
  );
}

export default TableFragment;