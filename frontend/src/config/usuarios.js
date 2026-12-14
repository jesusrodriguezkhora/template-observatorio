import { ROLES } from "./roles";

export const USUARIOS_CONFIG = Object.freeze({
  path: "/usuarios",
  title: "Usuarios",
  roles: [ROLES.ADMINISTRACION],

  texts: {
    noApi: "La gestión de usuarios necesita el backend: configura VITE_API_URL.",
    search: "Buscar por nombre o correo",
    create: "Nuevo usuario",
    empty: "No hay usuarios.",
    noResults: "Ningún usuario coincide con la búsqueda.",
    columns: { nombre: "Nombre", email: "Correo", rol: "Rol", activo: "Estado", acciones: "Acciones" },
    active: "Activo",
    inactive: "Inactivo",
    edit: "Editar",
    activate: "Activar",
    deactivate: "Desactivar",
    delete: "Eliminar",
    createTitle: "Nuevo usuario",
    editTitle: "Editar usuario",
    fields: { nombre: "Nombre", email: "Correo", rol: "Rol", password: "Contraseña" },
    passwordHint: "Al menos 10 caracteres.",
    save: "Guardar",
    cancel: "Cancelar",
    deleteTitle: "¿Eliminar este usuario?",
    deleteMessage: (nombre) =>
      `Se eliminará a ${nombre} y no podrá volver a entrar. Esta acción no se puede deshacer.`,
  },
});