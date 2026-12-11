export const tabs = [
  {
    key: "detalle",
    label: "Detalle",
    type: "grid",
    grids: [
      {
        columns: [{ widgets: ["cabecera"] }],
      },
      {
        columns: [
          { size: 1, widgets: ["adjudicatario", "estado"] },
          { size: 2, widgets: ["general", "presupuesto", "tipologias"] },
        ],
      },
    ],
  },
];