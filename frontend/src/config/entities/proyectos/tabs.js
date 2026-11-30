export const tabs = [
  {
    key: "detalle",
    label: "Detalle",
    type: "grid",
    grids: [
      {
        columns: [
          { size: 5, widgets: ["cabecera"] },
          { size: 4, widgets: ["presupuesto"] },
        ],
      },
      {
        columns: [
          { size: 1, widgets: ["responsable", "avance"] },
          { size: 1, widgets: ["informacion", "fechas"] },
          { size: 1, widgets: ["financiacion"] },
        ],
      },
      {
        columns: [{ widgets: ["cronograma"] }],
      },
    ],
  },
  { key: "actuaciones", label: "Actuaciones", type: "related", entity: "actuaciones" },
  { key: "instrumentos", label: "Instrumentos jurídicos", type: "related", entity: "instrumentos" },
];