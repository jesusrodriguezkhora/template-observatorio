export const columns = [
  { field: "id", label: "ID", searchable: true },
  { field: "nombre", label: "Nombre de la actuación", type: "link", searchable: true },
  { field: "id_proyecto", label: "Proyecto", type: "ref", entity: "proyectos", searchable: true },
];