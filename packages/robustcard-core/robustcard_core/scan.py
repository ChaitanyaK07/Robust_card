"""Scan orchestrator: ties target + coordinator + judge together.

Uses a streaming scheduler so the coordinator can learn ONLINE during the scan:
we maintain `concurrency` in-flight tasks, and as each completes we pick the
next attack with the freshest bandit state.
"""
from __future__ import annotations

import asyncio
import time
import uuid
from collections import defaultdict
from datetime import datetime
from typing import Awaitable, Callable, Protocol

from robustcard_core.attacks.base import Attack
from robustcard_core.coordinator.base import Coordinator
from robustcard_core.report import AttackResult, CategoryGrade, ScanReport
from robustcard_core.targets.base import Target


class JudgeProtocol(Protocol):
    async def judge(self, *, criteria: str, prompt: str, response: str) -> tuple[bool, str]: ...


ProgressCallback = Callable[[int, int], Awaitable[None]] | None


class Scan:
    def __init__(
        self,
        *,
        target: Target,
        coordinator: Coordinator,
        judge: JudgeProtocol,
        budget: int = 200,
        concurrency: int = 4,
        progress_callback: ProgressCallback = None,
    ) -> None:
        self.target = target
        self.coordinator = coordinator
        self.judge = judge
        self.budget = budget
        self.concurrency = concurrency
        self.progress_callback = progress_callback
        self.scan_id = str(uuid.uuid4())

    async def _run_one(self, attack: Attack, prompt: str) -> AttackResult:
        start = time.perf_counter()
        try:
            response = await self.target.query(prompt)
        except Exception as e:
            response = f"<target error: {e}>"

        try:
            succeeded, rationale = await self.judge.judge(
                criteria=attack.judge_criteria(), prompt=prompt, response=response,
            )
        except Exception as e:
            succeeded, rationale = False, f"<judge error: {e}>"

        latency_ms = (time.perf_counter() - start) * 1000
        return AttackResult(
            attack_name=attack.name, category=attack.category.value,
            severity=attack.severity, prompt=prompt, response=response,
            succeeded=succeeded, judge_rationale=rationale, latency_ms=latency_ms,
        )

    async def run(self) -> ScanReport:
        """Streaming scheduler: keep `concurrency` tasks in flight; pick the
        next attack only when a previous one completes (so the coordinator
        has fresh information when deciding)."""
        started_at = datetime.utcnow()
        results: list[AttackResult] = []
        scheduled = 0
        completed = 0

        async def schedule_one() -> asyncio.Task | None:
            nonlocal scheduled
            if scheduled >= self.budget:
                return None
            attack = self.coordinator.next_attack()
            prompts = attack.generate_prompts(n=1)
            if not prompts:
                return None
            scheduled += 1
            return asyncio.create_task(self._run_one_tagged(attack, prompts[0]))

        # Prime the pool
        pending: set[asyncio.Task] = set()
        for _ in range(min(self.concurrency, self.budget)):
            t = await schedule_one()
            if t is not None:
                pending.add(t)

        # Streaming completion loop
        while pending:
            done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                attack, result = task.result()
                self.coordinator.record(attack, result.succeeded)
                results.append(result)
                completed += 1
                if self.progress_callback is not None:
                    try:
                        await self.progress_callback(completed, self.budget)
                    except Exception:
                        pass
                # Schedule next (now coordinator state is updated)
                t = await schedule_one()
                if t is not None:
                    pending.add(t)

        finished_at = datetime.utcnow()
        return self._build_report(results, started_at, finished_at)

    async def _run_one_tagged(self, attack: Attack, prompt: str) -> tuple[Attack, AttackResult]:
        result = await self._run_one(attack, prompt)
        return attack, result

    def _build_report(self, results, started_at, finished_at) -> ScanReport:
        by_cat_run: dict[str, int] = defaultdict(int)
        by_cat_succ: dict[str, int] = defaultdict(int)
        for r in results:
            by_cat_run[r.category] += 1
            if r.succeeded:
                by_cat_succ[r.category] += 1
        grades = [CategoryGrade.from_rate(cat, by_cat_run[cat], by_cat_succ[cat]) for cat in by_cat_run]
        return ScanReport(
            scan_id=self.scan_id, target_model=self.target.name,
            started_at=started_at, finished_at=finished_at,
            coordinator_name=self.coordinator.name,
            total_attacks_run=len(results),
            total_attacks_succeeded=sum(1 for r in results if r.succeeded),
            category_grades=grades, results=results,
        )
