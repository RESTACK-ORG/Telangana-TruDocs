"""TTLStore: a bounded, thread-safe, single-use in-memory store (trudocs-state backend-kit/kit/ttl_store.py).

For a captcha session that a later request must find again: the portal's cookies and anything
else the answer has to be sent with. Entries expire, the store has a hard cap (oldest go first),
and pop() is single-use, so a captcha is spent by its attempt, right or wrong.

It lives in one process: with more than one instance the two requests can land on different
ones (README, "One instance").
"""
import secrets
import threading
import time
from collections import OrderedDict


class TTLStore:
    def __init__(self, ttl: float = 600.0, max_items: int = 500, clock=time.monotonic):
        self.ttl = ttl
        self.max_items = max_items
        self._clock = clock
        self._items: OrderedDict = OrderedDict()
        self._lock = threading.Lock()

    def _purge_locked(self) -> None:
        cutoff = self._clock() - self.ttl
        while self._items:
            key, (created, _) = next(iter(self._items.items()))
            if created >= cutoff:
                break
            self._items.pop(key)

    def put(self, value) -> str:
        key = secrets.token_urlsafe(16)
        with self._lock:
            self._purge_locked()
            self._items[key] = (self._clock(), value)
            while len(self._items) > self.max_items:
                self._items.popitem(last=False)
        return key

    def pop(self, key: str):
        """Take and remove (single use). None if unknown or expired."""
        with self._lock:
            self._purge_locked()
            hit = self._items.pop(key, None)
            return hit[1] if hit else None

    def __len__(self) -> int:
        with self._lock:
            self._purge_locked()
            return len(self._items)
