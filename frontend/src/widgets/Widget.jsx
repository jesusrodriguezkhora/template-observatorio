import { useId } from "react";
import { Chip, Paper, Stack, Typography } from "@mui/material";
import { useAuth } from "../auth/AuthContext";
import { WIDGET_CONFIG } from "../config/widgets";
import { getFragmentType } from "../fragments";
import { getVisibleFragments } from "./visibility";
import { getWidgetBadgeText } from "./widgetBadge";

function Widget({ widget, entity, record, lookups, grow = false }) {
  const { canAccess } = useAuth();
  const titleId = useId();
  const visibleFragments = getVisibleFragments(widget, record, canAccess);
  const badgeText = getWidgetBadgeText(widget.badge, record);

  if (visibleFragments.length === 0) {
    return null;
  }

  return (
    <Paper
      component={widget.title ? "section" : "div"}
      variant="outlined"
      aria-labelledby={widget.title ? titleId : undefined}
      sx={{
        borderRadius: WIDGET_CONFIG.borderRadius,
        p: WIDGET_CONFIG.padding,
        flexGrow: grow ? 1 : 0,
        container: "widget / inline-size",
        display: "flex",
        flexDirection: "column",
      }}
    >
      {(widget.title || badgeText) && (
        <Stack
          direction="row"
          spacing={1}
          useFlexGap
          sx={{
            mb: WIDGET_CONFIG.titleGap,
            flexWrap: "wrap",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          {widget.title && (
            <Typography
              id={titleId}
              component="h2"
              variant="subtitle1"
              sx={{ fontWeight: 600 }}
            >
              {widget.title}
            </Typography>
          )}
          {badgeText && (
            <Chip
              label={badgeText}
              size="small"
              color={WIDGET_CONFIG.badge.color}
              variant={WIDGET_CONFIG.badge.variant}
            />
          )}
        </Stack>
      )}
      <Stack spacing={WIDGET_CONFIG.fragmentGap} sx={{ flexGrow: 1 }}>
        {visibleFragments.map(({ fragment, key }) => {
          const { Fragment } = getFragmentType(fragment.type);
          return (
            <Fragment
              key={key}
              fragment={fragment}
              entity={entity}
              record={record}
              lookups={lookups}
            />
          );
        })}
      </Stack>
    </Paper>
  );
}

export default Widget;