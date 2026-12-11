import { Box, LinearProgress } from "@mui/material";
import { TABLE_CONFIG } from "../config/tables";
import { formatPercent } from "./formatters";

const BAR = TABLE_CONFIG.percentBar;

// Con bar: true, el porcentaje lleva debajo una barra de 0 a 100 %.
function PercentCell({ value, column }) {
  const text = formatPercent(value, column);
  if (!column.bar) {
    return text;
  }
  const number = Number(value);
  const ratio = column.fraction ? number : number / 100;
  const width = Number.isFinite(ratio) ? Math.min(Math.max(ratio, 0), 1) * 100 : 0;

  return (
    <Box
      component="span"
      sx={{
        display: "inline-flex",
        flexDirection: "column",
        gap: 0.5,
        minWidth: BAR.minWidth,
        verticalAlign: "middle",
        textAlign: "right",
      }}
    >
      <span>{text}</span>
      <LinearProgress
        variant="determinate"
        value={width}
        color={column.barColor ?? BAR.color}
        aria-hidden
        sx={{ height: BAR.height, borderRadius: BAR.height }}
      />
    </Box>
  );
}

export default PercentCell;