import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import locations
from app.core.errors import SourceUnavailable

from app.api import locations, search

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="Live Discovery API")
app.include_router(locations.router)
app.include_router(search.router)

@app.exception_handler(SourceUnavailable)
async def handle_source_unavailable(request: Request, error: SourceUnavailable):
    logger.warning("Source unavailable: %s", error)
    return JSONResponse(
        status_code=503,
        content={"detail": "Service is busy, please try again in a minute"},
    )


@app.get("/api/health")
async def health():
    return {"status": "ok"}