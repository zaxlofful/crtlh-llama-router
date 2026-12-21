"""Owner-scoped request details and bounded capture."""

from __future__ import annotations

import pytest

from llama_router.config import settings
from llama_router.database import Database
from llama_router.log_payloads import PayloadCapture, capture_json
from llama_router.models import RequestLog


def test_capture_limits_and_utf8(monkeypatch: pytest.MonkeyPatch) -> None:
    capture = PayloadCapture(4)
    capture.feed("é".encode())
    capture.feed(b"abc")
    assert capture.value() == "éab\n[Payload truncated]"
    monkeypatch.setattr(settings, "request_log_payload_max_bytes", 0)
    assert capture_json({"input": "private"}) is None
    monkeypatch.setattr(settings, "request_log_payload_max_bytes", -1)
    assert capture_json({"input": "é"}) == '{"input": "é"}'


async def test_payloads_are_owned_and_excluded_from_list(db: Database) -> None:
    owner = await db.create_dashboard_user("owner", "hash", False)
    other = await db.create_dashboard_user("other", "hash", False)
    await db.save_request_logs(
        [
            RequestLog(
                protocol="v1",
                endpoint="/v1/chat/completions",
                user_id=owner,
                request_payload='{"input":"hello"}',
                response_payload="world",
                status="error",
                error_detail="HTTP 503",
            )
        ]
    )
    [entry] = await db.get_request_logs(owner_user_id=owner)
    assert entry.id is not None
    assert entry.request_payload is None
    assert await db.get_request_logs(owner_user_id=other) == []
    assert await db.get_owned_request_payloads(entry.id, other) is None
    assert await db.get_owned_request_payloads(entry.id, owner) == {
        "request_payload": '{"input":"hello"}',
        "response_payload": "world",
        "error_detail": "HTTP 503",
    }


async def test_details_endpoint_requires_the_owner(
    dash_client: tuple[object, Database],
) -> None:
    from httpx import AsyncClient

    from llama_router.dashboard.auth_core import AUTH_COOKIE, sign_session
    from llama_router.provider_secrets import session_signing_key

    client, db = dash_client
    assert isinstance(client, AsyncClient)
    owner = await db.create_dashboard_user("owner", "unused", False)
    other = await db.create_dashboard_user("other", "unused", True)
    await db.save_request_log(
        RequestLog(
            protocol="v1",
            endpoint="/v1/chat",
            user_id=owner,
            request_payload="private",
            response_payload="answer",
        )
    )
    [entry] = await db.get_request_logs(owner_user_id=owner)
    url = f"/api/request-log/{entry.id}/details"
    assert (await client.get(url)).status_code in (302, 401, 403, 307)
    client.cookies.set(AUTH_COOKIE, sign_session(other, session_signing_key()))
    assert (await client.get(url)).status_code == 404
    client.cookies.set(AUTH_COOKIE, sign_session(owner, session_signing_key()))
    assert (await client.get(url)).json()["response_payload"] == "answer"
    page = await client.get("/")
    assert "Request details" in page.text
    assert "private" not in page.text


def test_binary_capture_is_postgres_safe() -> None:
    import base64

    capture = PayloadCapture(100)
    capture.feed(b"RIFF\x00\xff")
    value = capture.value()
    assert value == "base64:" + base64.b64encode(b"RIFF\x00\xff").decode()
    assert "\x00" not in value


async def test_deleted_account_cannot_read_old_payloads(db: Database) -> None:
    owner = await db.create_dashboard_user("old", "unused", False)
    await db.save_request_log(
        RequestLog(
            protocol="v1",
            endpoint="/chat",
            user_id=owner,
            request_payload="private",
            response_payload="answer",
        )
    )
    [entry] = await db.get_request_logs(owner_user_id=owner)
    assert entry.id is not None
    await db.delete_dashboard_user(owner)
    replacement = await db.create_dashboard_user("new", "unused", False)
    assert await db.get_owned_request_payloads(entry.id, replacement) is None
    assert await db.get_request_logs(owner_user_id=replacement) == []
