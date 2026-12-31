from fastapi import APIRouter, Query

from app.schemas.search import SearchResponse
from app.services.search_service import search_places

router = APIRouter(prefix="/api/search", tags=["search"])
@router.get("")
async def search(
    q: str = Query(min_length=2, max_length=200),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lon: float | None = Query(default=None, ge=-180, le=180),
    radius_m: int = Query(default=10_000, ge=500, le=15_000),
) -> SearchResponse:
    return await search_places(q, lat, lon, radius_m)