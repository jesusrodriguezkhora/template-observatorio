export const tabs = [
  {
    key: "detalle",
    label: "Detalle",
    type: "grid",
    grids: [
      {
        columns: [
          { size: 1, widgets: ["cabecera"] },
          { size: 1, widgets: ["general"] },
        ],
      },
      {
        columns: [
          { size: 1, widgets: ["alertas", "responsables", "clasificacion"] },
          { size: 2, widgets: ["presupuesto"] },
        ],
      },
      {
        columns: [{ widgets: ["tipologias"] }],
      },
      {
        columns: [{ widgets: ["dnsh"] }],
      },
      {
        columns: [{ widgets: ["indicadores"] }],
      },
    ],
  },
  { key: "instrumentos", label: "Instrumentos jurídicos", type: "related", entity: "instrumentos" },
];