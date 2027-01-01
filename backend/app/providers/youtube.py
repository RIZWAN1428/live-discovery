from datetime import UTC, datetime, timedelta
from html import unescape

from app.core.config import settings
from app.core.errors import SourceUnavailable
from app.core.http_client import request_json
from app.schemas.post import Post

RECENT_DAYS = 7
MAX_VIDEOS = 20

async def fetch_posts(topics: list[str]) -> list[Post]:
    if not settings.youtube_api_key:
        raise SourceUnavailable("YouTube key is not set")
    since = datetime.now(UTC) - timedelta(days=RECENT_DAYS)
    data = await request_json(
        "GET",
        settings.youtube_url,
        headers={"X-goog-api-key": settings.youtube_api_key},
        params={
            "part": "snippet",
            "type": "video",
            "q": "|".join(topics),
            "publishedAfter": since.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "order": "relevance",
            "safeSearch": "strict",
            "maxResults": MAX_VIDEOS,
        },
    )
    return [_to_post(item) for item in data.get("items", [])]

def _to_post(item: dict) -> Post:
    video_id = item["id"]["videoId"]
    snippet = item["snippet"]
    return Post(
        id=f"youtube/{video_id}",
        platform="youtube",
        type="video",
        author=unescape(snippet["channelTitle"]),
        text=unescape(snippet["title"]),
        image=snippet.get("thumbnails", {}).get("high", {}).get("url"),
        url=f"https://www.youtube.com/watch?v={video_id}",
        published_at=snippet["publishedAt"],
    )