import { useState } from "react";
import { Box } from "@mui/material";
import { WIDGET_CONFIG } from "../config/widgets";
import { resolveSlot } from "./slots";
import TitleText from "./TitleText";

const TITLE_CONFIG = WIDGET_CONFIG.title;

function TitleFragment({ fragment, entity, record, lookups }) {
  const [failedImage, setFailedImage] = useState(null);

  const title = resolveSlot(fragment.title, record);
  const image = resolveSlot(fragment.image, record);

  const imageUrl = image ? record[image.field] : null;
  const showImage = imageUrl && imageUrl !== failedImage;
  const altText = title ? String(record[title.field]) : "";

  return (
    <Box
      sx={{
        display: "flex",
        flexDirection: { xs: "column", sm: "row" },
        alignItems: { xs: "stretch", sm: "center" },
        gap: 3,
      }}
    >
      {showImage && (
        <Box
          component="img"
          src={imageUrl}
          alt={altText}
          onError={() => setFailedImage(imageUrl)}
          sx={{
            width: { xs: "100%", sm: TITLE_CONFIG.imageWidth },
            flexShrink: 0,
            aspectRatio: TITLE_CONFIG.imageAspectRatio,
            objectFit: "cover",
            borderRadius: TITLE_CONFIG.imageBorderRadius,
            display: "block",
          }}
        />
      )}
      <TitleText
        fragment={fragment}
        entity={entity}
        record={record}
        lookups={lookups}
      />
    </Box>
  );
}

export default TitleFragment;