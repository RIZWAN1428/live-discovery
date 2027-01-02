import logging

from app.core.errors import SourceUnavailable

logger = logging.getLogger("uvicorn.error")


async def first_working(*attempts):
    """Try each source in order and return the first answer we get."""
    for attempt in attempts:
        try:
            return await attempt()
        except SourceUnavailable as error:
            logger.warning("Trying next source. %s", error)
    raise SourceUnavailable("All sources failed")