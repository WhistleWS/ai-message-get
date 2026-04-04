from collections.abc import Iterator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def _build_engine() -> Engine:
    settings = get_settings()
    connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
    return create_engine(settings.database_url, future=True, connect_args=connect_args)


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        _engine = _build_engine()
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(bind=get_engine(), autoflush=False, autocommit=False)
    return _session_factory


def get_db() -> Iterator[Session]:
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def _sync_legacy_items_schema(engine: Engine) -> None:
    inspector = inspect(engine)
    if "items" not in inspector.get_table_names():
        return

    existing_columns = {column["name"] for column in inspector.get_columns("items")}
    missing_columns = {
        "title_en": "ALTER TABLE items ADD COLUMN title_en VARCHAR(255) NOT NULL DEFAULT ''",
        "title_zh": "ALTER TABLE items ADD COLUMN title_zh VARCHAR(255) NOT NULL DEFAULT ''",
        "summary_en": "ALTER TABLE items ADD COLUMN summary_en TEXT NOT NULL DEFAULT ''",
        "summary_zh": "ALTER TABLE items ADD COLUMN summary_zh TEXT NOT NULL DEFAULT ''",
        "source_kind": "ALTER TABLE items ADD COLUMN source_kind VARCHAR(32) NOT NULL DEFAULT 'public'",
        "section": "ALTER TABLE items ADD COLUMN section VARCHAR(32) NOT NULL DEFAULT 'news'",
        "heat_score": "ALTER TABLE items ADD COLUMN heat_score INTEGER NOT NULL DEFAULT 0",
        "dedupe_key": "ALTER TABLE items ADD COLUMN dedupe_key VARCHAR(128) NOT NULL DEFAULT ''",
    }

    statements = [ddl for name, ddl in missing_columns.items() if name not in existing_columns]
    if not statements:
        return

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
        connection.execute(
            text(
                """
                UPDATE items
                SET
                    title_en = CASE WHEN title_en = '' THEN title ELSE title_en END,
                    title_zh = CASE WHEN title_zh = '' THEN COALESCE(title_en, title) ELSE title_zh END,
                    summary_en = CASE WHEN summary_en = '' THEN summary ELSE summary_en END,
                    summary_zh = CASE WHEN summary_zh = '' THEN COALESCE(summary_en, summary) ELSE summary_zh END,
                    heat_score = CASE WHEN heat_score = 0 THEN COALESCE(score, 0) ELSE heat_score END,
                    dedupe_key = CASE WHEN dedupe_key = '' THEN id ELSE dedupe_key END
                """
            )
        )


def _sync_daily_digests_schema(engine: Engine) -> None:
    inspector = inspect(engine)
    if "daily_digests" not in inspector.get_table_names():
        return

    existing_columns = {column["name"] for column in inspector.get_columns("daily_digests")}
    if "item_ids" in existing_columns:
        return

    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE daily_digests ADD COLUMN item_ids TEXT NOT NULL DEFAULT ''"))


def init_db() -> None:
    # 导入模型让 metadata 感知到所有表，保持 create_all 可用。
    import app.models  # noqa: F401

    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    _sync_legacy_items_schema(engine)
    _sync_daily_digests_schema(engine)


def reset_db_state() -> None:
    global _engine, _session_factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None
