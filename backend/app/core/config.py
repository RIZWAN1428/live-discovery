from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    user_agent: str = "live-discovery/0.1 (+https://github.com/RIZWAN1428/live-discovery)"
    http_timeout_seconds: float = 10.0

    overpass_url: str = "https://overpass.private.coffee/api/interpreter"
    photon_url: str = "https://photon.komoot.io"

    geoapify_url: str = "https://api.geoapify.com/v2/places"

    groq_url: str = "https://api.groq.com/openai/v1/chat/completions"
    groq_model: str = "openai/gpt-oss-20b"
    geoapify_api_key: str = ""
    groq_api_key: str = ""

    youtube_api_key: str = ""
    youtube_url: str = "https://www.googleapis.com/youtube/v3/search"

    mastodon_url: str = "https://mastodon.social"

    bluesky_url: str = "https://api.bsky.app/xrpc/app.bsky.feed.searchPosts"
    languages: tuple[str, ...] = ("en", "hi")

    geoapify_locations_url: str = "https://api.geoapify.com/v1/geocode/autocomplete"

settings = Settings()