from pydantic import BaseModel

from app.schemas.place import Place


class SearchResponse(BaseModel):
    category: str
    near: str | None
    lat: float
    lon: float
    radius_m: int
    places: list[Place]