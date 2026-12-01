"""Standalone NULL Annotator process.

NLP-only.
Triggered by PostgreSQL LISTEN/NOTIFY on NULL KIB's
symbiote_update_created channel.

Run:
    python main.py
"""

from annotator.service import main


if __name__ == "__main__":
    main()
