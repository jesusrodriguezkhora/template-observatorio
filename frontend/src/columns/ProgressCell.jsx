import { Box, LinearProgress, Stack } from "@mui/material";
import { toNumber } from "../charts/distribution";
import { TABLE_CONFIG } from "../config/tables";
import { formatNumber, formatPercent } from "./formatters";
import { getFieldValue } from "./helpers";

const PROGRESS = TABLE_CONFIG.progress;

// Valor frente a un objetivo de la misma fila (target): "0,4 ha · 22 %" y
// una barra. Al llegar al objetivo, la barra cambia de color.
function ProgressCell({ value, row, column }) {
  const current = toNumber(value);
  const target = toNumber(getFieldValue(row, column.target));
  const ratio = current !== null && target > 0 ? current / target : null;
  const unit = column.unit ? getFieldValue(row, column.unit) : null;
  const complete = ratio !== null && ratio >= 1;

  return (
    <Box
      component="span"
      sx={{
        display: "inline-flex",
        flexDirection: "column",
        gap: 0.5,
        minWidth: PROGRESS.minWidth,
        width: "100%",
        verticalAlign: "middle",
      }}
    >
      <Stack component="span" direction="row" spacing={1} sx={{ justifyContent: "space-between" }}>
        <span>
          {formatNumber(value, column)}
          {unit ? ` ${unit}` : ""}
        </span>
        {ratio !== null && (
          <Box component="span" sx={{ color: "text.secondary" }}>
            {formatPercent(ratio, { fraction: true, decimals: 0 })}
          </Box>
        )}
      </Stack>
      <LinearProgress
        variant="determinate"
        value={ratio === null ? 0 : Math.min(ratio, 1) * 100}
        color={complete ? PROGRESS.completeColor : PROGRESS.color}
        aria-hidden
        sx={{ height: PROGRESS.height, borderRadius: PROGRESS.height }}
      />
    </Box>
  );
}

export default ProgressCell;