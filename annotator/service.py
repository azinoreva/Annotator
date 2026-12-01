"""Standalone PostgreSQL-triggered NULL KIB annotator.

This module is intentionally not imported by app.main and is not a FastAPI app.
Run it as a separate process:

    python -m annotator

It LISTENs on PostgreSQL symbiote_update_created, annotates one update at a
time, preserves user-entered update_categories, and adds model-assigned tags
with ON CONFLICT DO NOTHING. It never deletes posts. After a successful commit
it emits null_annotation_done so API workers can refresh feed caches.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os

import asyncpg

from annotator.constants import DONE_CHANNEL, SOURCE_CHANNEL
from annotator.dsn import asyncpg_dsn
from annotator.null_filter import Classification, NullFilterEngine
from annotator.taxonomy import NULL_EXCLUSION_CONCEPTS, NULL_KIB_TAXONOMY
from app_models import Categories, ContentContext, FlagsEnum
from config import settings

logger = logging.getLogger("null_kib.annotator")

MODEL_NAME = os.getenv("ANNOTATOR_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
SAFETY_THRESHOLD = float(os.getenv("ANNOTATOR_SAFETY_THRESHOLD", "0.42"))
SAFETY_CONTEXT = os.getenv("ANNOTATOR_SAFETY_CONTEXT", ContentContext.UNCLEAR.value)
if SAFETY_CONTEXT not in {context.value for context in ContentContext}:
    SAFETY_CONTEXT = ContentContext.UNCLEAR.value

FLAG_BY_CONCEPT_ID = {
    flag.name.lower(): flag for flag in FlagsEnum
}

SELECT_UPDATE_SQL = """
SELECT update_id, user_id, text, annotated
FROM updates
WHERE update_id = $1
"""

SELECT_UNANNOTATED_SQL = """
SELECT seq, update_id
FROM updates
WHERE seq > $1
  AND NOT COALESCE(annotated, FALSE)
ORDER BY seq
LIMIT $2
"""

UPDATE_ANNOTATION_SQL = """
UPDATE updates
SET annotated = TRUE,
    annotations = $1::json
WHERE update_id = $2
  AND NOT COALESCE(annotated, FALSE)
