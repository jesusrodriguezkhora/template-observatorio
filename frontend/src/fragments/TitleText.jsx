import { Box, Typography } from "@mui/material";
import { WIDGET_CONFIG } from "../config/widgets";
import ColumnValue from "../columns/ColumnValue";
import { resolveSlot } from "./slots";
import TitleBadges from "./TitleBadges";

const TITLE_CONFIG = WIDGET_CONFIG.title;

function TitleText({ fragment, entity, record, lookups }) {
  const title = resolveSlot(fragment.title, record);
  const overline = resolveSlot(fragment.overline, record);
  const subtitle = resolveSlot(fragment.subtitle, record);

  return (
    <Box sx={{ minWidth: 0 }}>
      {overline && (
        <Typography
          variant="overline"
          component="p"
          sx={{
            color: TITLE_CONFIG.overlineColor,
            fontWeight: 600,
            lineHeight: 1.6,
          }}
        >
          {fragment.overlineLabel && `${fragment.overlineLabel} · `}
          <ColumnValue
            def={overline}
            row={record}
            entity={entity}
            lookups={lookups}
          />
        </Typography>
      )}
      {title && (
        <Typography
          component="p"
          variant={TITLE_CONFIG.titleVariant}
          sx={{
            color: TITLE_CONFIG.titleColor,
            fontWeight: 600,
            lineHeight: 1.2,
          }}
        >
          <ColumnValue
            def={title}
            row={record}
            entity={entity}
            lookups={lookups}
          />
        </Typography>
      )}
      <TitleBadges
        badges={fragment.badges}
        entity={entity}
        record={record}
        lookups={lookups}
      />
      {subtitle && (
        <Typography
          variant="body2"
          component="p"
          sx={{ mt: 1, color: "text.secondary" }}
        >
          <ColumnValue
            def={subtitle}
            row={record}
            entity={entity}
            lookups={lookups}
          />
        </Typography>
      )}
    </Box>
  );
}

export default TitleText;