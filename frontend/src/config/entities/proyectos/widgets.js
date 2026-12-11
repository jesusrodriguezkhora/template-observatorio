export const widgets = {
  cabecera: {
    fragments: [
      {
        type: "titlemap",
        overline: "id",
        overlineLabel: "ID proyecto",
        title: ["nombre_corto", "nombre"],
        subtitle: "programa",
        points: { entity: "actuaciones", locations: "ubicaciones", lon: "longitud", lat: "latitud" },
      },
    ],
  },
  responsable: {
    title: "Responsable y coordinación",
    fragments: [
      { type: "info", subtitle: "Área coordinadora", field: "area_coordinadora" },
    ],
  },
  informacion: {
    title: "Información general",
    fragments: [
      { type: "info", subtitle: "Programa / plan", field: "programa" },
      { type: "info", subtitle: "Descripción", field: "descripcion" },
      { type: "list", subtitle: "Objetivos", field: "objetivos", badge: "orden", text: "descripcion", hideIfEmpty: true },
      { type: "info", subtitle: "Temas", field: "temas", valueType: "chips", catalog: "temas", hideIfEmpty: true },
      { type: "info", subtitle: "Subtemas", field: "subtemas", valueType: "chips", catalog: "subtemas", hideIfEmpty: true },
    ],
  },
  aue: {
    title: "Objetivos estratégicos (AUE)",
    fragments: [
      { type: "icons", field: "aue", catalog: "aue", hideIfEmpty: true },
    ],
  },
  presupuesto: {
    fragments: [
      {
        type: "stats",
        layout: "column",
        items: [
          {
            label: "Presupuesto concedido",
            field: "presupuesto_concedido",
            valueType: "currency",
            compact: true,
            description: "Importe de la resolución de concesión",
            color: "chart.series1",
          },
          {
            label: "Ejecución (gasto pagado)",
            field: "porcentaje_ejecucion",
            valueType: "percent",
            description: "Sobre el presupuesto concedido",
            color: "chart.series3",
          },
        ],
      },
    ],
  },
  fechas: {
    title: "Fechas y resolución",
    fragments: [
      {
        type: "keyvalue",
        rows: [
          { label: "Fecha de inicio", field: "fecha_inicio", valueType: "date" },
          { label: "Fecha de fin", field: "fecha_fin", valueType: "date" },
          { label: "Fecha de resolución", field: "fecha_resolucion", valueType: "date", hideIfEmpty: true },
          {
            label: "Resolución de concesión",
            field: "enlace_resolucion",
            valueType: "url",
            linkText: "Ver resolución",
            color: "primary.main",
            hideIfEmpty: true,
          },
        ],
      },
    ],
  },
  avance: {
    title: "Avance del plan",
    fragments: [
      {
        type: "chart",
        chart: "bar",
        subtitle: "Nº de actuaciones por estado",
        valueType: "number",
        showValues: "value",
        parts: {
          entity: "actuaciones",
          groupBy: "estado",
          catalog: "estados_actuacion",
          color: "color",
        },
      },
    ],
  },
  financiacion: {
    title: "Financiación",
    fragments: [
      {
        type: "keyvalue",
        rows: [
          { label: "Convocatoria", field: "convocatoria" },
          { label: "% Cofinanciación", field: "porcentaje_cofinanciacion", valueType: "percent" },
        ],
      },
      {
        type: "keyvalue",
        rows: [
          { label: "Presupuesto solicitado", field: "presupuesto_solicitado", valueType: "currency" },
          { label: "Presupuesto concedido", field: "presupuesto_concedido", valueType: "currency", color: "primary.main" },
          { label: "FEDER concedido", field: "feder_concedido", valueType: "currency" },
          { label: "Ejecutado (pagado)", field: "presupuesto_ejecutado", valueType: "currency", color: "success.main" },
          { label: "IVA financiable", field: "iva_financiable", valueType: "boolean" },
          { label: "Pendiente de justificar", field: "pendiente_justificar", valueType: "currency", color: "error.main", hideIfEmpty: true },
        ],
      },
      {
        type: "chart",
        chart: "goal",
        subtitle: "Del concedido al justificado",
        valueType: "currency",
        compact: true,
        target: "presupuesto_concedido",
        bars: [
          { label: "Concedido", field: "presupuesto_concedido" },
          { label: "Adjudicado (formalizado)", field: "presupuesto_adjudicado" },
          { label: "Ejecutado (pagado)", field: "presupuesto_ejecutado" },
        ],
      },
      {
        type: "chart",
        chart: "bar",
        subtitle: "Reparto del concedido por actuación",
        total: "presupuesto_concedido",
        valueType: "currency",
        showValues: "percent",
        remainderLabel: "Sin asignar",
        parts: { entity: "actuaciones", value: "presupuesto_concedido" },
      },
      {
        type: "chart",
        chart: "donut",
        subtitle: "Ejecución por actuación",
        hideIfField: "tipologias",
        total: "presupuesto_concedido",
        valueType: "currency",
        remainderLabel: "Pendiente de ejecutar",
        parts: { entity: "actuaciones", value: "ejecutado" },
        center: {
          field: "porcentaje_ejecucion",
          valueType: "percent",
          caption: "Ejecutado",
        },
      },
    ],
  },
  reparto: {
    title: "Reparto por tipo",
    fragments: [
      {
        type: "chart",
        chart: "donut",
        subtitle: "Reparto por tipo",
        total: "presupuesto_solicitado",
        valueType: "currency",
        centerCaption: "Solicitado",
        remainderLabel: "Sin tipología",
        parts: { field: "tipologias", value: "importe", label: ["id_dato", "titulo"] },
        hideIfEmpty: true,
      },
    ],
  },
  hitos: {
    title: "Próximo hito",
    fragments: [
      {
        type: "milestone",
        field: "hitos",
        date: "fecha_fin",
        title: "titulo",
        text: "descripcion",
        hideIfEmpty: true,
      },
    ],
  },
  documentos: {
    title: "Documentos y enlaces",
    fragments: [
      { type: "list", field: "documentos", text: "titulo", link: "enlace", hideIfEmpty: true },
    ],
  },
  cronograma: {
    title: "Cronograma de actuaciones",
    fragments: [
      {
        type: "timeline",
        subtitle: "Actuaciones",
        showToday: true,
        rows: {
          entity: "actuaciones",
          start: "fecha_inicio",
          end: "fecha_fin",
        },
      },
    ],
  },
};