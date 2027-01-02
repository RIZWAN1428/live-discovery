from app.core.config import settings
from app.core.errors import SourceUnavailable
from app.core.http_client import request_json
from app.schemas.place import Place
from app.schemas.location import Location

MAX_PLACES = 50

async def find_places(
    category: str, geoapify_category: str, lat: float, lon: float, radius_m: int
) -> list[Place]:
    if not settings.geoapify_api_key:
        raise SourceUnavailable("Geoapify key is not set")
    params = {
        "categories": geoapify_category,
        "conditions": "named",
        "filter": f"circle:{lon},{lat},{radius_m}",
        "bias": f"proximity:{lon},{lat}",
        "limit": MAX_PLACES,
        "apiKey": settings.geoapify_api_key,
    }
    data = await request_json("GET", settings.geoapify_url, params=params)
    return [_to_place(feature["properties"], category) for feature in data["features"]]


def _to_place(properties: dict, category: str) -> Place:
    return Place(
        id=properties["place_id"],
        name=properties["name"],
        category=category,
        lat=properties["lat"],
        lon=properties["lon"],
        distance_m=properties["distance"],
        phone=properties.get("contact", {}).get("phone"),
        opening_hours=properties.get("opening_hours"),
        address=properties.get("address_line2"),
    )

async def find_locations(
    text: str, limit: int = 5, lat: float | None = None, lon: float | None = None
) -> list[Location]:
    if not settings.geoapify_api_key:
        raise SourceUnavailable("Geoapify key is not set")
    params = {
        "text": text,
        "limit": limit,
        "lang": "en",
        "apiKey": settings.geoapify_api_key,
    }
    if lat is not None and lon is not None:
        params["bias"] = f"proximity:{lon},{lat}"
    data = await request_json("GET", settings.geoapify_locations_url, params=params)
    places = [feature["properties"] for feature in data["features"]]
    return [Location(label=p["formatted"], lat=p["lat"], lon=p["lon"]) for p in places]