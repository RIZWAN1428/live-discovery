from fastapi import APIRouter, HTTPException, Query

from app.schemas.search import SearchResponse
from app.services.place_service import find_nearby
from app.services.query_service import match_category
from app.services.query_service import understand

router = APIRouter(prefix="/api/search", tags=["search"])

@router.get("")
async def search(
    q: str = Query(min_length=2, max_length=200),
    lat: float = Query(ge=-90, le=90),
    lon: float = Query(ge=-180, le=180),
    radius_m: int = Query(default=10_000, ge=500, le=15_000),
) -> SearchResponse:
    category = await understand(q)
    if category is None:
        raise HTTPException(
            status_code=400,
            detail="Didn't understand that. Try: pharmacy, dentist, cafe",
        )
    places = await find_nearby(category, lat, lon, radius_m)
    return SearchResponse(category=category.name, radius_m=radius_m, places=places)