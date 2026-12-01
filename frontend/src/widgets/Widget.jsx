import { useId } from "react";
import { Paper, Stack, Typography } from "@mui/material";
import { useAuth } from "../auth/AuthContext";
import { WIDGET_CONFIG } from "../config/widgets";
import { getFragmentType } from "../fragments";
import { getVisibleFragments } from "./visibility";

function Widget({ widget, entity, record, lookups, grow = false }) {
  const { canAccess } = useAuth();
  const titleId = useId();
  const visibleFragments = getVisibleFragments(widget, record, canAccess);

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
      {widget.title && (
        <Typography
          id={titleId}
          component="h2"
          variant="subtitle1"
          sx={{ fontWeight: 600, mb: WIDGET_CONFIG.titleGap }}
        >
          {widget.title}
        </Typography>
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