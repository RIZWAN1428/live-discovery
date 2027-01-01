import re
from html import unescape
from app.core.config import settings

def to_hashtag(topic: str) -> str:
    """'Machine Learning' -> 'machinelearning'"""
    return re.sub(r"\W", "", topic).lower()


def html_to_text(html: str) -> str:
    """Turn HTML into plain text."""
    with_spaces = re.sub(r"<br\s*/?>|</p>", " ", html)
    without_tags = re.sub(r"<[^>]+>", "", with_spaces)
    return " ".join(unescape(without_tags).split())

def is_supported_language(codes: list[str | None]) -> bool:
    known = [code[:2].lower() for code in codes if code]
    return not known or any(code in settings.languages for code in known)