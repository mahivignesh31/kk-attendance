"""Short-lived response cache for the free host. Writes clear it."""

from __future__ import annotations

import threading
import time

_lock = threading.Lock()
_generation = 0
_store: dict[tuple, tuple[float, int, object]] = {}


def bump() -> None:
    global _generation
    with _lock:
        _generation += 1
        _store.clear()


def get(key: tuple):
    now = time.time()
    with _lock:
        item = _store.get(key)
        if item is None:
            return None
        expires, generation, value = item
        if generation != _generation or expires < now:
            _store.pop(key, None)
            return None
        return value


def put(key: tuple, value, ttl: float = 20) -> None:
    with _lock:
        _store[key] = (time.time() + ttl, _generation, value)
