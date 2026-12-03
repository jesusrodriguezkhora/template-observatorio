import { Chip } from "@mui/material";
import { getEstado } from "./format";

function EstadoChip({ estado }) {
  const { label, color } = getEstado(estado);
  return <Chip size="small" label={label} color={color} />;
}

export default EstadoChip;