import { useState } from "react";
import { Alert, Box, Button, Paper, Stack, Typography } from "@mui/material";
import AsyncState from "../components/AsyncState";
import { CARGA_CONFIG } from "../config/carga";
import { useAsyncData } from "../hooks/useAsyncData";
import {
  applyImportacion,
  discardImportacion,
  getImportacion,
} from "../services/importacionesService";
import ChangesDetail from "./ChangesDetail";
import ConfirmDialog from "./ConfirmDialog";
import EstadoChip from "./EstadoChip";
import IssuesTable from "./IssuesTable";
import { formatDateTime, workbookLabel } from "./format";

const { texts } = CARGA_CONFIG;

function ImportacionView({ importacion, busy, onApply, onDiscard }) {
  const [confirming, setConfirming] = useState(false);
  const resumen = importacion.resumen ?? {};
  const issues = resumen.incidencias ?? [];
  const errors = issues.filter((issue) => issue.nivel === "error");
  const warnings = issues.filter((issue) => issue.nivel !== "error");
  const pending = importacion.estado === "previsualizada";
  const completed = (resumen.completados ?? []).map(workbookLabel);

  function handleConfirm() {
    setConfirming(false);
    onApply();
  }

  return (
    <>
      <Box sx={{ display: "flex", alignItems: "center", gap: 1.5, flexWrap: "wrap" }}>
        <Typography variant="h6" component="h2">
          Carga {importacion.id}
        </Typography>
        <EstadoChip estado={importacion.estado} />
      </Box>
      <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
        Subida el {formatDateTime(importacion.creada_en)}
        {importacion.aplicada_en && ` · aplicada el ${formatDateTime(importacion.aplicada_en)}`}
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ wordBreak: "break-word" }}>
        {importacion.fichero}
      </Typography>
      {completed.length > 0 && (
        <Typography variant="body2" color="text.secondary">
          {texts.completed}: {completed.join(", ")}
        </Typography>
      )}

      {pending && (
        <Alert severity="info" sx={{ mt: 2 }}>
          {texts.pendingHint}
        </Alert>
      )}
      {importacion.estado === "fallida" && errors.length > 0 && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {texts.failedHint}
        </Alert>
      )}

      {pending && (
        <Stack direction="row" spacing={1} sx={{ mt: 2 }}>
          <Button variant="contained" color="warning" disabled={busy} onClick={() => setConfirming(true)}>
            {texts.apply}
          </Button>
          <Button variant="outlined" disabled={busy} onClick={onDiscard}>
            {texts.discard}
          </Button>
        </Stack>
      )}

      <IssuesTable title="Errores" issues={errors} />
      <IssuesTable title="Avisos" issues={warnings} />
      {resumen.cambios && <ChangesDetail cambios={resumen.cambios} detalle={resumen.detalle} />}

      <ConfirmDialog
        open={confirming}
        onCancel={() => setConfirming(false)}
        onConfirm={handleConfirm}
      />
    </>
  );
}

function ImportacionPanel({ id, version, onChanged, onApplied }) {
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState(null);
  const { data, loading, error } = useAsyncData(`importacion/${id}/${version}`, () =>
    getImportacion(id),
  );

  async function run(action, onDone) {
    setBusy(true);
    setActionError(null);
    try {
      await action(id);
      onDone?.();
    } catch (requestError) {
      setActionError(requestError);
    } finally {
      setBusy(false);
      onChanged();
    }
  }

  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      {actionError && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {actionError.message}
        </Alert>
      )}
      <AsyncState loading={loading} error={error}>
        {() => (
          <ImportacionView
            importacion={data}
            busy={busy}
            onApply={() => run(applyImportacion, onApplied)}
            onDiscard={() => run(discardImportacion)}
          />
        )}
      </AsyncState>
    </Paper>
  );
}

export default ImportacionPanel;