# Live Discovery

Two working prototypes on live data, sharing one backend.

1. **Nearby marketplace**: search in plain words ("my tooth is hurting", "cafe in Noida") and see real places near you in a list and on a map.
2. **Topic feed**: enter up to 3 topics and get recent videos, images and posts from YouTube, Mastodon and Bluesky in one feed.

## Run it

You need Python 3.11 or newer.

```bash
git clone https://github.com/RIZWAN1428/live-discovery.git
cd live-discovery/backend
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
uvicorn app.main:app
```

Open http://127.0.0.1:8000. API docs are at http://127.0.0.1:8000/docs.

## API keys

All three have a free plan. Put them in `backend/.env`.

| Key | Used for | Without it |
|---|---|---|
| `GEOAPIFY_API_KEY` | Nearby places | Falls back to a public Overpass server, which is often busy |
| `YOUTUBE_API_KEY` | Videos in the feed | The feed shows Mastodon and Bluesky only |
| `GROQ_API_KEY` | Understanding difficult sentences | Only common words like "pharmacy" work |

## How it works

```
frontend -> api -> services -> providers -> outside APIs
```

| Folder | Job |
|---|---|
| `api/` | Receives requests and sends responses |
| `services/` | The rules: understanding text, fallback, mixing the feed |
| `providers/` | One file per outside source |
| `schemas/` | The shape of our data |
| `core/` | Shared: settings, HTTP client, cache, errors |

**Marketplace:** cache, then Geoapify, then Overpass. Sources are tried one after another until one works.

**Feed:** all three platforms are called at the same time. If one fails, the others still show and the page says which one is missing.

## Known limits

- Place data comes mostly from OpenStreetMap, so some small shops, phone numbers and opening hours are missing.
- Distances are straight lines, not walking routes.
- The cache is in memory, so it is lost on restart and not shared between servers.
- Searches use 12 place categories.
- The feed shows English and Hindi posts, and hashtags only match posts whose author used them.