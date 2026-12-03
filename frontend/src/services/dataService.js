import { API_RESOURCES, API_URL } from "../config/api";
import * as httpAdapter from "./httpAdapter";
import * as mockAdapter from "./mockAdapter";

function route(key) {
  if (API_URL && Object.hasOwn(API_RESOURCES, key)) {
    return { adapter: httpAdapter, resource: API_RESOURCES[key] };
  }
  return { adapter: mockAdapter, resource: key };
}

export function listResource(key, filters) {
  const { adapter, resource } = route(key);
  return adapter.list(resource, filters);
}

export function getResource(key, id) {
  const { adapter, resource } = route(key);
  return adapter.get(resource, id);
}