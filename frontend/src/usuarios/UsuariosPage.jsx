import { useState } from "react";
import { Alert, Button, InputAdornment, TextField, Typography } from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import SearchIcon from "@mui/icons-material/Search";
import AsyncState from "../components/AsyncState";
import PageHeader from "../components/PageHeader";
import { API_URL } from "../config/api";
import { USUARIOS_CONFIG } from "../config/usuarios";
import { useAsyncData } from "../hooks/useAsyncData";
import {
  createUsuario,
  deleteUsuario,
  listRolesUsuario,
  listUsuarios,
  updateUsuario,
} from "../services/usuariosService";
import DeleteUsuarioDialog from "./DeleteUsuarioDialog";
import UsuarioDialog from "./UsuarioDialog";
import UsuariosTable from "./UsuariosTable";

const { texts } = USUARIOS_CONFIG;

function loadUsuarios() {
  return Promise.all([listUsuarios(), listRolesUsuario()]).then(([usuarios, roles]) => ({
    usuarios,
    roles,
  }));
}

function matches(usuario, query) {
  const text = query.trim().toLowerCase();
  return (
    !text ||
    usuario.nombre.toLowerCase().includes(text) ||
    usuario.email.toLowerCase().includes(text)
  );
}

function UsuariosContent({ creating, onCloseCreate }) {
  const [version, setVersion] = useState(0);
  const [query, setQuery] = useState("");
  const [editing, setEditing] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const [actionError, setActionError] = useState(null);
  const { data, loading, error } = useAsyncData(`usuarios/${version}`, loadUsuarios);

  function refresh() {
    setVersion((current) => current + 1);
  }

  async function run(action) {
    setActionError(null);
    try {
      await action();
      refresh();
    } catch (runError) {
      setActionError(runError.message);
    }
  }

  async function handleCreate(values) {
    await createUsuario(values);
    onCloseCreate();
    refresh();
  }

  async function handleEdit(values) {
    await updateUsuario(editing.id, values);
    setEditing(null);
    refresh();
  }

  function handleDelete() {
    const usuario = deleting;
    setDeleting(null);
    run(() => deleteUsuario(usuario.id));
  }

  return (
    <>
      <TextField
        fullWidth
        size="small"
        placeholder={texts.search}
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        sx={{ mb: 3 }}
        slotProps={{
          input: {
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon fontSize="small" />
              </InputAdornment>
            ),
          },
          htmlInput: { "aria-label": texts.search },
        }}
      />
      {actionError && (
        <Alert severity="error" onClose={() => setActionError(null)} sx={{ mb: 2 }}>
          {actionError}
        </Alert>
      )}
      <AsyncState loading={loading} error={error}>
        {() => {
          const visible = data.usuarios.filter((usuario) => matches(usuario, query));
          return (
            <>
              {visible.length > 0 ? (
                <UsuariosTable
                  usuarios={visible}
                  onEdit={setEditing}
                  onToggle={(usuario) =>
                    run(() => updateUsuario(usuario.id, { activo: !usuario.activo }))
                  }
                  onDelete={setDeleting}
                />
              ) : (
                <Typography color="text.secondary">
                  {data.usuarios.length === 0 ? texts.empty : texts.noResults}
                </Typography>
              )}
              {creating && (
                <UsuarioDialog
                  usuario={null}
                  roles={data.roles}
                  onCancel={onCloseCreate}
                  onSave={handleCreate}
                />
              )}
              {editing && (
                <UsuarioDialog
                  usuario={editing}
                  roles={data.roles}
                  onCancel={() => setEditing(null)}
                  onSave={handleEdit}
                />
              )}
              {deleting && (
                <DeleteUsuarioDialog
                  usuario={deleting}
                  onCancel={() => setDeleting(null)}
                  onConfirm={handleDelete}
                />
              )}
            </>
          );
        }}
      </AsyncState>
    </>
  );
}

function UsuariosPage() {
  const [creating, setCreating] = useState(false);

  return (
    <>
      <PageHeader
        title={USUARIOS_CONFIG.title}
        actions={
          API_URL && (
            <Button variant="contained" startIcon={<AddIcon />} onClick={() => setCreating(true)}>
              {texts.create}
            </Button>
          )
        }
      />
      {API_URL ? (
        <UsuariosContent creating={creating} onCloseCreate={() => setCreating(false)} />
      ) : (
        <Alert severity="info">{texts.noApi}</Alert>
      )}
    </>
  );
}

export default UsuariosPage;