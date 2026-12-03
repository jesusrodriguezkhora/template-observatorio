import { ROLES } from "./roles";

export const CARGA_CONFIG = Object.freeze({
  path: "/carga",
  title: "Carga de datos",
  roles: [ROLES.ADMINISTRACION],

  // Ficheros que pide la carga. "field" es el nombre del campo en el backend
  // (POST /api/importaciones) y "label" lo que se ve en pantalla.
  workbooks: [
    { field: "auxiliar", label: "MasterView Auxiliar" },
    { field: "proyectos", label: "MasterView Proyectos" },
    { field: "actuaciones", label: "MasterView Actuaciones" },
    { field: "iijj", label: "MasterView IIJJ" },
  ],
  accept: ".xlsx",

  // Cómo se muestra cada estado de una importación (color de un Chip de MUI).
  estados: {
    previsualizada: { label: "Pendiente de aplicar", color: "warning" },
    aplicada: { label: "Aplicada", color: "success" },
    descartada: { label: "Descartada", color: "default" },
    fallida: { label: "Fallida", color: "error" },
  },

  // Nombre del .zip si el backend no lo indica.
  exportFilename: "MasterView.zip",

  // Máximo de altas o bajas que se listan por hoja; del resto solo se da el número.
  maxListedKeys: 50,

  texts: {
    noApi: "La carga de datos necesita el backend: configura VITE_API_URL.",
    exportTitle: "Descargar los datos actuales",
    exportHint:
      "Las cuatro MasterView con los datos que hay ahora, en un .zip, listas para editarlas y volver a subirlas.",
    export: "Descargar Excel",
    exporting: "Preparando…",
    uploadTitle: "Subir las MasterView",
    uploadHint:
      "Sube solo las que hayan cambiado: las que no subas se toman de los datos actuales.",
    chooseFile: "Elegir fichero",
    upload: "Subir y previsualizar",
    uploading: "Validando…",
    historyTitle: "Historial de cargas",
    historyEmpty: "Todavía no se ha hecho ninguna carga.",
    completed: "Tomadas de los datos actuales",
    pendingHint:
      "Revisa los cambios. Al aplicar se guardan en los datos del observatorio (antes se hace una copia de seguridad).",
    failedHint: "Los ficheros tienen errores: corrígelos y vuelve a subirlos.",
    apply: "Aplicar",
    discard: "Descartar",
    noChanges: "Sin cambios respecto a los datos actuales.",
    confirmTitle: "¿Aplicar esta carga?",
    confirmMessage:
      "Se aplicarán los cambios de esta carga a los datos del observatorio. Antes se hará una copia de seguridad.",
    cancel: "Cancelar",
    empty: "(vacío)",
  },
});