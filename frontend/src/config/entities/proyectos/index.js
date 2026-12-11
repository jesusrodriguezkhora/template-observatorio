import { columns } from "./columns";
import { tabs } from "./tabs";
import { widgets } from "./widgets";

export const proyectos = {
  key: "proyectos",
  labels: { singular: "Proyecto", plural: "Proyectos" },
  displayField: "nombre",
  parent: null,
  columns,
  widgets,
  browser: {
    stats: [
      { label: "Proyectos", aggregate: "count", color: "chart.series1" },
      {
        label: "Presupuesto concedido",
        aggregate: "sum",
        field: "presupuesto_concedido",
        valueType: "currency",
        compact: true,
        color: "chart.series1",
      },
      {
        label: "Inversión total",
        aggregate: "sum",
        field: "presupuesto_adjudicado",
        valueType: "currency",
        compact: true,
        color: "chart.series1",
      },
      {
        label: "% de ejecución",
        aggregate: "ratio",
        field: "presupuesto_ejecutado",
        of: "presupuesto_concedido",
        valueType: "percent",
        color: "chart.series1",
      },
    ],
  },
  detail: { tabs },
};