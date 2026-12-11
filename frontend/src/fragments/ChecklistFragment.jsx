import { Box, Chip, Stack, Typography } from "@mui/material";
import { alpha } from "@mui/material/styles";
import DescriptionOutlined from "@mui/icons-material/DescriptionOutlined";
import { CHIPS_CONFIG } from "../config/chips";
import { WIDGET_CONFIG } from "../config/widgets";
import FragmentSubtitle from "./FragmentSubtitle";
import { getChecklistCards } from "./checklist";

const CHECKLIST_CONFIG = WIDGET_CONFIG.checklist;

function OptionChip({ option }) {
  return (
    <Chip
      size={CHIPS_CONFIG.size}
      label={option.label}
      sx={(theme) =>
        option.selected
          ? {
              bgcolor: alpha(theme.palette[CHECKLIST_CONFIG.color].main, 0.15),
              color: `${CHECKLIST_CONFIG.color}.dark`,
              fontWeight: 600,
            }
          : {
              bgcolor: "action.hover",
              color: "text.disabled",
              fontWeight: CHIPS_CONFIG.fontWeight,
            }
      }
    />
  );
}

function ChecklistCard({ card }) {
  return (
    <Box
      sx={{
        border: 1,
        borderColor: "divider",
        borderRadius: CHECKLIST_CONFIG.borderRadius,
        p: 2,
      }}
    >
      <Typography
        variant="subtitle2"
        sx={{ fontWeight: 600, color: `${CHECKLIST_CONFIG.color}.dark`, mb: 1 }}
      >
        {card.title}
      </Typography>
      <Stack direction="row" spacing={CHIPS_CONFIG.gap} useFlexGap sx={{ flexWrap: "wrap" }}>
        {card.options.map((option) => (
          <OptionChip key={option.id} option={option} />
        ))}
      </Stack>
      {card.groups.map((group) => (
        <Box
          key={group.id}
          sx={{ mt: 2, pt: 1.5, borderTop: 1, borderColor: "divider" }}
        >
          <Typography variant="caption" component="p" sx={{ color: "text.secondary", fontWeight: 600 }}>
            {group.label}
          </Typography>
          <Box component="ul" sx={{ m: 0, p: 0, listStyle: "none" }}>
            {group.details.map((detail) => (
              <Stack
                key={detail.id}
                component="li"
                direction="row"
                spacing={1}
                sx={{ alignItems: "center", mt: 0.75 }}
              >
                <DescriptionOutlined fontSize="small" sx={{ color: "text.secondary" }} />
                <Typography variant="body2" sx={{ fontWeight: 500 }}>
                  {detail.text}
                </Typography>
              </Stack>
            ))}
          </Box>
        </Box>
      ))}
    </Box>
  );
}

function ChecklistFragment({ fragment, record, lookups }) {
  const cards = getChecklistCards(fragment, record, lookups);

  return (
    <Box>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      {cards.length === 0 ? (
        <Typography variant={WIDGET_CONFIG.textVariant}>—</Typography>
      ) : (
        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: `repeat(auto-fit, minmax(min(100%, ${CHECKLIST_CONFIG.minCardWidth}px), 1fr))`,
            gap: 2,
          }}
        >
          {cards.map((card) => (
            <ChecklistCard key={card.key} card={card} />
          ))}
        </Box>
      )}
    </Box>
  );
}

export default ChecklistFragment;