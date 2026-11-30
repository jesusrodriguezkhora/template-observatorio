const TILE_KEY = import.meta.env.VITE_MAP_TILE_KEY ?? "";

const OSM_ATTRIBUTION =
  '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';

const TILE_PROVIDERS = {
  carto: {
    url: "https://basemaps.cartocdn.com/rastertiles/light_all/{z}/{x}/{y}{r}.png?key={key}",
    attribution: `${OSM_ATTRIBUTION}, &copy; <a href="https://carto.com/attribution/">CARTO</a>`,
    needsKey: true,
  },
  osm: {
    url: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
    attribution: OSM_ATTRIBUTION,
    needsKey: false,
  },
};

function getTiles(name, fallback) {
  const provider = TILE_PROVIDERS[name];
  if (provider.needsKey && !TILE_KEY) {
    return TILE_PROVIDERS[fallback];
  }
  return { ...provider, url: provider.url.replace("{key}", TILE_KEY) };
}

export const MAP_CONFIG = Object.freeze({
  tiles: getTiles("carto", "osm"),
  height: 320,
  borderRadius: 2,
  gap: 2,
  maxZoom: 18,
  fitMaxZoom: 16,
  fitPadding: 40,
  pinSize: 28,
});