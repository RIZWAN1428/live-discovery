from pydantic import BaseModel

from app.schemas.place import Place


class SearchResponse(BaseModel):
    category: str
    radius_m: int
    places: list[Place]