from app.core.errors import InvalidSearch
from app.services.location_service import find_locations
from app.schemas.search import SearchResponse
from app.services.place_service import find_nearby
from app.services.query_service import understand


async def search_places(
    text: str, lat: float | None, lon: float | None, radius_m: int
) -> SearchResponse:
    query = await understand(text)
    if query.category is None:
        raise InvalidSearch("Didn't understand that. Try: pharmacy, dentist, cafe")

    near = None
    if query.place:
        locations = await find_locations(query.place, limit=1, lat=lat, lon=lon)
        if not locations:
            raise InvalidSearch(f"Couldn't find '{query.place}'. Try a nearby area or city")
        near, lat, lon = locations[0].label, locations[0].lat, locations[0].lon

    if lat is None or lon is None:
        raise InvalidSearch("Tell us where: allow location or enter an area")

    places = await find_nearby(query.category, lat, lon, radius_m)
    return SearchResponse(
        category=query.category.name,
        near=near, lat=lat, lon=lon, radius_m=radius_m, places=places,
    )