RETURNING update_id
"""

INSERT_CATEGORY_SQL = """
INSERT INTO update_categories (update_id, category)
VALUES ($1, $2)
ON CONFLICT DO NOTHING
"""

NOTIFY_DONE_SQL = "SELECT pg_notify($1, $2)"


def valid_kib_category(category: str) -> str | None:
    """Return a valid NULL KIB Categories value, or None for unknown labels."""
    try:
        return Categories(category).value
    except ValueError:
        return None


def annotations_payload(
    classification: Classification | None,
    *,
    empty: bool = False,
) -> list[dict]:
    """Build only the Annotations entries the client contract expects.

    Each entry is {"category": Categories value, "safety": Flag}. Safety names
    are FlagsEnum values. Only FlagsEnum concepts above the threshold are
    included; no scores, model metadata, or unused fields are stored.
    """
    if empty or classification is None:
        return []

    category = valid_kib_category(classification.category)
    if category is None:
        return []

    annotations: list[dict] = []
    for concept_id, score in classification.exclusion_scores.items():
        flag = FLAG_BY_CONCEPT_ID.get(concept_id)
        if flag is None or float(score) < SAFETY_THRESHOLD:
            continue
        annotations.append(
            {
                "category": category,
                "safety": {
                    "name": flag.value,
                    "intensity_percent": max(0, min(100, round(float(score) * 100))),
                    "context": SAFETY_CONTEXT,
                },
            }
        )
    return annotations


def build_engine() -> NullFilterEngine:
    """Load the sentence model once for the lifetime of this process."""
    from sentence_transformers import SentenceTransformer

    local_only = os.getenv("ANNOTATOR_LOCAL_FILES_ONLY", "false").lower() == "true"
    cache_folder = os.getenv("ANNOTATOR_MODEL_CACHE") or None
    model = SentenceTransformer(
        MODEL_NAME,
        cache_folder=cache_folder,
        local_files_only=local_only,
    )
    return NullFilterEngine(
        model=model,
        taxonomy=NULL_KIB_TAXONOMY,
        exclusion_concepts=NULL_EXCLUSION_CONCEPTS,
    )


async def annotate_update(
    conn: asyncpg.Connection,
    update_id: str,
    engine: NullFilterEngine,
) -> bool:
    """Annotate one update. Returns True if this process committed a change."""
    if not update_id:
        return False

    row = await conn.fetchrow(SELECT_UPDATE_SQL, update_id)
    if row is None or row["annotated"]:
        return False

    text = (row["text"] or "").strip()
    classification: Classification | None = None
    empty = not text

    if not empty:
        try:
            classification = engine.classify(text)
        except ValueError:
            # Never poison the queue on content the model cannot classify.
            empty = True
            classification = None

    annotations = annotations_payload(classification, empty=empty)
    annotations_json = json.dumps(annotations, separators=(",", ":"), ensure_ascii=False)
    kib_category = valid_kib_category(classification.category) if classification is not None else None

    async with conn.transaction():
        updated = await conn.fetchval(UPDATE_ANNOTATION_SQL, annotations_json, update_id)
        if updated is None:
            return False

        if kib_category is not None:
            await conn.execute(INSERT_CATEGORY_SQL, update_id, kib_category)

        # Inside the transaction: API listeners only see this after commit.
        await conn.execute(NOTIFY_DONE_SQL, DONE_CHANNEL, update_id)

    return True


async def reconcile_unannotated(
    conn: asyncpg.Connection,
    engine: NullFilterEngine,
    limit: int,
    queue: asyncio.Queue[str],
) -> None:
    """Catch all notifications missed while this process was down.

    Uses keyset pagination so the batch limit is a page size, not a total cap.
    Failed rows are queued for retry once the notification consumer starts.
    """
    last_seq = 0
    while True:
        rows = await conn.fetch(SELECT_UNANNOTATED_SQL, last_seq, limit)
        if not rows:
            return
        for row in rows:
            update_id = row["update_id"]
            last_seq = max(last_seq, int(row["seq"]))
            try:
                await annotate_update(conn, update_id, engine)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Failed to reconcile unannotated update_id=%s", update_id)
                queue.put_nowait(update_id)
        if len(rows) < limit:
            return


async def _consume(
    conn: asyncpg.Connection,
    engine: NullFilterEngine,
    queue: asyncio.Queue[str],
) -> None:
    while True:
        update_id = await queue.get()
        try:
            await annotate_update(conn, update_id, engine)
        except asyncio.CancelledError:
            raise
        except Exception:
            # Keep the separate service alive; retry transient DB/model failures.
            logger.exception("Failed to annotate update_id=%s; retrying", update_id)
            await asyncio.sleep(0.25)
            queue.put_nowait(update_id)
        finally:
            queue.task_done()


async def run() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    database_url = asyncpg_dsn(settings.database_url)
    batch_limit = int(os.getenv("ANNOTATOR_RECONCILE_LIMIT", "500"))
    reconnect_seconds = float(os.getenv("ANNOTATOR_RECONNECT_SECONDS", "2"))

    logger.info("Loading annotator model=%s", MODEL_NAME)
    engine = build_engine()

    while True:
        conn: asyncpg.Connection | None = None
        consume_task: asyncio.Task | None = None
        try:
            conn = await asyncpg.connect(database_url)
            queue: asyncio.Queue[str] = asyncio.Queue()
            connection_lost = asyncio.Event()

            def on_notify(
                _connection: asyncpg.Connection,
                _pid: int,
                _channel: str,
                payload: str,
            ) -> None:
                if payload:
                    queue.put_nowait(payload)

            def on_termination(_connection: asyncpg.Connection) -> None:
                connection_lost.set()

            await conn.add_listener(SOURCE_CHANNEL, on_notify)
            conn.add_termination_listener(on_termination)
            logger.info("LISTEN %s", SOURCE_CHANNEL)

            # Reconcile before consuming queued notifications on the same asyncpg
            # connection; asyncpg does not allow concurrent queries per connection.
            await reconcile_unannotated(conn, engine, batch_limit, queue)
            consume_task = asyncio.create_task(_consume(conn, engine, queue))

            # Reconnect immediately if PostgreSQL drops this connection.
            await connection_lost.wait()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Annotator database loop failed; reconnecting in %.2fs", reconnect_seconds)
            await asyncio.sleep(reconnect_seconds)
        finally:
            if consume_task is not None:
                consume_task.cancel()
                try:
                    await consume_task
                except asyncio.CancelledError:
                    pass
            if conn is not None:
                await conn.close()


def main() -> None:
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        logger.info("Annotator stopped")


if __name__ == "__main__":
    main()
