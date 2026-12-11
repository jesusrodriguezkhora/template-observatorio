import { Alert, AlertTitle, Box, Stack, Typography } from "@mui/material";
import EuroOutlined from "@mui/icons-material/EuroOutlined";
import ScheduleOutlined from "@mui/icons-material/ScheduleOutlined";
import { WIDGET_CONFIG } from "../config/widgets";
import FragmentSubtitle from "./FragmentSubtitle";
import { getAlerts } from "./alerts";

// Icono según el tipo de alerta; los demás tipos, el de MUI por nivel.
const KIND_ICONS = {
  importe: <EuroOutlined fontSize="inherit" />,
  temporal: <ScheduleOutlined fontSize="inherit" />,
};

function AlertsFragment({ fragment, record }) {
  const alerts = getAlerts(fragment, record);

  return (
    <Box>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      {alerts.length === 0 ? (
        <Typography variant={WIDGET_CONFIG.textVariant}>—</Typography>
      ) : (
        <Stack spacing={1}>
          {alerts.map((alert) => (
            <Alert
              key={alert.key}
              severity={alert.severity}
              icon={KIND_ICONS[alert.kind]}
              sx={{ borderRadius: WIDGET_CONFIG.alerts.borderRadius }}
            >
              <AlertTitle sx={{ fontWeight: 600, mb: 0.25 }}>{alert.title}</AlertTitle>
              {alert.text}
            </Alert>
          ))}
        </Stack>
      )}
    </Box>
  );
}

export default AlertsFragment;