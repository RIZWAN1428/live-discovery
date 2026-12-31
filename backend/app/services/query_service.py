import logging
import re

from app.core.cache import TTLCache
from app.core.errors import SourceUnavailable
from app.providers import groq
from app.services.categories import CATEGORIES, Category
from dataclasses import dataclass

logger = logging.getLogger("uvicorn.error")
INSTRUCTIONS = (
    "You read a search text and find which type of place the user needs, and where. "
    f"Allowed categories: {', '.join(CATEGORIES)}. "
    'Reply only in JSON: {"category": "<one allowed category>", "place": "<area or city>"}. '
    'If no category fits, use "none". '
    'If no area or city is named, or it says "near me", use null for place.'
)
PLACE_PATTERN = re.compile(r"\b(?:in|near|around)\s+(.+)$", re.IGNORECASE)
NOT_PLACES = {"me", "my", "here", "the", "this", "a", "an"}

@dataclass(frozen=True)
class ParsedQuery:
    category: Category | None
    place: str | None = None

_ai_cache = TTLCache(ttl_seconds=86_400)

def match_category(text: str) -> Category | None:
    """Find a category from our word list. The longest matching word wins."""
    text = text.lower()
    matches = [
        (len(word), category)
        for category in CATEGORIES.values()
        for word in category.words
        if re.search(rf"\b{re.escape(word)}s?\b", text)
    ]
    if not matches:
        return None
    return max(matches, key=lambda match: match[0])[1]

def match_place(text: str) -> str | None:
    found = PLACE_PATTERN.search(text)
    if found is None:
        return None
    place = found.group(1).strip(" ?.!")
    if not place or place.split()[0].lower() in NOT_PLACES or match_category(place):
        return None
    return place


async def understand(text: str) -> ParsedQuery:
    """Try our free word list first, then ask the AI."""
    category = match_category(text)
    if category:
        return ParsedQuery(category, match_place(text))
    return await _ask_ai(text)


async def _ask_ai(text: str) -> ParsedQuery:
    key = text.lower().strip()
    cached = _ai_cache.get(key)
    if cached is not None:
        return cached
    try:
        answer = await groq.ask_json(INSTRUCTIONS, text)
    except SourceUnavailable as error:
        logger.warning("AI not available. %s", error)
        return ParsedQuery(None)
    place = answer.get("place")
    parsed = ParsedQuery(
        category=CATEGORIES.get(str(answer.get("category"))),
        place=place if isinstance(place, str) and place else None,
    )
    _ai_cache.set(key, parsed)
    return parsed