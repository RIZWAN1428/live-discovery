import re

from app.services.categories import CATEGORIES, Category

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