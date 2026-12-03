import { useState } from "react";
import { Alert, Button, Paper, Typography } from "@mui/material";
import DownloadIcon from "@mui/icons-material/Download";
import { CARGA_CONFIG } from "../config/carga";
import { downloadMasterViews } from "../services/exportacionService";
import { saveFile } from "../utils/download";

const { texts } = CARGA_CONFIG;

function ExportCard() {
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState(null);

  async function handleDownload() {
    setDownloading(true);
    setError(null);
    try {
      const { blob, filename } = await downloadMasterViews();
      saveFile(blob, filename ?? CARGA_CONFIG.exportFilename);
    } catch (downloadError) {
      setError(downloadError);
    } finally {
      setDownloading(false);
    }
  }

  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      <Typography variant="h6" component="h2" sx={{ mb: 1 }}>
        {texts.exportTitle}
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {texts.exportHint}
      </Typography>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error.message}
        </Alert>
      )}
      <Button
        variant="outlined"
        startIcon={<DownloadIcon />}
        disabled={downloading}
        onClick={handleDownload}
      >
        {downloading ? texts.exporting : texts.export}
      </Button>
    </Paper>
  );
}

export default ExportCard;