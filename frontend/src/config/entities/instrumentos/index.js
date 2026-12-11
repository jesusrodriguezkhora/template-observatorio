import { columns } from "./columns";
import { tabs } from "./tabs";
import { widgets } from "./widgets";

export const instrumentos = {
  key: "instrumentos",
  labels: { singular: "Instrumento jurídico", plural: "Instrumentos jurídicos" },
  displayField: "nombre",
  parent: { entity: "actuaciones", field: "id_actuacion" },
  columns,
  widgets,
  browser: {
    stats: [
      { label: "Instrumentos", aggregate: "count", color: "chart.series1" },
      {
        label: "En licitación",
        aggregate: "count",
        where: { field: "estado", equals: "2" },
        color: "chart.series1",
      },
      {
        label: "Importe adjudicado (con IVA)",
        aggregate: "sum",
        field: "importe_adjudicacion_con_iva",
        valueType: "currency",
        compact: true,
        color: "chart.series1",
      },
      {
        label: "Ejecutado",
        aggregate: "sum",
        field: "ejecutado",
        valueType: "currency",
        compact: true,
        color: "chart.series1",
      },
    ],
  },
  detail: { tabs },
};