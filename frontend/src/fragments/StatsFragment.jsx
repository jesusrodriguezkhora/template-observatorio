import { Box, Typography } from "@mui/material";
import { useTheme } from "@mui/material/styles";
import { WIDGET_CONFIG } from "../config/widgets";
import ColumnValue from "../columns/ColumnValue";
import { resolveThemeColor } from "../theme/resolveThemeColor";
import FragmentSubtitle from "./FragmentSubtitle";
import { toValueDef } from "./helpers";
import { getGridSx, getItemSx, getVisibleStats } from "./statsLayout";

const STATS_CONFIG = WIDGET_CONFIG.stats;

function StatBox({ item, entity, record, lookups, sx, valueScale }) {
  const theme = useTheme();
  const color = resolveThemeColor(theme, item.color ?? STATS_CONFIG.color);

  const value = item.field ? (
    <ColumnValue
      def={toValueDef(item)}
      row={record}
      entity={entity}
      lookups={lookups}
    />
  ) : (
    item.text
  );

  return (
    <Box
      sx={{
        p: STATS_CONFIG.padding,
        borderRadius: STATS_CONFIG.borderRadius,
        bgcolor: `color-mix(in srgb, ${color} ${STATS_CONFIG.backgroundTint}, transparent)`,
        minWidth: 0,
        container: "stat / inline-size",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        ...sx,
      }}
    >
      {item.label && (
        <Typography variant="body2" sx={{ color, fontWeight: 600 }}>
          {item.label}
        </Typography>
      )}
      <Typography
        component="p"
        sx={{
          color,
          fontWeight: 700,
          lineHeight: 1.2,
          fontSize: `clamp(${STATS_CONFIG.valueMinSize}, ${valueScale}cqi, ${STATS_CONFIG.valueMaxSize})`,
          overflowWrap: "break-word",
        }}
      >
        {value}
      </Typography>
      {item.description && (
        <Typography variant="body2" sx={{ mt: 0.5, color: "text.secondary" }}>
          {item.description}
        </Typography>
      )}
    </Box>
  );
}

function StatsFragment({ fragment, entity, record, lookups }) {
  const items = getVisibleStats(fragment, record);

  return (
    <Box sx={{ flexGrow: 1, display: "flex", flexDirection: "column" }}>
      {fragment.subtitle && (
        <FragmentSubtitle>{fragment.subtitle}</FragmentSubtitle>
      )}
      <Box sx={getGridSx({ ...fragment, items })}>
        {items.map((item, index) => (
          <StatBox
            key={`stat-${index}`}
            item={item}
            entity={entity}
            record={record}
            lookups={lookups}
            sx={getItemSx(fragment, item)}
            valueScale={fragment.valueScale ?? STATS_CONFIG.valueScale}
          />
        ))}
      </Box>
    </Box>
  );
}

export default StatsFragment;