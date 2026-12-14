import { ROLES } from "./roles";
import { CARGA_CONFIG } from "./carga";
import { USUARIOS_CONFIG } from "./usuarios";

export const HOME_PATH = "/proyectos";
export const LOGIN_PATH = "/login";
export const PASSWORD_RESET_PATH = "/recuperar-contrasena";
export const PASSWORD_RESET_CONFIRM_PATH = "/restablecer-contrasena";

export const NAV_ITEMS = Object.freeze([
  { key: "dashboard", label: "Dashboard", path: "/dashboard", enabled: false },
  { key: "convocatorias", label: "Convocatorias", path: "/convocatorias", enabled: false },
  { key: "proyectos", label: "Proyectos", path: "/proyectos", enabled: true },
  { key: "actuaciones", label: "Actuaciones", path: "/actuaciones", enabled: true },
  { key: "instrumentos", label: "Instrumentos Jurídicos", path: "/instrumentos", enabled: true },
  { key: "indicadores", label: "Indicadores", path: "/indicadores", enabled: false, roles: [ROLES.ADMINISTRACION] },
  { key: "carga", label: CARGA_CONFIG.title, path: CARGA_CONFIG.path, enabled: true, roles: CARGA_CONFIG.roles },
  { key: "usuarios", label: USUARIOS_CONFIG.title, path: USUARIOS_CONFIG.path, enabled: true, roles: USUARIOS_CONFIG.roles },
]);