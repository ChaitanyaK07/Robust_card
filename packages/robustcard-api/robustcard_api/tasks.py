"""Celery task — actually runs a scan in a worker process."""
import asyncio
import json
import logging
from datetime import datetime

from celery import Celery

from robustcard_api.config import settings
from robustcard_api.crypto import decrypt
from robustcard_api.models import ScanRow, get_session

logger = logging.getLogger(__name__)

celery_app = Celery(
    "robustcard",
    broker=settings.redis_url,
    backend=settings.redis_url,
)


def _update_scan(scan_id: str, **fields) -> None:
    with get_session() as session:
        row = session.get(ScanRow, scan_id)
        if row is None:
            return
        for k, v in fields.items():
            setattr(row, k, v)
        session.add(row)
        session.commit()


async def _run_scan_async(scan_id: str) -> None:
    """Inner async runner — loads the row, executes the scan, persists results."""
    from robustcard_core import (
        Scan, LiteLLMTarget, LLMJudge,
        UniformCoordinator, UCBCoordinator, ThompsonCoordinator,
    )
    from robustcard_core.attacks import ALL_ATTACKS

    with get_session() as session:
        row = session.get(ScanRow, scan_id)
        if row is None:
            logger.error("scan row %s not found", scan_id)
            return
        target_model = row.target_model
        coordinator_name = row.coordinator
        budget = row.budget
        base_url = row.base_url
        api_key = decrypt(row.encrypted_api_key)
        categories = row.categories.split(",") if row.categories else None

    _update_scan(scan_id, status="running")

    attacks = []
    for AttackCls in ALL_ATTACKS:
        if categories and AttackCls.category.value not in categories:
            continue
        attacks.append(AttackCls())

    target = LiteLLMTarget(model=target_model, api_key=api_key, base_url=base_url)

    coord_map = {
        "uniform": UniformCoordinator,
        "ucb1": UCBCoordinator,
        "thompson": ThompsonCoordinator,
    }
    CoordCls = coord_map.get(coordinator_name, UCBCoordinator)
    coordinator = CoordCls(attacks)

    judge = LLMJudge(
        judge_model=settings.judge_model,
        api_key=settings.openai_api_key or settings.anthropic_api_key,
    )

    async def progress_cb(done: int, total: int) -> None:
        if done % 5 == 0 or done == total:
            _update_scan(scan_id, progress=done / total)

    scan = Scan(
        target=target,
        coordinator=coordinator,
        judge=judge,
        budget=budget,
        progress_callback=progress_cb,
    )

    try:
        report = await scan.run()
        _update_scan(
            scan_id,
            status="completed",
            progress=1.0,
            report_json=report.model_dump_json(),
            completed_at=datetime.utcnow(),
        )
        logger.info("scan %s completed: %d/%d", scan_id,
                    report.total_attacks_succeeded, report.total_attacks_run)
    except Exception as e:
        logger.exception("scan %s failed", scan_id)
        _update_scan(scan_id, status="failed", error=str(e))


@celery_app.task(name="run_scan")
def run_scan_task(scan_id: str) -> None:
    asyncio.run(_run_scan_async(scan_id))
