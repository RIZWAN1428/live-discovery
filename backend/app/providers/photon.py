from app.core.config import settings
from app.core.http_client import request_json
from app.schemas.location import Location

LABEL_FIELDS = ("name", "district", "city", "state", "country")

async def find_locations(
    text: str, limit: int = 5, lat: float | None = None, lon: float | None = None
) -> list[Location]:
    params = {"q": text, "limit": limit, "lang": "en"}
    if lat is not None and lon is not None:
        params |= {"lat": lat, "lon": lon}
    data = await request_json("GET", f"{settings.photon_url}/api", params=params)
    return [_to_location(feature) for feature in data.get("features", [])]

def _to_location(feature: dict) -> Location:
    lon, lat = feature["geometry"]["coordinates"]
    properties = feature["properties"]
    parts = [properties[field] for field in LABEL_FIELDS if properties.get(field)]
    label = ", ".join(dict.fromkeys(parts))
    return Location(label=label, lat=lat, lon=lon)

