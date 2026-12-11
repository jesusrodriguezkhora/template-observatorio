export const widgets = {
  cabecera: {
    fragments: [
      {
        type: "titlemap",
        overline: "id",
        overlineLabel: "ID actuación",
        title: "nombre",
        badges: [
          { field: "estado", catalog: "estados_actuacion" },
          { field: "operacion_destacada", label: "Operación destacada" },
        ],
        points: { locations: "ubicaciones", lon: "longitud", lat: "latitud" },
      },
    ],
  },
  general: {
    title: "Información general",
    fragments: [
      {
        type: "keyvalue",
        rows: [
          { label: "Fecha de inicio", field: "fecha_inicio", valueType: "date", hideIfEmpty: true },
          { label: "Fecha de fin", field: "fecha_fin", valueType: "date", hideIfEmpty: true },
        ],
        hideIfEmpty: true,
      },
      { type: "info", subtitle: "Descripción", field: "descripcion", hideIfEmpty: true },
    ],
  },
  alertas: {
    title: "Alertas",
    badge: { field: "alertas", text: "{n} alertas", textOne: "1 alerta" },
    fragments: [{ type: "alerts", field: "alertas", hideIfEmpty: true }],
  },
  responsables: {
    title: "Responsables",
    fragments: [
      { type: "info", subtitle: "Concejalía / área técnica responsable", field: "concejalia", hideIfEmpty: true },
    ],
  },
  clasificacion: {
    title: "Clasificación",
    fragments: [
      { type: "info", subtitle: "Temas", field: "temas", valueType: "chips", catalog: "temas", hideIfEmpty: true },
      { type: "info", subtitle: "Subtemas", field: "subtemas", valueType: "chips", catalog: "subtemas", hideIfEmpty: true },
      { type: "icons", subtitle: "Objetivos estratégicos (AUE)", field: "aue", catalog: "aue", hideIfEmpty: true },
    ],
  },
  presupuesto: {
    title: "Presupuesto",
    fragments: [
      {
        type: "stats",
        items: [
          {
            label: "Coste total de la operación",
            field: "coste_total",
            valueType: "currency",
            description: "Suma de las adjudicaciones con IVA de sus instrumentos",
            color: "chart.series1",
          },
        ],
      },
      {
        type: "keyvalue",
        subtitle: "Solicitado",
        rows: [
          { label: "Presupuesto", field: "presupuesto_solicitado", valueType: "currency" },
          { label: "FEDER", field: "feder_solicitado", valueType: "currency" },
        ],
      },
      {
        type: "keyvalue",
        subtitle: "Concedido",
        rows: [
          { label: "Gasto concedido", field: "presupuesto_concedido", valueType: "currency", color: "primary.main" },
          { label: "FEDER concedido", field: "feder_concedido", valueType: "currency" },
        ],
      },
      {
        type: "keyvalue",
        subtitle: "Ejecución y aportación",
        rows: [
          { label: "Ejecutado", field: "ejecutado", valueType: "currency", color: "success.main" },
          { label: "Importe adjudicado", field: "importe_adjudicacion_pai", valueType: "currency", hideIfEmpty: true },
          { label: "Aportación municipal", field: "aportacion_municipal", valueType: "currency", hideIfEmpty: true },
        ],
      },
      {
        type: "chart",
        chart: "bar",
        subtitle: "¿Quién financia el coste total?",
        total: "coste_total",
        valueType: "currency",
        showValues: "percent",
        remainderLabel: "Ayuntamiento",
        parts: [
          { label: "FEDER", field: "feder_concedido" },
          { label: "Otras fuentes", field: "importe_otras_fuentes" },
        ],
        hideIfEmpty: true,
      },
      {
        type: "keyvalue",
        rows: [
          { label: "IVA financiable", field: "iva_financiable", valueType: "boolean" },
          { label: "Costes indirectos", field: "porcentaje_costes_indirectos", valueType: "percent" },
          { label: "Genera ingresos netos", field: "genera_ingresos", hideIfEmpty: true },
        ],
      },
      {
        type: "table",
        subtitle: "Otras fuentes de financiación",
        field: "otras_fuentes_detalle",
        columns: [
          { field: "nombre", label: "Fuente" },
          { field: "financiacion", label: "Importe", valueType: "currency" },
        ],
        total: { fields: ["financiacion"] },
        hideIfEmpty: true,
      },
    ],
  },
  tipologias: {
    title: "Tipología de gasto",
    badge: {
      field: "agrupaciones_pai",
      text: "Agrupa {n} actuaciones del PAI",
      textOne: "Agrupa 1 actuación del PAI",
    },
    fragments: [
      {
        type: "table",
        field: "tipologias",
        columns: [
          { field: "id_dato", label: "PAI", valueType: "tag", color: "chart.series5" },
          { field: "titulo", label: "Actuación" },
          { field: "tipo", label: "Tipo y subtipo de acción" },
          { field: "ambito_territorial", label: "Ámbito de intervención" },
          { field: "importe", label: "Importe", valueType: "currency" },
          { field: "porcentaje", label: "%", valueType: "percent", bar: true },
        ],
        total: { fields: ["importe", "porcentaje"] },
        hideIfEmpty: true,
      },
    ],
  },
  dnsh: {
    title: "DNSH y Climate Proofing",
    fragments: [
      {
        type: "checklist",
        subtitle: "DNSH",
        field: "dnsh",
        title: "subtipo",
        selected: "objetivos",
        catalog: "objetivos_dnsh",
        groupLabel: "titulo",
        details: { catalog: "documentos_dnsh", parent: "id_objetivo" },
        hideIfEmpty: true,
      },
      {
        type: "keyvalue",
        subtitle: "Climate Proofing",
        rows: [
          { label: "Infraestructura con vida útil de más de 5 años", field: "climate_proofing.vida_util", valueType: "boolean", hideIfEmpty: true },
          { label: "Evaluación realizada", field: "climate_proofing.evaluacion", valueType: "boolean", hideIfEmpty: true },
          { label: "Documento firmado", field: "climate_proofing.firmado", valueType: "boolean", hideIfEmpty: true },
          { label: "Documento justificativo", field: "climate_proofing.documento", hideIfEmpty: true },
        ],
        hideIfEmpty: true,
      },
    ],
  },
  indicadores: {
    title: "Indicadores FEDER",
    fragments: [
      {
        type: "table",
        field: "indicadores",
        columns: [
          { field: "codigo", label: "Código" },
          { field: "descripcion", label: "Indicador" },
          {
            field: "tipo",
            label: "Tipo",
            valueType: "tag",
            colors: { "Realización": "chart.series1", "Resultado": "chart.series5" },
          },
          { field: "meta", label: "Meta", valueType: "number" },
          { field: "unidad", label: "Unidad" },
          {
            field: "real",
            label: "Estado real",
            valueType: "progress",
            target: "meta",
            unit: "unidad",
            emptyText: "Sin medición",
          },
        ],
        hideIfEmpty: true,
      },
    ],
  },
};