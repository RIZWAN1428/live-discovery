import httpx

from app.core.config import settings
from app.core.errors import SourceUnavailable

client = httpx.AsyncClient(
    headers={"User-Agent": settings.user_agent},
    timeout=settings.http_timeout_seconds,
)

# **kwargs: passes any extra options, like params or data, straight to httpx.

async def request_json(method: str, url: str, **kwargs):
    try:
        response = await client.request(method, url, **kwargs)
        # raise_for_status(): httpx doesn't treat 406 or 503 as an error by itself. This line does.
        response.raise_for_status() 
        return response.json()
    except httpx.HTTPStatusError as error:
        raise SourceUnavailable(f"{url} returned {error.response.status_code}") from None
    except (httpx.HTTPError, ValueError) as error:
        raise SourceUnavailable(f"{url} failed: {type(error).__name__}") from None