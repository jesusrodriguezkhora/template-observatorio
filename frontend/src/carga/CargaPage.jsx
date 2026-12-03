import { useState } from "react";
import { Alert, Box, Stack } from "@mui/material";
import AsyncState from "../components/AsyncState";
import PageHeader from "../components/PageHeader";
import { API_URL } from "../config/api";
import { CARGA_CONFIG } from "../config/carga";
import { clearCatalogCache } from "../entities/queries";
import { useAsyncData } from "../hooks/useAsyncData";
import { listImportaciones } from "../services/importacionesService";
import ExportCard from "./ExportCard";
import ImportacionPanel from "./ImportacionPanel";
import ImportacionesHistory from "./ImportacionesHistory";
import UploadForm from "./UploadForm";

function CargaContent() {
  const [version, setVersion] = useState(0);
  const [selectedId, setSelectedId] = useState(null);
  const { data, loading, error } = useAsyncData(`importaciones/${version}`, listImportaciones);

  const pending = data?.find((importacion) => importacion.estado === "previsualizada");
  const currentId = selectedId ?? pending?.id ?? null;

  function refresh() {
    setVersion((current) => current + 1);
  }

  function handleUploaded(importacion) {
    setSelectedId(importacion.id);
    refresh();
  }

  return (
    <Box
      sx={{
        display: "grid",
        gap: 3,
        gridTemplateColumns: { xs: "1fr", lg: "minmax(0, 2fr) minmax(0, 1fr)" },
        alignItems: "start",
      }}
    >
      <Stack spacing={3} sx={{ minWidth: 0 }}>
        <ExportCard />
        <UploadForm onUploaded={handleUploaded} />
        {currentId !== null && (
          <ImportacionPanel
            id={currentId}
            version={version}
            onChanged={refresh}
            onApplied={clearCatalogCache}
          />
        )}
      </Stack>
      <AsyncState loading={loading} error={error}>
        {() => (
          <ImportacionesHistory
            importaciones={data}
            selectedId={currentId}
            onSelect={setSelectedId}
          />
        )}
      </AsyncState>
    </Box>
  );
}

function CargaPage() {
  return (
    <>
      <PageHeader title={CARGA_CONFIG.title} />
      {API_URL ? (
        <CargaContent />
      ) : (
        <Alert severity="info">{CARGA_CONFIG.texts.noApi}</Alert>
      )}
    </>
  );
}

export default CargaPage;