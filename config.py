"""Standalone annotator configuration."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "")


settings = Settings()

if not settings.database_url:
    raise RuntimeError("DATABASE_URL must be set for the annotator")
