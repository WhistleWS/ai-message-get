from __future__ import annotations

import asyncio
from contextlib import suppress
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.core.config import get_settings
from app.core.db import get_session_factory
from app.models.refresh_run import RefreshRun
from app.models.refresh_state import RefreshState
from app.schemas.feed import FeedRefreshResponse, RefreshRunItem, RefreshStatusResponse
from app.services import digest_service, feed_service
from app.services.ingest import ingest_item
from app.services.llm.bilingual import LocalBilingualSummaryProvider
from app.services.sources.catalog import list_enabled_source_adapters
from app.services.sources.registry import SourceRegistry

REFRESH_STATE_NAME = "feed"


def collect_live_items() -> list[dict]:
    items: list[dict] = []
    for adapter in list_enabled_source_adapters():
        try:
            items.extend(adapter.fetch_items())
        except Exception:
            continue
    return items


def _local_now() -> datetime:
    settings = get_settings()
    return datetime.now(ZoneInfo(settings.refresh_timezone)).replace(tzinfo=None)


def seconds_until_next_refresh(now: datetime, scheduled_hour: int = 8) -> int:
    target = now.replace(hour=scheduled_hour, minute=0, second=0, microsecond=0)
    if now >= target:
        target += timedelta(days=1)
    return int((target - now).total_seconds())


def should_refresh_on_startup(
    now: datetime,
    last_refresh_at: datetime | None,
    has_items: bool,
    scheduled_hour: int = 8,
) -> bool:
    if not has_items:
        return True

    scheduled_at = now.replace(hour=scheduled_hour, minute=0, second=0, microsecond=0)
    if now < scheduled_at:
        return False
    if last_refresh_at is None:
        return True
    return last_refresh_at < scheduled_at


def get_last_refresh_at() -> datetime | None:
    session = get_session_factory()()
    try:
        state = session.get(RefreshState, REFRESH_STATE_NAME)
        return state.refreshed_at if state is not None else None
    finally:
        session.close()


def record_refresh_at(refreshed_at: datetime) -> None:
    session = get_session_factory()()
    try:
        state = session.get(RefreshState, REFRESH_STATE_NAME)
        if state is None:
            state = RefreshState(name=REFRESH_STATE_NAME, refreshed_at=refreshed_at)
            session.add(state)
        else:
            state.refreshed_at = refreshed_at
        session.commit()
    finally:
        session.close()


def record_refresh_run(
    *,
    trigger: str,
    status: str,
    ingested: int,
    started_at: datetime,
    finished_at: datetime,
    error: str | None = None,
) -> None:
    session = get_session_factory()()
    try:
        session.add(
            RefreshRun(
                trigger=trigger,
                status=status,
                ingested=ingested,
                started_at=started_at,
                finished_at=finished_at,
                error=error,
            )
        )
        session.commit()
    finally:
        session.close()


def list_refresh_runs(limit: int = 6) -> list[RefreshRunItem]:
    session = get_session_factory()()
    try:
        stmt = select(RefreshRun).order_by(RefreshRun.started_at.desc()).limit(limit)
        runs = session.scalars(stmt).all()
        return [
            RefreshRunItem(
                trigger=run.trigger,
                status=run.status,
                ingested=run.ingested,
                started_at=run.started_at.isoformat(),
                finished_at=run.finished_at.isoformat(),
                error=run.error,
            )
            for run in runs
        ]
    finally:
        session.close()


def get_refresh_status(limit: int = 6) -> RefreshStatusResponse:
    last_refresh_at = get_last_refresh_at()
    return RefreshStatusResponse(
        last_refresh_at=last_refresh_at.isoformat() if last_refresh_at is not None else None,
        runs=list_refresh_runs(limit=limit),
    )


def refresh_feed(now: datetime | None = None, trigger: str = "manual") -> FeedRefreshResponse:
    registry = SourceRegistry()
    provider = LocalBilingualSummaryProvider()
    ingested = 0
    ingested_items: list[dict] = []
    refreshed_at = now or _local_now()
    finished_at = refreshed_at

    try:
        for raw in collect_live_items():
            ingested_items.append(ingest_item(raw, registry=registry, provider=provider))
            ingested += 1

        digest_service.regenerate_daily_digest(
            items=ingested_items,
            digest_date=refreshed_at.date(),
            updated_at=finished_at,
        )
        record_refresh_at(refreshed_at)
        record_refresh_run(
            trigger=trigger,
            status="success",
            ingested=ingested,
            started_at=refreshed_at,
            finished_at=finished_at,
        )
        return FeedRefreshResponse(ingested=ingested, total_items=len(feed_service.list_items()))
    except Exception as exc:
        record_refresh_run(
            trigger=trigger,
            status="failed",
            ingested=ingested,
            started_at=refreshed_at,
            finished_at=finished_at,
            error=str(exc),
        )
        raise


def bootstrap_feed(now: datetime | None = None) -> None:
    settings = get_settings()
    resolved_now = now or _local_now()
    if not should_refresh_on_startup(
        now=resolved_now,
        last_refresh_at=get_last_refresh_at(),
        has_items=feed_service.has_items(),
        scheduled_hour=settings.refresh_schedule_hour,
    ):
        return

    try:
        refresh_feed(now=resolved_now, trigger="startup-catchup")
    except Exception:
        # 启动时抓取失败不能阻断 API，本地页面仍应能以空态启动。
        return


async def run_refresh_scheduler() -> None:
    settings = get_settings()
    while True:
        await asyncio.sleep(seconds_until_next_refresh(_local_now(), settings.refresh_schedule_hour))
        try:
            refresh_feed(trigger="scheduled")
        except Exception:
            continue


async def stop_refresh_scheduler(task: asyncio.Task[None] | None) -> None:
    if task is None:
        return
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task
