import json

from app.core.config import settings
from app.core.errors import SourceUnavailable
from app.core.http_client import request_json

async def ask_json(instructions: str, text: str) -> dict:
    if not settings.groq_api_key:
        raise SourceUnavailable("Groq key is not set")
    data = await request_json(
        "POST",
        settings.groq_url,
        headers={"Authorization": f"Bearer {settings.groq_api_key}"},
        json={
            "model": settings.groq_model,
            "temperature": 0,
            "reasoning_effort": "low",
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": text},
            ],
        },
    )
    try:
        return json.loads(data["choices"][0]["message"]["content"])
    except ValueError:
        raise SourceUnavailable("Groq did not return valid JSON") from None