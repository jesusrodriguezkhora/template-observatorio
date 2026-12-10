import { Box, Chip, Tooltip, Typography } from "@mui/material";
import { WIDGET_CONFIG } from "../config/widgets";
import FragmentSubtitle from "./FragmentSubtitle";
import { getIconItems } from "./iconItems";

const ICONS_CONFIG = WIDGET_CONFIG.icons;

function IconsFragment({ fragment, record, lookups }) {
  const items = getIconItems(fragment, record, lookups);

  return (
    <Box>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      {items.length === 0 ? (
        <Typography variant={WIDGET_CONFIG.textVariant}>—</Typography>
      ) : (
        <Box
          component="ul"
          sx={{
            m: 0,
            p: 0,
            listStyle: "none",
            display: "flex",
            flexWrap: "wrap",
            alignItems: "center",
            gap: ICONS_CONFIG.gap,
          }}
        >
          {items.map((item) => (
            <Box component="li" key={item.id}>
              {item.src ? (
                <Tooltip title={item.label}>
                  <Box
                    component="img"
                    src={item.src}
                    alt={item.label}
                    tabIndex={0}
                    sx={{
                      display: "block",
                      width: ICONS_CONFIG.size,
                      height: ICONS_CONFIG.size,
                      borderRadius: ICONS_CONFIG.borderRadius,
                      objectFit: "contain",
                    }}
                  />
                </Tooltip>
              ) : (
                <Chip label={item.label} size="small" />
              )}
            </Box>
          ))}
        </Box>
      )}
    </Box>
  );
}

export default IconsFragment;