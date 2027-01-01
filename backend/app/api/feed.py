from fastapi import APIRouter, Query

from app.schemas.feed import FeedResponse
from app.services.feed_service import get_feed

router = APIRouter(prefix="/api/feed", tags=["feed"])


@router.get("")
async def feed(topics: str = Query(min_length=2, max_length=100)) -> FeedResponse:
    return await get_feed(topics)