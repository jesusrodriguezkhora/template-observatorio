from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict


def cents_to_euros(value: int | None) -> float | None:
    return None if value is None else value / 100


def objects_to_ids(values: list[Any]) -> list[str]:
    return [value.id for value in values]


Euros = Annotated[float | None, BeforeValidator(cents_to_euros)]

# Lista de objetos de catálogo (temas, AUE…) devuelta como lista de ids.
Ids = Annotated[list[str], BeforeValidator(objects_to_ids)]


class ApiModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)