import time


class TTLCache:
    """Keeps values in memory for a limited time."""

    def __init__(self, ttl_seconds: int, max_items: int = 500):
        self._ttl = ttl_seconds
        self._max_items = max_items
        self._items: dict = {}

    def get(self, key):
        item = self._items.get(key)
        if item is None:
            return None
        expires_at, value = item
        if time.monotonic() > expires_at:
            del self._items[key]
            return None
        return value

    def set(self, key, value) -> None:
        if len(self._items) >= self._max_items:
            self._items.pop(next(iter(self._items)))
        self._items[key] = (time.monotonic() + self._ttl, value)