from fastapi import FastAPI

app = FastAPI(title="Live Discovery API")


@app.get("/api/health")
async def health():
    return {"status": "ok"}