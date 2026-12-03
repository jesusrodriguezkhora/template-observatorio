import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
} from "@mui/material";
import { CARGA_CONFIG } from "../config/carga";

const { texts } = CARGA_CONFIG;

function ConfirmDialog({ open, onCancel, onConfirm }) {
  return (
    <Dialog open={open} onClose={onCancel}>
      <DialogTitle>{texts.confirmTitle}</DialogTitle>
      <DialogContent>
        <DialogContentText>{texts.confirmMessage}</DialogContentText>
      </DialogContent>
      <DialogActions>
        <Button onClick={onCancel}>{texts.cancel}</Button>
        <Button onClick={onConfirm} variant="contained" color="warning">
          {texts.apply}
        </Button>
      </DialogActions>
    </Dialog>
  );
}

export default ConfirmDialog;