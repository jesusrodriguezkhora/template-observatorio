import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Box,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import { CARGA_CONFIG } from "../config/carga";
import { formatValue } from "./format";

const { maxListedKeys, texts } = CARGA_CONFIG;

function KeyList({ title, keys }) {
  if (keys.length === 0) {
    return null;
  }
  const listed = keys.slice(0, maxListedKeys);
  const rest = keys.length - listed.length;
  return (
    <Box sx={{ mb: 2 }}>
      <Typography variant="body2" sx={{ fontWeight: 500 }}>
        {title} ({keys.length})
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ wordBreak: "break-word" }}>
        {listed.join(" · ")}
        {rest > 0 && ` · y ${rest} más`}
      </Typography>
    </Box>
  );
}

function FieldChanges({ changes }) {
  if (changes.length === 0) {
    return null;
  }
  return (
    <Table size="small" sx={{ tableLayout: "fixed" }}>
      <TableHead>
        <TableRow>
          <TableCell sx={{ width: "15%" }}>Registro</TableCell>
          <TableCell sx={{ width: "20%" }}>Campo</TableCell>
          <TableCell sx={{ width: "32.5%" }}>Antes</TableCell>
          <TableCell sx={{ width: "32.5%" }}>Después</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {changes.map((change, index) => (
          <TableRow key={index}>
            <TableCell sx={{ wordBreak: "break-word" }}>{change.registro}</TableCell>
            <TableCell sx={{ wordBreak: "break-word" }}>{change.campo}</TableCell>
            <TableCell sx={{ wordBreak: "break-word" }}>{formatValue(change.antes)}</TableCell>
            <TableCell sx={{ wordBreak: "break-word" }}>{formatValue(change.despues)}</TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}

function ChangesDetail({ cambios, detalle }) {
  const sheets = Object.keys(cambios);
  if (sheets.length === 0) {
    return (
      <Typography variant="body2" sx={{ mt: 3 }}>
        {texts.noChanges}
      </Typography>
    );
  }
  return (
    <Box sx={{ mt: 3 }}>
      <Typography variant="subtitle1" component="h3" sx={{ mb: 1, fontWeight: 500 }}>
        Cambios por hoja
      </Typography>
      {sheets.map((sheet) => {
        const counts = cambios[sheet];
        const sheetDetail = detalle?.[sheet] ?? { altas: [], bajas: [], cambios: [] };
        return (
          <Accordion key={sheet} disableGutters variant="outlined">
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="body2" sx={{ fontWeight: 500, mr: 2 }}>
                {sheet}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {counts.altas} altas · {counts.bajas} bajas · {counts.cambios} cambios
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <KeyList title="Altas" keys={sheetDetail.altas} />
              <KeyList title="Bajas" keys={sheetDetail.bajas} />
              <FieldChanges changes={sheetDetail.cambios} />
            </AccordionDetails>
          </Accordion>
        );
      })}
    </Box>
  );
}

export default ChangesDetail;