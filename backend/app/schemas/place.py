from pydantic import BaseModel


class Place(BaseModel):
    id: str
    name: str
    category: str
    lat: float
    lon: float
    distance_m: int
    phone: str | None = None
    opening_hours: str | None = None
    address: str | None = None