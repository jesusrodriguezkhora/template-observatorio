import { useState } from "react";
import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  MenuItem,
  Stack,
  TextField,
} from "@mui/material";
import { ROLE_LABELS } from "../config/roles";
import { USUARIOS_CONFIG } from "../config/usuarios";

const { texts } = USUARIOS_CONFIG;

// Alta (usuario = null) o edición. La contraseña solo se pide en el alta.
function UsuarioDialog({ usuario, roles, onCancel, onSave }) {
  const isNew = usuario === null;
  const [values, setValues] = useState({
    nombre: usuario?.nombre ?? "",
    email: usuario?.email ?? "",
    rol: usuario?.rol ?? roles[0] ?? "",
    password: "",
  });
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);

  function handleChange(field) {
    return (event) => setValues((current) => ({ ...current, [field]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError(null);
    const { password, ...data } = values;
    try {
      await onSave(isNew ? { ...data, password } : data);
    } catch (saveError) {
      setError(saveError.message);
      setSaving(false);
    }
  }

  return (
    <Dialog open onClose={onCancel} fullWidth maxWidth="xs">
      <form onSubmit={handleSubmit}>
        <DialogTitle>{isNew ? texts.createTitle : texts.editTitle}</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 1 }}>
            {error && <Alert severity="error">{error}</Alert>}
            <TextField
              label={texts.fields.nombre}
              value={values.nombre}
              onChange={handleChange("nombre")}
              required
              autoFocus
            />
            <TextField
              label={texts.fields.email}
              type="email"
              value={values.email}
              onChange={handleChange("email")}
              required
            />
            <TextField
              select
              label={texts.fields.rol}
              value={values.rol}
              onChange={handleChange("rol")}
              required
            >
              {roles.map((rol) => (
                <MenuItem key={rol} value={rol}>
                  {ROLE_LABELS[rol] ?? rol}
                </MenuItem>
              ))}
            </TextField>
            {isNew && (
              <TextField
                label={texts.fields.password}
                type="password"
                value={values.password}
                onChange={handleChange("password")}
                helperText={texts.passwordHint}
                autoComplete="new-password"
                required
                slotProps={{ htmlInput: { minLength: 10 } }}
              />
            )}
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={onCancel}>{texts.cancel}</Button>
          <Button type="submit" variant="contained" disabled={saving}>
            {texts.save}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}

export default UsuarioDialog;