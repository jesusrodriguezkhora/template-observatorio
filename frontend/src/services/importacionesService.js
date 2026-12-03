import { apiRequest } from "./apiClient";

const RESOURCE = "importaciones";

export function listImportaciones() {
  return apiRequest(RESOURCE);
}

export function getImportacion(id) {
  return apiRequest(`${RESOURCE}/${id}`);
}

export function createImportacion(files) {
  const form = new FormData();
  for (const [field, file] of Object.entries(files)) {
    if (file) {
      form.append(field, file);
    }
  }
  return apiRequest(RESOURCE, { method: "POST", body: form });
}

export function applyImportacion(id) {
  return apiRequest(`${RESOURCE}/${id}/aplicar`, { method: "POST" });
}

export function discardImportacion(id) {
  return apiRequest(`${RESOURCE}/${id}/descartar`, { method: "POST" });
}