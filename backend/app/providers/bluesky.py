import asyncio
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.http_client import request_json
from app.core.text import to_hashtag, is_supported_language
from app.schemas.post import Post

RECENT_DAYS = 7
MAX_POSTS_PER_TOPIC = 50

async def fetch_posts(topics: list[str]) -> list[Post]:
    tags = [tag for tag in map(to_hashtag, topics) if tag]
    results = await asyncio.gather(*(_search(tag) for tag in tags))
    posts = [_to_post(item) for items in results for item in items if _is_allowed(item)]
    oldest_allowed = datetime.now(UTC) - timedelta(days=RECENT_DAYS)
    return [post for post in posts if post.published_at >= oldest_allowed]


async def _search(tag: str) -> list[dict]:
    data = await request_json(
        "GET",
        settings.bluesky_url,
        params={"q": f"#{tag}", "sort": "top", "limit": MAX_POSTS_PER_TOPIC},
    )
    return data.get("posts", [])

def _is_allowed(item: dict) -> bool:
    """Skip labelled posts (adult content) and authors who hide from logged-out users."""
    has_labels = item.get("labels") or item["author"].get("labels")
    return not has_labels and is_supported_language(item["record"].get("langs") or [])
   

def _to_post(item: dict) -> Post:
    author = item["author"]
    post_type, image = _media(item.get("embed", {}))
    post_key = item["uri"].split("/")[-1]
    return Post(
        id=f"bluesky/{item['uri']}",
        platform="bluesky",
        type=post_type,
        author=author.get("displayName") or author["handle"],
        text=item["record"]["text"],
        image=image,
        url=f"https://bsky.app/profile/{author['handle']}/post/{post_key}",
        published_at=item["indexedAt"],
    )


def _media(embed: dict) -> tuple[str, str | None]:
    embed = embed.get("media", embed)
    if embed.get("images"):
        return "image", embed["images"][0]["thumb"]
    if "playlist" in embed:
        return "video", embed.get("thumbnail")
    return "post", embed.get("external", {}).get("thumb")