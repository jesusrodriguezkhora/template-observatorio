import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import { CARGA_CONFIG } from "../config/carga";
import EstadoChip from "./EstadoChip";
import { formatDateTime } from "./format";

const { texts } = CARGA_CONFIG;

function ImportacionesHistory({ importaciones, selectedId, onSelect }) {
  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      <Typography variant="h6" component="h2" sx={{ mb: 1 }}>
        {texts.historyTitle}
      </Typography>
      {importaciones.length === 0 ? (
        <Typography variant="body2" color="text.secondary">
          {texts.historyEmpty}
        </Typography>
      ) : (
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Carga</TableCell>
              <TableCell>Subida</TableCell>
              <TableCell>Estado</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {importaciones.map((importacion) => (
              <TableRow
                key={importacion.id}
                hover
                selected={importacion.id === selectedId}
                onClick={() => onSelect(importacion.id)}
                sx={{ cursor: "pointer" }}
              >
                <TableCell>{importacion.id}</TableCell>
                <TableCell>{formatDateTime(importacion.creada_en)}</TableCell>
                <TableCell>
                  <EstadoChip estado={importacion.estado} />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </Paper>
  );
}

export default ImportacionesHistory;