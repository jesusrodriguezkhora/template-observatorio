export const API_URL = (import.meta.env.VITE_API_URL ?? "").replace(/\/+$/, "");

// Entidades y catálogos que se piden a la API: clave del frontend → recurso del
// backend. Lo que no esté aquí sale de los datos simulados (src/mocks/data.js).
export const API_RESOURCES = Object.freeze({
  temas: "temas",
  subtemas: "subtemas",
  estados_actuacion: "estados_actuacion",
  estados_iijj: "estados_iijj",
  tipos_iijj: "tipos_iijj",
  proyectos: "proyectos",
  actuaciones: "actuaciones",
  instrumentos: "iijj",
  aue: "aue",
  objetivos_dnsh: "objetivos_dnsh",
  documentos_dnsh: "documentos_dnsh",
});