import asyncio
import logging
import re
from collections import Counter
from itertools import zip_longest

from app.core.cache import TTLCache
from app.core.errors import InvalidSearch, SourceUnavailable
from app.providers import bluesky, mastodon, youtube
from app.schemas.feed import FeedResponse
from app.schemas.post import Post

logger = logging.getLogger("uvicorn.error")

SOURCES = {
    "YouTube": youtube.fetch_posts,
    "Mastodon": mastodon.fetch_posts,
    "Bluesky": bluesky.fetch_posts,
}
FILLER_WORDS = {
    "latest", "recent", "new", "news", "update", "updates", "trending",
    "about", "on", "the", "show", "me", "posts", "videos",
}
MAX_TOPICS = 3
MAX_PER_PLATFORM = 20
MAX_PER_AUTHOR = 2
_cache = TTLCache(ttl_seconds=900)

def parse_topics(text: str) -> list[str]:
    """'latest AI updates, robotics' -> ['ai', 'robotics']"""
    topics = []
    for part in re.split(r"[,#]|\band\b", text.lower()):
        topic = " ".join(word for word in part.split() if word not in FILLER_WORDS)
        if topic and topic not in topics:
            topics.append(topic)
    return topics[:MAX_TOPICS]

async def get_feed(text: str) -> FeedResponse:
    topics = parse_topics(text)
    if not topics:
        raise InvalidSearch("Enter a topic, for example: AI, robotics")

    key = tuple(sorted(topics))
    cached = _cache.get(key)
    if cached is not None:
        return cached

    results = await asyncio.gather(
        *(fetch_posts(topics) for fetch_posts in SOURCES.values()),
        return_exceptions=True,
    )
    groups, unavailable = [], []
    for name, result in zip(SOURCES, results):
        if isinstance(result, Exception):
            logger.warning("%s failed: %r", name, result)
            unavailable.append(name)
        else:
            groups.append(_clean(result))
    if not groups:
        raise SourceUnavailable("All feed sources failed")

    feed = FeedResponse(topics=topics, unavailable=unavailable, posts=_take_turns(groups))
    if not unavailable:
        _cache.set(key, feed)
    return feed


def _clean(posts: list[Post]) -> list[Post]:
    """Newest first, no repeats, and only a few posts per author."""
    seen: set[str] = set()
    per_author: Counter = Counter()
    kept = []
    for post in sorted(posts, key=lambda post: post.published_at, reverse=True):
        if post.id in seen or per_author[post.author] >= MAX_PER_AUTHOR:
            continue
        seen.add(post.id)
        per_author[post.author] += 1
        kept.append(post)
    return kept[:MAX_PER_PLATFORM]


def _take_turns(groups: list[list[Post]]) -> list[Post]:
    """One post from each platform, then the next one from each, and so on."""
    return [post for row in zip_longest(*groups) for post in row if post]
