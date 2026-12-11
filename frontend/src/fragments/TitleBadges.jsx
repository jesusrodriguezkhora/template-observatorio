import { Chip, Stack } from "@mui/material";
import ColumnValue from "../columns/ColumnValue";
import { getFieldValue } from "../columns/helpers";
import { CHIPS_CONFIG } from "../config/chips";
import { badgeValueDefs, getVisibleBadges } from "./titleBadges";

function TitleBadges({ badges, entity, record, lookups }) {
  const visible = getVisibleBadges(badges, record);
  if (visible.length === 0) {
    return null;
  }

  return (
    <Stack
      direction="row"
      spacing={CHIPS_CONFIG.gap}
      useFlexGap
      sx={{ mt: 1, flexWrap: "wrap", alignItems: "center" }}
    >
      {visible.map((badge) =>
        badge.catalog ? (
          <ColumnValue
            key={badge.field}
            def={badgeValueDefs([badge])[0]}
            row={record}
            entity={entity}
            lookups={lookups}
          />
        ) : (
          <Chip
            key={badge.field}
            size={CHIPS_CONFIG.size}
            label={badge.label ?? String(getFieldValue(record, badge.field))}
            sx={{
              bgcolor: CHIPS_CONFIG.defaultBackground,
              color: CHIPS_CONFIG.defaultText,
              fontWeight: CHIPS_CONFIG.fontWeight,
            }}
          />
        ),
      )}
    </Stack>
  );
}

export default TitleBadges;