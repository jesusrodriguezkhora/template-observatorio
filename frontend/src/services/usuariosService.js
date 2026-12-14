import { apiRequest } from "./apiClient";

const RESOURCE = "usuarios";

export function listUsuarios() {
  return apiRequest(RESOURCE);
}

// Roles que se pueden asignar desde la pantalla (todos menos administración).
export function listRolesUsuario() {
  return apiRequest(`${RESOURCE}/roles`);
}

export function createUsuario(data) {
  return apiRequest(RESOURCE, { method: "POST", body: data });
}

// Solo cambian los campos que se envían (nombre, email, rol, activo).
export function updateUsuario(id, data) {
  return apiRequest(`${RESOURCE}/${id}`, { method: "PATCH", body: data });
}

export function deleteUsuario(id) {
  return apiRequest(`${RESOURCE}/${id}`, { method: "DELETE" });
}