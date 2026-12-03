export const columns = [
  { field: "id", label: "ID", searchable: true },
  { field: "nombre", label: "Nombre del instrumento", type: "link", searchable: true },
  { field: "importe_adjudicacion_sin_iva", label: "Importe adjudicado (sin IVA)", type: "currency" },
  { field: "id_actuacion", label: "Actuación", type: "ref", entity: "actuaciones", searchable: true },
];