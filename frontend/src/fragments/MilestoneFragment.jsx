import { Box, Chip, Stack, Typography } from "@mui/material";
import { alpha } from "@mui/material/styles";
import CalendarMonthOutlined from "@mui/icons-material/CalendarMonthOutlined";
import { formatDate } from "../columns/formatters";
import { WIDGET_CONFIG } from "../config/widgets";
import FragmentSubtitle from "./FragmentSubtitle";
import { getDaysLeftLabel, getNextMilestone } from "./milestone";

const MILESTONE_CONFIG = WIDGET_CONFIG.milestone;

function MilestoneFragment({ fragment, record }) {
  const milestone = getNextMilestone(fragment, record);

  return (
    <Box>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      {milestone === null ? (
        <Typography variant={WIDGET_CONFIG.textVariant}>—</Typography>
      ) : (
        <Stack
          direction="row"
          spacing={2}
          sx={{
            p: MILESTONE_CONFIG.padding,
            borderRadius: MILESTONE_CONFIG.borderRadius,
            bgcolor: (theme) =>
              alpha(theme.palette.primary.main, MILESTONE_CONFIG.backgroundAlpha),
          }}
        >
          <Box
            sx={{
              flexShrink: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              width: 40,
              height: 40,
              borderRadius: 2,
              bgcolor: "background.paper",
              color: "primary.main",
            }}
          >
            <CalendarMonthOutlined fontSize="small" />
          </Box>
          <Box sx={{ minWidth: 0, flexGrow: 1 }}>
            <Stack
              direction="row"
              spacing={1}
              useFlexGap
              sx={{ flexWrap: "wrap", alignItems: "center" }}
            >
              <Typography
                variant="subtitle1"
                sx={{ fontWeight: 600, color: "primary.main" }}
              >
                {formatDate(milestone.date, { format: MILESTONE_CONFIG.dateFormat })}
              </Typography>
              <Chip
                label={getDaysLeftLabel(milestone.daysLeft)}
                color={MILESTONE_CONFIG.chipColor}
                size="small"
              />
            </Stack>
            {milestone.title && (
              <Typography variant={WIDGET_CONFIG.textVariant} sx={{ fontWeight: 500 }}>
                {milestone.title}
              </Typography>
            )}
            {milestone.text && (
              <Typography
                variant="body2"
                sx={{ color: "text.secondary", whiteSpace: "pre-line" }}
              >
                {milestone.text}
              </Typography>
            )}
          </Box>
        </Stack>
      )}
    </Box>
  );
}

export default MilestoneFragment;