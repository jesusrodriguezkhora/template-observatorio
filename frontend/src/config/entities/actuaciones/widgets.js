export const widgets = {
  general: {
    title: "Información general",
    fragments: [
      { type: "info", subtitle: "Descripción", field: "descripcion" },
      { type: "info", subtitle: "Temas", field: "temas", valueType: "chips", catalog: "temas", hideIfEmpty: true },
      { type: "info", subtitle: "Subtemas", field: "subtemas", valueType: "chips", catalog: "subtemas", hideIfEmpty: true },
    ],
  },
  fechas: {
    title: "Fechas previstas",
    fragments: [
      { type: "info", subtitle: "Fecha de inicio", field: "fecha_inicio", valueType: "date" },
      { type: "info", subtitle: "Fecha de fin", field: "fecha_fin", valueType: "date" },
    ],
  },
};