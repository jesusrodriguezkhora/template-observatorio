export const columns = [
  { field: "id", label: "ID", searchable: true },
  { field: "nombre", label: "Nombre del instrumento", type: "link", searchable: true },
  { field: "importe_adjudicacion_con_iva", label: "Importe adjudicado (con IVA)", type: "currency" },
  { field: "id_actuacion", label: "Actuación", type: "ref", entity: "actuaciones", searchable: true },
];