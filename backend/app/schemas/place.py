from pydantic import BaseModel, ConfigDict


class Place(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)
    id: str
    name: str
    category: str
    lat: float
    lon: float
    distance_m: int
    phone: str | None = None
    opening_hours: str | None = None
    address: str | None = None