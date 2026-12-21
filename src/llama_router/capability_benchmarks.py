"""Manual, deterministic capability evaluations for a provider's chat model.

These smoke tests are separate from the router's latency/throughput benchmarks.
GSM8K uses a fixed public test subset. Context and format cases are generated
locally and are not official RULER or IFEval scores.
"""

from __future__ import annotations

import asyncio
import json
import re
import time
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Literal, Protocol

import httpx
from pydantic import BaseModel, Field

from .database import Database

Suite = Literal["gsm8k", "arc", "context", "format", "all"]
_PREFIX = "capbench:"
_ID_RE = re.compile(r"\d{8}T\d{12}Z-[0-9a-f]{32}\Z")
_NUMBER = re.compile(r"[-+]?(?:\d[\d,]*)(?:\.\d+)?")
_DATA = Path(__file__).with_name("benchmark_data") / "gsm8k_test_first32.jsonl"
_ARC_DATA = _DATA.with_name("arc_challenge_test_first32.jsonl")
_LENGTHS = (4096, 16384, 32768, 65536)
# Repeated neutral filler makes the position of the injected fact reproducible.
_FILLER = "The archive contains routine records of weather and daily observations. "


class BenchmarkOptions(BaseModel):
    provider_id: int = Field(gt=0)
    model: str = Field(min_length=1, max_length=255)
    suite: Suite = "all"
    math_samples: int = Field(default=8, ge=1, le=32)
    arc_samples: int = Field(default=8, ge=1, le=32)
    max_context: Literal[4096, 16384, 32768, 65536] = 16384


@dataclass(frozen=True)
class Case:
    name: str
    prompt: str
    expected: str
    scoring: Literal["number", "exact", "json", "choice"]
    target_context: int | None = None
    depth: float | None = None


class ChatClient(Protocol):
    async def chat_completions(self, body: dict[str, Any]) -> dict[str, Any]: ...


def _math_cases(count: int) -> list[Case]:
    rows = [json.loads(line) for line in _DATA.read_text().splitlines()]
    return [
        Case(
            f"gsm8k-test-{index + 1}",
            row["question"] + "\nSolve the problem. End with the final numeric answer.",
            row["answer"].rsplit("####", 1)[1].strip(),
            "number",
        )
        for index, row in enumerate(rows[:count])
    ]


def _arc_cases(count: int) -> list[Case]:
    rows = [json.loads(line) for line in _ARC_DATA.read_text().splitlines()]
    cases = []
    for row in rows[:count]:
        choices = row["choices"]
        options = "\n".join(
            f"{label}. {text}"
            for label, text in zip(choices["label"], choices["text"], strict=True)
        )
        cases.append(
            Case(
                "arc-challenge-" + row["id"],
                row["question"]
                + "\n"
                + options
                + "\nReply with only the answer letter.",
                row["answerKey"],
                "choice",
            )
        )
    return cases


