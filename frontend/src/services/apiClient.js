import { API_URL } from "../config/api";
import { ApiError } from "./errors";
import { notifySessionExpired } from "./sessionEvents";

function buildUrl(path, params = {}) {
  const url = new URL(`${API_URL}/${path}`, window.location.origin);
  for (const [field, value] of Object.entries(params)) {
    for (const item of [value].flat()) {
      url.searchParams.append(field, String(item));
    }
  }
  return url;
}

async function readDetail(response) {
  try {
    const body = await response.json();
    return typeof body?.detail === "string" ? body.detail : null;
  } catch {
    return null;
  }
}

async function throwIfFailed(response) {
  if (response.ok) {
    return;
  }
  if (response.status === 401) {
    notifySessionExpired();
  }
  throw new ApiError(response.status, await readDetail(response));
}

function encodeBody(body) {
  if (body === undefined) {
    return { headers: {}, payload: undefined };
  }
  if (body instanceof FormData) {
    // El navegador pone el Content-Type con el separador de las partes.
    return { headers: {}, payload: body };
  }
  return {
    headers: { "Content-Type": "application/json" },
    payload: JSON.stringify(body),
  };
}

function filenameFrom(response) {
  const header = response.headers.get("Content-Disposition") ?? "";
  return header.match(/filename="?([^";]+)"?/)?.[1] ?? null;
}

export async function apiRequest(path, { method = "GET", params, body } = {}) {
  const { headers, payload } = encodeBody(body);
  const response = await fetch(buildUrl(path, params), {
    method,
    credentials: "include",
    headers: { Accept: "application/json", ...headers },
    body: payload,
  });
  await throwIfFailed(response);
  return response.status === 204 ? null : response.json();
}

export async function apiDownload(path, params) {
  const response = await fetch(buildUrl(path, params), {
    credentials: "include",
  });
  await throwIfFailed(response);
  return { blob: await response.blob(), filename: filenameFrom(response) };
}