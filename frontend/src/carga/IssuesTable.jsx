import { Table, TableBody, TableCell, TableHead, TableRow, Typography } from "@mui/material";
import { CARGA_CONFIG } from "../config/carga";

function workbookLabel(field) {
  return CARGA_CONFIG.workbooks.find((workbook) => workbook.field === field)?.label ?? field;
}

function IssuesTable({ title, issues }) {
  if (issues.length === 0) {
    return null;
  }
  return (
    <>
      <Typography variant="subtitle1" component="h3" sx={{ mt: 3, mb: 1, fontWeight: 500 }}>
        {title} ({issues.length})
      </Typography>
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell>Fichero</TableCell>
            <TableCell>Hoja</TableCell>
            <TableCell>Fila</TableCell>
            <TableCell>Columna</TableCell>
            <TableCell>Mensaje</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {issues.map((issue, index) => (
            <TableRow key={index}>
              <TableCell>{workbookLabel(issue.fichero)}</TableCell>
              <TableCell>{issue.hoja ?? "—"}</TableCell>
              <TableCell>{issue.fila ?? "—"}</TableCell>
              <TableCell>{issue.columna ?? "—"}</TableCell>
              <TableCell>{issue.mensaje}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </>
  );
}

export default IssuesTable;