import { Link } from "@mui/material";
import { TABLE_CONFIG } from "../config/tables";

// Enlace a una web externa: el valor es la URL; linkText, el texto que se ve.
function UrlCell({ value, column }) {
  return (
    <Link
      href={value}
      target="_blank"
      rel="noopener noreferrer"
      color={column.color ?? TABLE_CONFIG.linkColor}
      underline="hover"
    >
      {column.linkText ?? value}
    </Link>
  );
}

export default UrlCell;