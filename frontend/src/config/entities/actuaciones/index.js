import { columns } from "./columns";
import { tabs } from "./tabs";
import { widgets } from "./widgets";

export const actuaciones = {
  key: "actuaciones",
  labels: { singular: "Actuación", plural: "Actuaciones" },
  displayField: "nombre",
  parent: { entity: "proyectos", field: "id_proyecto" },
  columns,
  widgets,
  browser: {
    stats: [
      {
        label: "En ejecución",
        aggregate: "count",
        where: { field: "estado", equals: "3" },
        color: "chart.series1",
      },
      {
        label: "Finalizan este año",
        aggregate: "count",
        where: { field: "fecha_fin", thisYear: true },
        color: "chart.series1",
      },
      {
        label: "Presupuesto ejecutado",
        aggregate: "sum",
        field: "ejecutado",
        valueType: "currency",
        compact: true,
        color: "chart.series1",
      },
      {
        label: "Presupuesto concedido",
        aggregate: "sum",
        field: "presupuesto_concedido",
        valueType: "currency",
        compact: true,
        color: "chart.series1",
      },
    ],
  },
  detail: { tabs },
};