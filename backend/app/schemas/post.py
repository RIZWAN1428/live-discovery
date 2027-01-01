from datetime import datetime
from typing import Literal

from pydantic import BaseModel

class Post(BaseModel):
    id: str
    platform: Literal["youtube", "mastodon", "bluesky"]
    type: Literal["video", "image", "post"]
    author: str
    text: str
    image: str | None = None
    url: str
    published_at: datetime
    