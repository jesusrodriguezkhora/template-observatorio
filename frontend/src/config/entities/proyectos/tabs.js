export const tabs = [
  {
    key: "detalle",
    label: "Detalle",
    type: "grid",
    grids: [
      {
        columns: [
          { size: 3, widgets: ["cabecera"] },
          { size: 1, widgets: ["presupuesto"] },
        ],
      },
      {
        columns: [
          { size: 1, widgets: ["responsable", "aue", "reparto"] },
          { size: 1, widgets: ["informacion", "fechas"] },
          { size: 1, widgets: ["financiacion"] },
        ],
      },
      {
        columns: [
          { size: 1, widgets: ["hitos"] },
          { size: 1, widgets: ["avance"] },
        ],
      },
      {
        columns: [{ widgets: ["cronograma"] }],
      },
      {
        columns: [{ widgets: ["documentos"] }],
      },
    ],
  },
  { key: "actuaciones", label: "Actuaciones", type: "related", entity: "actuaciones" },
  { key: "instrumentos", label: "Instrumentos jurídicos", type: "related", entity: "instrumentos" },
];