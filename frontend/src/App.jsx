import { Routes, Route, Navigate } from "react-router";
import { MUNICIPALITY } from "./config/municipality";
import {
  HOME_PATH,
  LOGIN_PATH,
  PASSWORD_RESET_PATH,
  PASSWORD_RESET_CONFIRM_PATH,
} from "./config/navigation";
import { getAllEntities } from "./entities/registry";
import AppLayout from "./layout/AppLayout";
import RequireAuth from "./auth/RequireAuth";
import GuestOnly from "./auth/GuestOnly";
import LoginPage from "./login/LoginPage";
import PasswordResetPage from "./login/PasswordResetPage";
import EntityBrowser from "./components/entity/EntityBrowser";
import EntityDetail from "./components/entity/EntityDetail";
import PasswordResetConfirmPage from "./login/PasswordResetConfirmPage";
import RequireRole from "./auth/RequireRole";
import CargaPage from "./carga/CargaPage";
import { CARGA_CONFIG } from "./config/carga";
import UsuariosPage from "./usuarios/UsuariosPage";
import { USUARIOS_CONFIG } from "./config/usuarios";

const allEntities = getAllEntities();
const browsableEntities = allEntities.filter((entity) => entity.browser);

function App() {
  return (
    <>
      <title>{`${MUNICIPALITY.observatoryTitle} · ${MUNICIPALITY.shortName}`}</title>
      <Routes>
        <Route element={<GuestOnly />}>
          <Route path={LOGIN_PATH} element={<LoginPage />} />
          <Route path={PASSWORD_RESET_PATH} element={<PasswordResetPage />} />
          <Route path={PASSWORD_RESET_CONFIRM_PATH} element={<PasswordResetConfirmPage />} />
        </Route>
        <Route element={<RequireAuth />}>
          <Route element={<AppLayout />}>
            <Route index element={<Navigate to={HOME_PATH} replace />} />
            {browsableEntities.map((entity) => (
              <Route
                key={entity.key}
                path={entity.key}
                element={
                  <EntityBrowser key={entity.key} entityKey={entity.key} />
                }
              />
            ))}
            {allEntities.map((entity) => (
              <Route
                key={`${entity.key}-detail`}
                path={`${entity.key}/:id`}
                element={
                  <EntityDetail key={entity.key} entityKey={entity.key} />
                }
              />
            ))}
            <Route
              path={CARGA_CONFIG.path}
              element={
                <RequireRole
                  roles={CARGA_CONFIG.roles}
                  fallback={<Navigate to={HOME_PATH} replace />}
                >
                  <CargaPage />
                </RequireRole>
              }
            />
            <Route
              path={USUARIOS_CONFIG.path}
              element={
                <RequireRole
                  roles={USUARIOS_CONFIG.roles}
                  fallback={<Navigate to={HOME_PATH} replace />}
                >
                  <UsuariosPage />
                </RequireRole>
              }
            />
            <Route path="*" element={<h1>Página no encontrada</h1>} />
          </Route>
        </Route>
      </Routes>
    </>
  );
}

export default App;