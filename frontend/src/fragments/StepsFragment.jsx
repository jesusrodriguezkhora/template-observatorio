import { Box, Stack, Typography } from "@mui/material";
import Check from "@mui/icons-material/Check";
import { WIDGET_CONFIG } from "../config/widgets";
import FragmentSubtitle from "./FragmentSubtitle";
import { getSteps } from "./steps";

const STEPS_CONFIG = WIDGET_CONFIG.steps;
const SIZE = STEPS_CONFIG.markerSize;

function StepMarker({ done }) {
  return (
    <Box
      sx={{
        width: SIZE,
        height: SIZE,
        flexShrink: 0,
        borderRadius: "50%",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        bgcolor: done ? `${STEPS_CONFIG.color}.main` : "background.paper",
        color: "common.white",
        border: done ? 0 : 2,
        borderColor: "divider",
      }}
    >
      {done && <Check sx={{ fontSize: SIZE * 0.6 }} />}
    </Box>
  );
}

function StepsFragment({ fragment, record }) {
  const steps = getSteps(fragment, record);

  return (
    <Box>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      <Box component="ol" sx={{ m: 0, p: 0, listStyle: "none" }}>
        {steps.map((step, index) => {
          const next = steps[index + 1];
          return (
            <Stack key={step.key} component="li" direction="row" spacing={1.5}>
              <Stack sx={{ alignItems: "center" }}>
                <StepMarker done={step.done} />
                {next && (
                  <Box
                    aria-hidden
                    sx={{
                      flexGrow: 1,
                      width: 2,
                      minHeight: STEPS_CONFIG.gap,
                      bgcolor:
                        step.done && next.done ? `${STEPS_CONFIG.color}.main` : "divider",
                    }}
                  />
                )}
              </Stack>
              <Box sx={{ pb: next ? 1.5 : 0, minWidth: 0 }}>
                <Typography
                  variant={WIDGET_CONFIG.textVariant}
                  sx={{
                    fontWeight: 600,
                    lineHeight: `${SIZE}px`,
                    color: step.done ? "text.primary" : "text.disabled",
                  }}
                >
                  {step.label}
                </Typography>
                <Typography
                  variant="body2"
                  sx={{ color: step.done ? `${STEPS_CONFIG.color}.dark` : "text.disabled" }}
                >
                  {step.done ? step.date : STEPS_CONFIG.pendingLabel}
                </Typography>
              </Box>
            </Stack>
          );
        })}
      </Box>
    </Box>
  );
}

export default StepsFragment;