from fastapi import APIRouter, Query

from app.providers.photon import find_locations
from app.schemas.location import Location

router = APIRouter(prefix="/api/locations", tags=["locations"])


@router.get("")
async def search_locations(
    q: str = Query(min_length=2, max_length=100),
) -> list[Location]:
    return await find_locations(q)

