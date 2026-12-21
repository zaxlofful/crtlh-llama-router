"""User-facing error summaries keep upstream details private."""

from __future__ import annotations

import pytest

from llama_router.httpx_errors import public_error_detail
from llama_router.request_logger import _is_provider_failure


@pytest.mark.parametrize(
    ("detail", "summary", "provider_failure"),
    [
        ("HTTP 400: private response [provider=x]", "HTTP 400 Bad Request", False),
        ("HTTP 429: private response", "HTTP 429 Too Many Requests", False),
        ("HTTP 503: private response", "HTTP 503 Service Unavailable", True),
        (
            "ConnectError for http://private: refused",
            "The router could not connect to the provider.",
            True,
        ),
        ("ReadTimeout for http://private", "The upstream request timed out.", True),
    ],
)
def test_public_error_summaries(
    detail: str, summary: str, provider_failure: bool
) -> None:
    assert public_error_detail(detail) == summary
    assert _is_provider_failure(detail) is provider_failure
