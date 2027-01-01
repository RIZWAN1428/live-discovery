from pydantic import BaseModel

from app.schemas.post import Post


class FeedResponse(BaseModel):
    topics: list[str]
    unavailable: list[str]
    posts: list[Post]

    