export const widgets = {
  identificacion: {
    title: "Identificación",
    fragments: [
      { type: "info", subtitle: "Tipo de instrumento", field: "tipo", valueType: "ref", catalog: "tipos_iijj" },
      { type: "info", subtitle: "Expediente", field: "numero_expediente" },
      { type: "info", subtitle: "Importe adjudicado (sin IVA)", field: "importe_adjudicacion_sin_iva", valueType: "currency" },
    ],
  },
  fechas: {
    title: "Fechas",
    fragments: [{ type: "info", subtitle: "Fecha de formalización", field: "fecha_formalizado", valueType: "date" }],
  },
};