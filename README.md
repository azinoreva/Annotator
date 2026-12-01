# NULL Annotator — standalone NLP instance

This is the standalone, PostgreSQL-triggered annotation process used by NULL KIB. It is a separate application: no Ollama, no FastAPI dashboard, no SQLite queue, no aggregator SSE polling, and no code running inside NULL KIB workers.

It writes directly to the same PostgreSQL database as NULL KIB.

## Flow

1. NULL KIB inserts a new update and emits `pg_notify('symbiote_update_created', update_id)`.
2. This process LISTENs on `symbiote_update_created`.
3. It fetches `updates.text` and classifies it with `sentence-transformers/all-MiniLM-L6-v2`.
4. It writes:
   - `updates.annotated = TRUE`
   - `updates.annotations` as a JSON list of `Annotations` objects
   - model-assigned category into `update_categories` with `ON CONFLICT DO NOTHING`
5. It emits `pg_notify('null_annotation_done', update_id)` so NULL KIB API workers refresh feed caches.
6. On startup it reconciles all unannotated rows; failed rows are requeued; PostgreSQL connection loss triggers reconnect.

## Annotation shape

`updates.annotations` is:

```json
[
  {
    "category": "politics",
    "safety": {
      "name": "graphic violence and gore",
      "intensity_percent": 75,
      "context": "unclear"
    }
  }
]
```

- `category` is a `Categories` value.
- `safety.name` is a `FlagsEnum` value.
- `safety.context` is a `ContentContext` value.
- Only flags above `ANNOTATOR_SAFETY_THRESHOLD` are written.

## Requirements

- Python 3.11+
- PostgreSQL reachable from this process
- Pre-populated SentenceTransformer model cache for offline production

Install:

```bash
python -m venv venv
. venv/bin/activate
pip install -r requirements.txt
```

## Environment

Create `/etc/null-annotator.env` with mode `0600`.

Required:

```bash
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/null
```

Optional:

```bash
ANNOTATOR_MODEL=sentence-transformers/all-MiniLM-L6-v2
ANNOTATOR_MODEL_CACHE=/var/cache/null-annotator/hf
ANNOTATOR_LOCAL_FILES_ONLY=true
ANNOTATOR_RECONCILE_LIMIT=500
ANNOTATOR_RECONNECT_SECONDS=2
ANNOTATOR_SAFETY_THRESHOLD=0.42
ANNOTATOR_SAFETY_CONTEXT=unclear
LOG_LEVEL=INFO
```

For offline production, pre-populate `ANNOTATOR_MODEL_CACHE` and set `ANNOTATOR_LOCAL_FILES_ONLY=true`.

## Run

```bash
python main.py
```

or:

```bash
python -m annotator
```

## systemd

```bash
sudo useradd --system --home /opt/null-annotator --shell /usr/sbin/nologin null-annotator
sudo mkdir -p /opt/null-annotator /var/cache/null-annotator/hf
sudo cp -r . /opt/null-annotator/
sudo chown -R null-annotator:null-annotator /opt/null-annotator /var/cache/null-annotator
sudo chmod 0600 /etc/null-annotator.env
sudo cp deploy/systemd/null-annotator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now null-annotator.service
sudo systemctl status null-annotator.service
journalctl -u null-annotator.service -f
```

## Layout

```text
main.py                 process entrypoint
config.py               environment config
app_models.py           Categories / FlagsEnum / ContentContext / Annotations
annotator/
  service.py            LISTEN/NOTIFY + DB transaction + classification
  null_filter.py        copied NullFilterEngine
  taxonomy.py           78 categories / 312 topics
  constants.py          channel names
  dsn.py                SQLAlchemy URL -> asyncpg DSN
deploy/systemd/         systemd unit
```

Legacy Ollama/SQLite files (`worker.py`, `routes/`, `models/`, `config.json`, `annotator.sqlite`, etc.) are no longer used by this application. They were left in place to avoid deleting existing local work; the production entrypoint is `main.py`.
