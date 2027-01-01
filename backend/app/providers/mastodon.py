from app.core.config import settings
from app.core.http_client import request_json
from app.core.text import html_to_text, to_hashtag, is_supported_language
from app.schemas.post import Post

MAX_POSTS = 40
TYPES = {"image": "image", "video": "video", "gifv": "video"}

async def fetch_posts(topics: list[str]) -> list[Post]:
    tags = [tag for tag in map(to_hashtag, topics) if tag]
    if not tags:
        return []
    first, *others = tags
    statuses = await request_json(
        "GET",
        f"{settings.mastodon_url}/api/v1/timelines/tag/{first}",
        params={"any[]": others, "limit": MAX_POSTS},
    )
    return [
        _to_post(status)
        for status in statuses
        if not status["sensitive"] and is_supported_language([status.get("language")])
    ]

def _to_post(status: dict) -> Post:
    account = status["account"]
    media = next(iter(status["media_attachments"]), {})
    return Post(
        id=f"mastodon/{status['id']}",
        platform="mastodon",
        type=TYPES.get(media.get("type"), "post"),
        author=account["display_name"] or account["acct"],
        text=html_to_text(status["content"]),
        image=media.get("preview_url"),
        url=status["url"] or status["uri"],
        published_at=status["created_at"],
    )