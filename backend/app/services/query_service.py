import logging
import re

from app.core.cache import TTLCache
from app.core.errors import SourceUnavailable
from app.providers import groq
from app.services.categories import CATEGORIES, Category

logger = logging.getLogger("uvicorn.error")
INSTRUCTIONS = (
    "You choose which type of place a user needs. "
    f"Allowed categories: {', '.join(CATEGORIES)}. "
    'Reply only in JSON: {"category": "<one allowed category>"}. '
    'If nothing fits or the text has no meaning, reply {"category": "none"}.'
)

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

async def understand(text: str) -> Category | None:
    """Try our free word list first, then ask the AI."""
    return match_category(text) or await _ask_ai(text)

async def _ask_ai(text: str) -> Category | None:
    key = text.lower().strip()
    name = _ai_cache.get(key)
    if name is None:
        try:
            answer = await groq.ask_json(INSTRUCTIONS, text)
        except SourceUnavailable as error:
            logger.warning("AI not available. %s", error)
            return None
        name = str(answer.get("category", "none"))
        _ai_cache.set(key, name)
    return CATEGORIES.get(name)