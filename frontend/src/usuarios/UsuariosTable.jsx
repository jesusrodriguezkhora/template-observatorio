import {
  Chip,
  IconButton,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
} from "@mui/material";
import DeleteOutlined from "@mui/icons-material/DeleteOutlined";
import EditOutlined from "@mui/icons-material/EditOutlined";
import PersonOffOutlined from "@mui/icons-material/PersonOffOutlined";
import PersonOutlined from "@mui/icons-material/PersonOutlined";
import { ROLE_LABELS } from "../config/roles";
import { TABLE_CONFIG } from "../config/tables";
import { USUARIOS_CONFIG } from "../config/usuarios";

const { texts } = USUARIOS_CONFIG;

const headerRowSx = (theme) => ({
  bgcolor: `rgba(${theme.vars.palette.primary.mainChannel} / 0.06)`,
});

function Action({ title, onClick, children, color }) {
  return (
    <Tooltip title={title}>
      <IconButton size="small" onClick={onClick} aria-label={title} color={color}>
        {children}
      </IconButton>
    </Tooltip>
  );
}

function UsuariosTable({ usuarios, onEdit, onToggle, onDelete }) {
  return (
    <TableContainer
      component={Paper}
      variant="outlined"
      sx={{ borderRadius: TABLE_CONFIG.borderRadius }}
    >
      <Table size={TABLE_CONFIG.dense ? "small" : "medium"} aria-label="Listado de usuarios">
        <TableHead>
          <TableRow sx={headerRowSx}>
            {["nombre", "email", "rol", "activo"].map((field) => (
              <TableCell key={field} sx={{ fontWeight: 600, py: TABLE_CONFIG.headerPaddingY }}>
                {texts.columns[field]}
              </TableCell>
            ))}
            <TableCell align="right" sx={{ fontWeight: 600, py: TABLE_CONFIG.headerPaddingY }}>
              {texts.columns.acciones}
            </TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {usuarios.map((usuario) => (
            <TableRow key={usuario.id} hover>
              <TableCell>{usuario.nombre}</TableCell>
              <TableCell>{usuario.email}</TableCell>
              <TableCell>{ROLE_LABELS[usuario.rol] ?? usuario.rol}</TableCell>
              <TableCell>
                <Chip
                  size="small"
                  label={usuario.activo ? texts.active : texts.inactive}
                  color={usuario.activo ? "success" : "default"}
                  variant={usuario.activo ? "filled" : "outlined"}
                />
              </TableCell>
              <TableCell align="right" sx={{ whiteSpace: "nowrap" }}>
                <Action title={texts.edit} onClick={() => onEdit(usuario)}>
                  <EditOutlined fontSize="small" />
                </Action>
                <Action
                  title={usuario.activo ? texts.deactivate : texts.activate}
                  onClick={() => onToggle(usuario)}
                >
                  {usuario.activo ? (
                    <PersonOffOutlined fontSize="small" />
                  ) : (
                    <PersonOutlined fontSize="small" />
                  )}
                </Action>
                <Action title={texts.delete} onClick={() => onDelete(usuario)} color="error">
                  <DeleteOutlined fontSize="small" />
                </Action>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}

export default UsuariosTable;