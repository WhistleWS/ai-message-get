from app.services.ingest import ingest_item
from app.services.sources.registry import SourceRegistry
from app.workers.celery_app import celery_app


def ingest_source(source_name: str) -> dict[str, str]:
    return {"source": source_name, "status": "queued"}


@celery_app.task
def sync_source(source_name: str) -> dict[str, str]:
    return ingest_source(source_name)
