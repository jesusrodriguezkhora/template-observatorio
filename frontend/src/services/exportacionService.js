import { apiDownload } from "./apiClient";

export function downloadMasterViews() {
  return apiDownload("exportacion");
}