import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
} from "@mui/material";
import { USUARIOS_CONFIG } from "../config/usuarios";

const { texts } = USUARIOS_CONFIG;

function DeleteUsuarioDialog({ usuario, onCancel, onConfirm }) {
  return (
    <Dialog open onClose={onCancel}>
      <DialogTitle>{texts.deleteTitle}</DialogTitle>
      <DialogContent>
        <DialogContentText>{texts.deleteMessage(usuario.nombre)}</DialogContentText>
      </DialogContent>
      <DialogActions>
        <Button onClick={onCancel}>{texts.cancel}</Button>
        <Button onClick={onConfirm} variant="contained" color="error">
          {texts.delete}
        </Button>
      </DialogActions>
    </Dialog>
  );
}

export default DeleteUsuarioDialog;