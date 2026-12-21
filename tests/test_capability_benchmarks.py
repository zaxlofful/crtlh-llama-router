"""Deterministic capability suites, scoring, persistence and access control."""

from __future__ import annotations

from typing import Any

import httpx
import pytest

from llama_router import capability_benchmarks as cb
from llama_router.dashboard.auth_core import AUTH_COOKIE, sign_session
from llama_router.database import Database
from llama_router.provider_secrets import session_signing_key


def test_suites_are_reproducible_and_bounded() -> None:
    options = cb.BenchmarkOptions(provider_id=1, model="qwen", math_samples=3)
    cases = cb.build_cases(options)
    assert cases == cb.build_cases(options)
    assert len([c for c in cases if c.name.startswith("gsm8k")]) == 3
    assert len([c for c in cases if c.name.startswith("arc-challenge")]) == 8
    context = [c for c in cases if c.target_context]
    assert len(context) == 8
    assert {c.target_context for c in context} == {4096, 16384}
    assert {c.depth for c in context if c.depth} == {0.1, 0.5, 0.9}
    assert len([c for c in cases if c.scoring == "json"]) == 2
    assert (
        len(
            cb.build_cases(
                cb.BenchmarkOptions(
                    provider_id=1, model="qwen", suite="context", max_context=65536
                )
            )
        )
        == 16
    )


@pytest.mark.parametrize(
    ("kind", "expected", "answer", "passed"),
    [
        ("number", "1200", "Calculation: 2 x 600 = 1,200", True),
        ("number", "-3", "The answer is -3", True),
        ("number", "42", "42 then 43", False),
        ("number", "42", "unknown", False),
        ("choice", "C", " c ", True),
        ("choice", "C", "The answer is C", False),
        ("exact", "READY", " READY\n", True),
        ("exact", "READY", "READY!", False),
        ("json", '{"answer": 42}', '{ "answer": 42 }', True),
        ("json", '{"answer": 42}', '```json\n{"answer":42}\n```', False),
    ],
)
def test_scoring(kind, expected: str, answer: str, passed: bool) -> None:
    case = cb.Case("test", "prompt", expected, kind)
    assert cb.score_answer(case, answer) is passed


class FakeChat:
    async def chat_completions(self, body: dict[str, Any]) -> dict[str, Any]:
        assert body["model"] == "raw-model"
        return {
            "choices": [{"message": {"content": "READY"}}],
            "usage": {"prompt_tokens": 12},
        }


async def test_report_persistence_and_errors(db: Database) -> None:
    options = cb.BenchmarkOptions(provider_id=1, model="qwen", suite="format")
    report = cb.new_report(options, "local")
    await cb.save_report(db, report)
    assert await cb.get_report(db, report["id"]) == report
    await cb.run_report(db, report, options, FakeChat(), "raw-model")
    saved = await cb.get_report(db, report["id"])
    assert saved is not None
    assert saved["status"] == "done"
    assert saved["total"] == 4
    assert saved["cases"][1]["passed"] is True
    assert saved["cases"][1]["prompt_tokens"] == 12
    assert (await cb.list_reports(db))[0]["id"] == report["id"]
    assert await cb.get_report(db, "../../bad") is None
    assert await cb.delete_report(db, report["id"])
    assert await cb.get_report(db, report["id"]) is None


async def test_provider_error_is_not_scored_as_success() -> None:
    class FailingChat:
        async def chat_completions(self, body: dict[str, Any]) -> dict[str, Any]:
            request = httpx.Request("POST", "http://provider")
            response = httpx.Response(429, request=request)
            response.raise_for_status()
            return {}

    result = await cb.evaluate_case(
        FailingChat(), "m", cb.Case("x", "p", "1", "number")
    )
    assert result["passed"] is False
    assert result["error"] == "HTTP 429"


async def test_capability_endpoints_require_admin(dash_client) -> None:
    client, db = dash_client
    user = await db.create_dashboard_user("viewer", "unused", False)
    client.cookies.set(AUTH_COOKIE, sign_session(user, session_signing_key()))
    assert (await client.get("/api/capability-benchmarks")).status_code == 403
    assert (
        await client.post(
            "/api/capability-benchmarks", json={"provider_id": 1, "model": "m"}
        )
    ).status_code == 403


async def test_admin_can_run_and_inspect_benchmark(dash_client, monkeypatch) -> None:
    from llama_router.background import drain
    from llama_router.dashboard.routes import capability_benchmarks as routes
    from llama_router.models import ProviderModel, ProviderProtocol

    client, db = dash_client
    admin = await db.create_dashboard_user("admin", "unused", True)
    client.cookies.set(AUTH_COOKIE, sign_session(admin, session_signing_key()))
    provider = await db.add_provider("local", ProviderProtocol.OPENAI)
    pid = provider.require_id()
    await db.set_provider_models(
        pid, [ProviderModel(provider_id=pid, name="qwen", raw_name="raw-model")]
    )
    monkeypatch.setattr(routes, "get_v1_client", lambda pm, provider_id: FakeChat())
    response = await client.post(
        "/api/capability-benchmarks",
        json={
            "provider_id": pid,
            "model": "qwen",
            "suite": "format",
        },
    )
    assert response.status_code == 200, response.text
    run_id = response.json()["id"]
    await drain()
    report = (await client.get("/api/capability-benchmarks/" + run_id)).json()
    assert report["status"] == "done"
    assert report["total"] == 4
    assert (
        await client.delete("/api/capability-benchmarks/" + run_id)
    ).status_code == 200
    assert (await client.get("/api/capability-benchmarks/" + run_id)).status_code == 404
