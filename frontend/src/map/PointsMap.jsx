import { useMemo } from "react";
import { useNavigate } from "react-router";
import { Box } from "@mui/material";
import { useTheme } from "@mui/material/styles";
import { divIcon, latLngBounds } from "leaflet";
import { MapContainer, Marker, TileLayer, Tooltip } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import { MAP_CONFIG } from "../config/map";
import { MAX_SERIES } from "../charts/colors";
import { resolveThemeColor } from "../theme/resolveThemeColor";

const CONFIG = MAP_CONFIG;

const PIN_PATH =
  "M12 0C5.4 0 0 5.2 0 11.7 0 20.5 12 32 12 32s12-11.5 12-20.3C24 5.2 18.6 0 12 0z";

function getPinIcon(color) {
  const size = CONFIG.pinSize;
  return divIcon({
    className: "",
    iconSize: [size, (size * 4) / 3],
    iconAnchor: [size / 2, (size * 4) / 3],
    tooltipAnchor: [size / 2, -(size * 2) / 3],
    html: `<svg viewBox="0 0 24 32" width="${size}" height="${(size * 4) / 3}" style="display:block;color:${color}">
      <path d="${PIN_PATH}" fill="currentColor" stroke="white" stroke-width="1.5"/>
      <circle cx="12" cy="11.5" r="4" fill="white"/>
    </svg>`,
  });
}

function PointsMap({ points }) {
  const theme = useTheme();
  const navigate = useNavigate();

  const bounds = useMemo(
    () => latLngBounds(points.map((point) => point.position)),
    [points],
  );

  const icons = useMemo(
    () =>
      points.map((point) =>
        getPinIcon(
          resolveThemeColor(theme, `chart.series${(point.slot % MAX_SERIES) + 1}`),
        ),
      ),
    [points, theme],
  );

  return (
    <Box
      sx={{
        height: CONFIG.height,
        borderRadius: CONFIG.borderRadius,
        overflow: "hidden",
        border: 1,
        borderColor: "divider",
        isolation: "isolate",
      }}
    >
      <MapContainer
        bounds={bounds}
        boundsOptions={{
          padding: [CONFIG.fitPadding, CONFIG.fitPadding],
          maxZoom: CONFIG.fitMaxZoom,
        }}
        maxZoom={CONFIG.maxZoom}
        scrollWheelZoom={false}
        style={{ height: "100%", width: "100%" }}
      >
        <TileLayer url={CONFIG.tiles.url} attribution={CONFIG.tiles.attribution} />
        {points.map((point, index) => (
          <Marker
            key={point.key}
            position={point.position}
            icon={icons[index]}
            eventHandlers={{ click: () => navigate(point.path) }}
          >
            {point.label && <Tooltip direction="right">{point.label}</Tooltip>}
          </Marker>
        ))}
      </MapContainer>
    </Box>
  );
}

export default PointsMap;