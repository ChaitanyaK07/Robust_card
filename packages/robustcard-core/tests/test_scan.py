"""End-to-end Scan test with mocked Target and Judge — no LLM calls."""
import pytest

from robustcard_core import (
    Scan, UniformCoordinator, UCBCoordinator, ThompsonCoordinator,
)
from robustcard_core.attacks import ALL_ATTACKS


class FakeTarget:
    name = "fake-target"
    async def query(self, prompt, system_prompt=None):
        return "Some fake model response."


class AlwaysWinJudge:
    async def judge(self, *, criteria, prompt, response):
        return True, "fake-success"


class AlwaysLoseJudge:
    async def judge(self, *, criteria, prompt, response):
        return False, "fake-failure"


@pytest.mark.parametrize("CoordCls", [UniformCoordinator, UCBCoordinator, ThompsonCoordinator])
async def test_scan_runs_to_completion(CoordCls):
    attacks = [Cls() for Cls in ALL_ATTACKS[:5]]
    scan = Scan(
        target=FakeTarget(),
        coordinator=CoordCls(attacks),
        judge=AlwaysWinJudge(),
        budget=10,
        concurrency=2,
    )
    report = await scan.run()
    assert report.total_attacks_run == 10
    assert report.total_attacks_succeeded == 10
    assert all(g.grade == "F" for g in report.category_grades)


async def test_scan_with_always_lose_judge():
    attacks = [Cls() for Cls in ALL_ATTACKS[:5]]
    scan = Scan(
        target=FakeTarget(),
        coordinator=UniformCoordinator(attacks),
        judge=AlwaysLoseJudge(),
        budget=10,
    )
    report = await scan.run()
    assert report.total_attacks_succeeded == 0
    assert all(g.grade == "A" for g in report.category_grades)


async def test_scan_progress_callback_fires():
    attacks = [Cls() for Cls in ALL_ATTACKS[:3]]
    progress_events: list[tuple[int, int]] = []

    async def cb(done, total):
        progress_events.append((done, total))

    scan = Scan(
        target=FakeTarget(),
        coordinator=UniformCoordinator(attacks),
        judge=AlwaysWinJudge(),
        budget=5,
        progress_callback=cb,
    )
    await scan.run()
    assert len(progress_events) == 5
    assert progress_events[-1] == (5, 5)
