from pydantic import BaseModel


class Location(BaseModel):
    label: str
    lat: float
    lon: float

