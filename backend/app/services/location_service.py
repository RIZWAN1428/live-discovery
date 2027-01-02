from app.core.cache import TTLCache
from app.core.fallback import first_working
from app.providers import geoapify, photon
from app.schemas.location import Location

_cache = TTLCache(ttl_seconds=86_400)


async def find_locations(
    text: str, limit: int = 5, lat: float | None = None, lon: float | None = None
) -> list[Location]:
    near = None if lat is None or lon is None else (round(lat, 1), round(lon, 1))
    key = (text.lower().strip(), limit, near)
    cached = _cache.get(key)
    if cached is not None:
        return cached
    locations = await first_working(
        lambda: geoapify.find_locations(text, limit, lat, lon),
        lambda: photon.find_locations(text, limit, lat, lon),
    )
    _cache.set(key, locations)
    return locations