"""Admin-only manual capability benchmark jobs."""

from __future__ import annotations

import asyncio
from typing import Any

from fastapi import APIRouter, HTTPException

from ... import capability_benchmarks as cb
from ...background import spawn
from ...capacity import BULK_LEVEL
from ...provider_manager import ProviderManager
from ...v1_client import get_v1_client
from .. import deps

router = APIRouter()
# The application runs in one process. Reports left running after a restart
# are shown as interrupted when read.
_active: dict[str, int] = {}
_tasks: dict[str, asyncio.Task[Any]] = {}


class _ProviderChat:
    def __init__(self, pm: ProviderManager, provider_id: int) -> None:
        self.pm = pm
        self.provider_id = provider_id

    async def chat_completions(self, body: dict[str, Any]) -> dict[str, Any]:
        async with self.pm.acquire_provider(self.provider_id, level=BULK_LEVEL):
            return await get_v1_client(self.pm, self.provider_id).chat_completions(body)


def _status(report: dict[str, Any]) -> dict[str, Any]:
    if report["status"] == "running" and report["id"] not in _active:
        return {**report, "status": "interrupted"}
    return report


@router.post("/api/capability-benchmarks")
async def start_capability_benchmark(options: cb.BenchmarkOptions) -> dict[str, Any]:
    db = deps.get_db()
    pm = deps.get_pm()
    provider = await db.get_provider(options.provider_id)
    if provider is None:
        raise HTTPException(status_code=404, detail="Provider not found")
    models = await db.get_provider_models(options.provider_id)
    if not any(m.name == options.model for m in models):
        raise HTTPException(status_code=400, detail="Model not found on provider")
    if options.provider_id in _active.values() or len(_active) >= 2:
        raise HTTPException(
            status_code=409, detail="A capability benchmark is already running"
        )
    backend = await db.get_backend_model_name(options.provider_id, options.model)
    report = cb.new_report(options, provider.name)
    report["total"] = len(cb.build_cases(options))
    run_id = report["id"]
    # Reserve before awaiting storage so concurrent starts cannot bypass the limit.
    if options.provider_id in _active.values() or len(_active) >= 2:
        raise HTTPException(
            status_code=409, detail="A capability benchmark is already running"
        )
    _active[run_id] = options.provider_id
    try:
        await cb.save_report(db, report)
        await cb.prune_reports(db, set(_active))
    except BaseException:
        _active.pop(run_id, None)
        raise

    async def run() -> None:
        try:
            await cb.run_report(
                db, report, options, _ProviderChat(pm, options.provider_id), backend
            )
        finally:
            _active.pop(run_id, None)
            _tasks.pop(run_id, None)

    task = spawn(run(), name="capability-benchmark")
    _tasks[run_id] = task

    def cleanup(_task: asyncio.Task[Any]) -> None:
        # A task cancelled before its first step never enters run's finally.
        _active.pop(run_id, None)
        _tasks.pop(run_id, None)

    task.add_done_callback(cleanup)
    return {"id": run_id, "status": "running"}


@router.get("/api/capability-benchmarks")
async def capability_benchmark_history() -> list[dict[str, Any]]:
    return [_status(r) for r in await cb.list_reports(deps.get_db())]


@router.get("/api/capability-benchmarks/{run_id}")
async def capability_benchmark_status(run_id: str) -> dict[str, Any]:
    report = await cb.get_report(deps.get_db(), run_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Benchmark not found")
    return _status(report)


@router.post("/api/capability-benchmarks/{run_id}/cancel")
async def cancel_capability_benchmark(run_id: str) -> dict[str, bool]:
    task = _tasks.get(run_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Running benchmark not found")
    task.cancel()
    return {"cancelled": True}


@router.delete("/api/capability-benchmarks/{run_id}")
async def remove_capability_benchmark(run_id: str) -> dict[str, bool]:
    if run_id in _active:
        raise HTTPException(status_code=409, detail="Benchmark is still running")
    if not await cb.delete_report(deps.get_db(), run_id):
        raise HTTPException(status_code=404, detail="Benchmark not found")
    return {"deleted": True}
