import { Chip } from "@mui/material";
import { alpha } from "@mui/material/styles";
import { CHIPS_CONFIG } from "../config/chips";
import { TABLE_CONFIG } from "../config/tables";
import { formatBoolean, toBoolean } from "./formatters";

const BOOLEAN = TABLE_CONFIG.booleanChip;

// Sí / No como etiqueta: Sí con color, No en gris.
function BooleanCell({ value, column }) {
  const text = formatBoolean(value, column);
  const boolean = toBoolean(value);
  if (!BOOLEAN.enabled || boolean === null) {
    return text;
  }

  return (
    <Chip
      component="span"
      size={CHIPS_CONFIG.size}
      label={text}
      sx={(theme) =>
        boolean
          ? {
              bgcolor: alpha(theme.palette[BOOLEAN.trueColor].main, 0.15),
              color: `${BOOLEAN.trueColor}.dark`,
              fontWeight: 600,
            }
          : {
              bgcolor: "action.hover",
              color: "text.secondary",
              fontWeight: CHIPS_CONFIG.fontWeight,
            }
      }
    />
  );
}

export default BooleanCell;