def _context_cases(max_context: int) -> list[Case]:
    cases = []
    for length in _LENGTHS:
        if length > max_context:
            continue
        # Character-based estimate. Actual prompt tokens are recorded if reported.
        size = max(1, (length * 4) // len(_FILLER))
        for depth in (0.1, 0.5, 0.9):
            split = int(size * depth)
            key = f"violet-{length}-{int(depth * 100)}-7391"
            prompt = (
                "Find the access code in the archive. Reply with only the code.\n"
                "<archive>\n"
                + _FILLER * split
                + f" The access code is {key}. "
                + _FILLER * (size - split)
                + "\n</archive>"
            )
            cases.append(
                Case(f"retrieval-{length}-{depth}", prompt, key, "exact", length, depth)
            )
        prompt = (
            "Find the two values for alpha and beta in the archive. "
            "Add them and reply with only the number.\n<archive>\n"
            + _FILLER * (size // 4)
            + " alpha = 137. "
            + _FILLER * (size // 2)
            + " beta = 286. "
            + _FILLER * (size - size // 4 - size // 2)
            + "\n</archive>"
        )
        cases.append(Case(f"two-facts-{length}", prompt, "423", "number", length))
    return cases


def _format_cases() -> list[Case]:
    return [
        Case(
            "json-object",
            'Return only a JSON object with key "answer" and value 42.',
            '{"answer": 42}',
            "json",
        ),
        Case("exact-word", "Reply with exactly the word READY.", "READY", "exact"),
        Case(
            "ordered-items",
            "Reply with exactly these items separated by commas, "
            "no spaces: red,green,blue.",
            "red,green,blue",
            "exact",
        ),
        Case(
            "json-array",
            "Return only a JSON array containing the integers 2, 4, 6 in that order.",
            "[2,4,6]",
            "json",
        ),
    ]


def build_cases(options: BenchmarkOptions) -> list[Case]:
    cases: list[Case] = []
    if options.suite in ("gsm8k", "all"):
        cases.extend(_math_cases(options.math_samples))
    if options.suite in ("arc", "all"):
        cases.extend(_arc_cases(options.arc_samples))
    if options.suite in ("context", "all"):
        cases.extend(_context_cases(options.max_context))
    if options.suite in ("format", "all"):
        cases.extend(_format_cases())
    return cases


def score_answer(case: Case, answer: str) -> bool:
    answer = answer.strip()
    if case.scoring == "choice":
        return answer.upper() == case.expected.upper()
    if case.scoring == "exact":
        return answer == case.expected
    if case.scoring == "json":
        try:
            return bool(json.loads(answer) == json.loads(case.expected))
        except ValueError, TypeError:
            return False
    numbers = _NUMBER.findall(answer)
    if not numbers:
        return False
    try:
        return Decimal(numbers[-1].replace(",", "")) == Decimal(
            case.expected.replace(",", "")
        )
    except InvalidOperation:
        return False


async def evaluate_case(client: ChatClient, model: str, case: Case) -> dict[str, Any]:
    start = time.monotonic()
    result: dict[str, Any] = {
        "name": case.name,
        "target_context": case.target_context,
        "depth": case.depth,
        "passed": False,
        "prompt_tokens": None,
        "error": None,
    }
    try:
        async with asyncio.timeout(120):
            response = await client.chat_completions(
                {
                    "model": model,
                    "messages": [{"role": "user", "content": case.prompt}],
                    "temperature": 0,
                    "max_tokens": 1024,
                    "stream": False,
                }
            )
        choices = response.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ValueError("Provider returned no choices")
        message = choices[0].get("message") or {}
        answer = message.get("content")
        if not isinstance(answer, str):
            raise ValueError("Provider returned no text content")
        usage = response.get("usage")
        if isinstance(usage, dict) and isinstance(usage.get("prompt_tokens"), int):
            result["prompt_tokens"] = usage["prompt_tokens"]
        result["passed"] = score_answer(case, answer)
        result["answer_excerpt"] = answer[:200]
    except httpx.HTTPStatusError as exc:
        result["error"] = f"HTTP {exc.response.status_code}"
    except (TimeoutError, ValueError, TypeError, AttributeError, OSError) as exc:
        result["error"] = type(exc).__name__
    except Exception as exc:
        # Provider clients may raise protocol-specific errors. Keep evaluating.
        result["error"] = type(exc).__name__
    result["duration_ms"] = round((time.monotonic() - start) * 1000, 1)
    return result


def new_report(options: BenchmarkOptions, provider_name: str) -> dict[str, Any]:
    now = datetime.now(UTC)
    return {
        "id": now.strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex,
        "created_at": now.isoformat(),
        "provider_id": options.provider_id,
        "provider_name": provider_name,
        "model": options.model,
        "suite": options.suite,
        "math_samples": options.math_samples,
        "arc_samples": options.arc_samples,
        "max_context": options.max_context,
        "status": "running",
        "cases": [],
        "total": 0,
    }


async def save_report(db: Database, report: dict[str, Any]) -> None:
    # Existing app_settings is a portable key/value store. Keep capability
    # reports out of the speed benchmark table consumed by routing.
    await db.set_app_setting(
        _PREFIX + report["id"], json.dumps(report, ensure_ascii=True)
    )


async def get_report(db: Database, report_id: str) -> dict[str, Any] | None:
    if not _ID_RE.fullmatch(report_id):
        return None
    value = await db.get_app_setting(_PREFIX + report_id)
    return json.loads(value) if value else None


async def list_reports(db: Database) -> list[dict[str, Any]]:
    rows = await db._select_all(
        "SELECT value FROM app_settings WHERE app_settings.key LIKE ? "
        "ORDER BY app_settings.key DESC LIMIT 50",
        (_PREFIX + "%",),
    )
    return [json.loads(row["value"]) for row in rows]


async def prune_reports(db: Database, active_ids: set[str]) -> None:
    """Keep the latest 50 reports, preserving active runs."""
    rows = await db._select_all(
        "SELECT app_settings.key FROM app_settings WHERE app_settings.key LIKE ? "
        "ORDER BY app_settings.key DESC LIMIT 1000 OFFSET 50",
        (_PREFIX + "%",),
    )
    for row in rows:
        key = str(row["key"])
        run_id = key.removeprefix(_PREFIX)
        if run_id not in active_ids:
            await delete_report(db, run_id)


async def delete_report(db: Database, report_id: str) -> bool:
    if not _ID_RE.fullmatch(report_id):
        return False
    return bool(
        await db._execute_rowcount(
            "DELETE FROM app_settings WHERE app_settings.key = ?",
            (_PREFIX + report_id,),
        )
    )


async def run_report(
    db: Database,
    report: dict[str, Any],
    options: BenchmarkOptions,
    client: ChatClient,
    backend_model: str,
) -> None:
    cases = build_cases(options)
    report["total"] = len(cases)
    try:
        for case in cases:
            report["cases"].append(await evaluate_case(client, backend_model, case))
            await save_report(db, report)
        report["status"] = "done"
    except asyncio.CancelledError:
        report["status"] = "interrupted"
        raise
    except Exception:
        report["status"] = "failed"
        raise
    finally:
        await save_report(db, report)
