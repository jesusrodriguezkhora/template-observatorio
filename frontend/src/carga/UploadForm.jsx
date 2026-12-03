import { useState } from "react";
import { Alert, Box, Button, Paper, Stack, Typography } from "@mui/material";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import { CARGA_CONFIG } from "../config/carga";
import { createImportacion } from "../services/importacionesService";

const { workbooks, accept, texts } = CARGA_CONFIG;

function FilePicker({ workbook, file, onChange }) {
  function handleChange(event) {
    onChange(workbook.field, event.target.files[0] ?? null);
    event.target.value = "";
  }

  return (
    <Box sx={{ display: "flex", alignItems: "center", gap: 2, flexWrap: "wrap" }}>
      <Typography variant="body2" sx={{ width: 200, fontWeight: 500 }}>
        {workbook.label}
      </Typography>
      <Button component="label" variant="outlined" size="small" startIcon={<UploadFileIcon />}>
        {texts.chooseFile}
        <input hidden type="file" accept={accept} onChange={handleChange} />
      </Button>
      <Typography variant="body2" color="text.secondary" noWrap sx={{ minWidth: 0 }}>
        {file?.name ?? "—"}
      </Typography>
    </Box>
  );
}

function UploadForm({ onUploaded }) {
  const [files, setFiles] = useState({});
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const hasFiles = workbooks.some((workbook) => files[workbook.field]);

  function handleFileChange(field, file) {
    setFiles((current) => ({ ...current, [field]: file }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSending(true);
    setError(null);
    try {
      const importacion = await createImportacion(files);
      setFiles({});
      onUploaded(importacion);
    } catch (uploadError) {
      setError(uploadError);
    } finally {
      setSending(false);
    }
  }

  return (
    <Paper component="form" variant="outlined" onSubmit={handleSubmit} sx={{ p: 2 }}>
      <Typography variant="h6" component="h2" sx={{ mb: 1 }}>
        {texts.uploadTitle}
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {texts.uploadHint}
      </Typography>
      <Stack spacing={1.5}>
        {workbooks.map((workbook) => (
          <FilePicker
            key={workbook.field}
            workbook={workbook}
            file={files[workbook.field]}
            onChange={handleFileChange}
          />
        ))}
      </Stack>
      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error.message}
        </Alert>
      )}
      <Button type="submit" variant="contained" disabled={!hasFiles || sending} sx={{ mt: 2 }}>
        {sending ? texts.uploading : texts.upload}
      </Button>
    </Paper>
  );
}

export default UploadForm;