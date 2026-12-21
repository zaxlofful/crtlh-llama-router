"""Bounded, owner-visible payload capture for the request log."""

from __future__ import annotations

import json

from .config import settings


class PayloadCapture:
    """Keep at most the configured number of bytes while forwarding a stream."""

    def __init__(self, limit: int | None = None) -> None:
        self.limit = settings.request_log_payload_max_bytes if limit is None else limit
        self._data = bytearray()
        self._truncated = False

    def feed(self, data: bytes) -> None:
        if self.limit == 0:
            return
        remaining = len(data) if self.limit < 0 else self.limit - len(self._data)
        self._data.extend(data[:remaining])
        self._truncated |= len(data) > remaining

    def value(self) -> str | None:
        if self.limit == 0:
            return None
        value = self._data.decode("utf-8", errors="replace")
        return value + "\n[Payload truncated]" if self._truncated else value


def capture_bytes(data: bytes) -> str | None:
    capture = PayloadCapture()
    capture.feed(data)
    return capture.value()


def capture_json(data: object) -> str | None:
    if data is None or settings.request_log_payload_max_bytes == 0:
        return None
    return capture_bytes(json.dumps(data, ensure_ascii=False, default=str).encode())
