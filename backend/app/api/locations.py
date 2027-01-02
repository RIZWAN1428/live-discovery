from fastapi import APIRouter, Query

from app.schemas.location import Location
from app.services.location_service import find_locations

router = APIRouter(prefix="/api/locations", tags=["locations"])


@router.get("")
async def search_locations(
    q: str = Query(min_length=2, max_length=100),
) -> list[Location]:
    return await find_locations(q)

