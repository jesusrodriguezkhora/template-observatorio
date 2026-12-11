import { Chip } from "@mui/material";
import { alpha, darken } from "@mui/material/styles";
import { CHIPS_CONFIG } from "../config/chips";
import { TABLE_CONFIG } from "../config/tables";

const TAG = TABLE_CONFIG.tag;

// Color base de la paleta: "primary" → palette.primary.main;
// "chart.series3" → palette.chart.series3. Null si no existe.
function paletteColor(theme, color) {
  const node = color.split(".").reduce((value, key) => value?.[key], theme.palette);
  return typeof node === "string" ? node : (node?.main ?? null);
}

// Un texto como etiqueta de color. El color sale de "colors" (por valor),
// si no de "color", y si no del de config/tables.js.
function TagCell({ value, column }) {
  const text = String(value);
  const color = column.colors?.[text] ?? column.color ?? TAG.color;

  return (
    <Chip
      component="span"
      size={CHIPS_CONFIG.size}
      label={text}
      sx={(theme) => {
        // Un color que no esté en la paleta (por error) usa el de por defecto.
        const base = paletteColor(theme, color) ?? paletteColor(theme, TAG.color);
        return {
          bgcolor: alpha(base, 0.15),
          color: darken(base, 0.35),
          fontWeight: 600,
        };
      }}
    />
  );
}

export default TagCell;