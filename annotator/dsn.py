"""Database URL helpers without model dependencies."""


def asyncpg_dsn(database_url: str) -> str:
    """Convert SQLAlchemy PostgreSQL URLs to asyncpg DSNs."""
    if database_url.startswith("postgresql+asyncpg://"):
        return "postgresql://" + database_url[len("postgresql+asyncpg://") :]
    if database_url.startswith("postgres+asyncpg://"):
        return "postgresql://" + database_url[len("postgres+asyncpg://") :]
    return database_url
