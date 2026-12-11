export const widgets = {
  cabecera: {
    fragments: [
      {
        type: "title",
        overline: "id",
        overlineLabel: "ID instrumento",
        title: "nombre",
        badges: [
          { field: "tipo", catalog: "tipos_iijj" },
          { field: "estado", catalog: "estados_iijj" },
        ],
      },
    ],
  },
  adjudicatario: {
    title: "Adjudicatario",
    fragments: [{ type: "info", subtitle: "Nombre", field: "adjudicatario", hideIfEmpty: true }],
  },
  estado: {
    title: "Estado",
    fragments: [
      {
        type: "steps",
        steps: [
          { label: "En redacción", field: "fecha_redaccion" },
          { label: "En licitación", field: "fecha_licitacion" },
          { label: "Adjudicado", field: "fecha_adjudicacion" },
          { label: "Formalizado", field: "fecha_formalizado" },
          { label: "En ejecución", field: "fecha_inicio", end: "fecha_fin" },
          { label: "Modificado", field: "fecha_modificado", optional: true },
          { label: "Finalizado", field: "fecha_finalizacion" },
        ],
        hideIfEmpty: true,
      },
    ],
  },
  general: {
    title: "Información general",
    fragments: [
      {
        type: "stats",
        layout: "row",
        items: [
          {
            label: "Nº expediente",
            field: "numero_expediente",
            color: "chart.series5",
            hideIfEmpty: true,
          },
          {
            label: "Tipo",
            field: "tipo",
            valueType: "ref",
            catalog: "tipos_iijj",
            color: "chart.series3",
          },
        ],
      },
      {
        type: "keyvalue",
        rows: [
          { label: "Fecha de inicio", field: "fecha_inicio", valueType: "date", hideIfEmpty: true },
          { label: "Fecha de fin", field: "fecha_fin", valueType: "date", hideIfEmpty: true },
          { label: "Duración (meses)", field: "duracion_meses", valueType: "number", hideIfEmpty: true },
        ],
        hideIfEmpty: true,
      },
      { type: "info", subtitle: "Descripción", field: "descripcion", hideIfEmpty: true },
      {
        type: "info",
        subtitle: "Enlace PLACSP",
        field: "enlace_placsp",
        valueType: "url",
        linkText: "Ver la licitación en la Plataforma de Contratación del Sector Público",
        color: "primary.main",
        hideIfEmpty: true,
      },
    ],
  },
  presupuesto: {
    title: "Presupuesto",
    fragments: [
      {
        type: "stats",
        layout: "row",
        valueScale: 10,
        items: [
          {
            label: "Licitación (con IVA)",
            field: "importe_licitacion_con_iva",
            valueType: "currency",
            color: "chart.series7",
            hideIfEmpty: true,
          },
          {
            label: "Adjudicación (con IVA)",
            field: "importe_adjudicacion_con_iva",
            valueType: "currency",
            color: "chart.series1",
            hideIfEmpty: true,
          },
          {
            label: "Imputado al PAI",
            field: "importe_imputado_pai",
            valueType: "currency",
            color: "chart.series5",
            hideIfEmpty: true,
          },
        ],
        hideIfEmpty: true,
      },
    ],
  },
  tipologias: {
    title: "Tipología de gasto",
    fragments: [
      {
        type: "table",
        field: "tipologias",
        columns: [
          { field: "titulo", label: "Nombre" },
          { field: "tipo", label: "Tipo" },
          { field: "ambito_territorial", label: "Ámbito de intervención", valueType: "tag", color: "chart.series7" },
          { field: "importe", label: "Importe imputado", valueType: "currency" },
          { field: "porcentaje", label: "% del contrato", valueType: "percent", bar: true },
        ],
        total: { fields: ["importe", "porcentaje"] },
        hideIfEmpty: true,
      },
    ],
  },
};