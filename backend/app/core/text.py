import re
from html import unescape


def to_hashtag(topic: str) -> str:
    """'Machine Learning' -> 'machinelearning'"""
    return re.sub(r"\W", "", topic).lower()


def html_to_text(html: str) -> str:
    """Turn HTML into plain text."""
    with_spaces = re.sub(r"<br\s*/?>|</p>", " ", html)
    without_tags = re.sub(r"<[^>]+>", "", with_spaces)
    return " ".join(unescape(without_tags).split())