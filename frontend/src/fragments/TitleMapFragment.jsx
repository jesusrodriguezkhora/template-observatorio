import { Box } from "@mui/material";
import AsyncState from "../components/AsyncState";
import { useAsyncData } from "../hooks/useAsyncData";
import { MAP_CONFIG } from "../config/map";
import { getPointsKey, loadMapPoints } from "../map/loadPoints";
import PointsMap from "../map/PointsMap";
import TitleText from "./TitleText";

function TitleMapPoints({ fragment, entity, record }) {
  const { data, loading, error } = useAsyncData(
    `map/${entity.key}/${record.id}/${getPointsKey(fragment.points)}`,
    () => loadMapPoints(fragment.points, entity, record),
  );

  return (
    <AsyncState loading={loading} error={error}>
      {() => (data.length > 0 ? <PointsMap points={data} /> : null)}
    </AsyncState>
  );
}

function TitleMapFragment({ fragment, entity, record, lookups }) {
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: MAP_CONFIG.gap }}>
      <TitleText
        fragment={fragment}
        entity={entity}
        record={record}
        lookups={lookups}
      />
      <TitleMapPoints fragment={fragment} entity={entity} record={record} />
    </Box>
  );
}

export default TitleMapFragment;