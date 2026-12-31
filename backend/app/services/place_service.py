import logging

from app.core.cache import TTLCache
from app.core.errors import SourceUnavailable
from app.core.geo import distance_m
from app.providers import geoapify, overpass
from app.schemas.place import Place
from app.services.categories import Category

logger = logging.getLogger("uvicorn.error")

SAME_PLACE_WITHIN_M = 50
_cache = TTLCache(ttl_seconds=600)

async def find_nearby(
    category: Category, lat: float, lon: float, radius_m: int
) -> list[Place]:
    key = (category.name, round(lat, 3), round(lon, 3), radius_m)
    cached = _cache.get(key)
    if cached is not None:
        return cached

    places = await _fetch(category, lat, lon, radius_m)
    places.sort(key=lambda place: place.distance_m)
    places = _remove_duplicates(places)
    _cache.set(key, places)
    return places

async def _fetch(
    category: Category, lat: float, lon: float, radius_m: int
) -> list[Place]:
    sources = (
        (geoapify.find_places, category.geoapify),
        (overpass.find_places, category.osm_tag),
    )
    for find_places, source_category in sources:
        try:
            return await find_places(category.name, source_category, lat, lon, radius_m)
        except SourceUnavailable as error:
            logger.warning("Trying next source. %s", error)
    raise SourceUnavailable("All place sources failed")


def _remove_duplicates(places: list[Place]) -> list[Place]:
    unique: list[Place] = []
    for place in places:
        if not any(_is_same(place, other) for other in unique):
            unique.append(place)
    return unique


def _is_same(a: Place, b: Place) -> bool:
    return (
        a.name.lower() == b.name.lower()
        and distance_m(a.lat, a.lon, b.lat, b.lon) <= SAME_PLACE_WITHIN_M
    )