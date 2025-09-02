from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine.url import make_url, URL
from sqlalchemy.exc import SQLAlchemyError

from .config import settings

# Engine and SessionLocal setup
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False,
    future=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def ensure_database_exists():
    """Ensure the MySQL database exists. Creates it with utf8mb4 if missing."""
    url = make_url(settings.database_url)
    # Connect to server without DB
    server_url = URL.create(
        drivername=url.drivername,
        username=url.username,
        password=url.password,
        host=url.host,
        port=url.port,
        database=None,
        query={"charset": "utf8mb4"},
    )
    server_engine = create_engine(server_url, pool_pre_ping=True, future=True)
    db_name = settings.db_name
    with server_engine.connect() as conn:
        conn.execute(text(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        ))
        conn.commit()


def test_mysql_connection():
    """
    Test connectivity to MySQL server and specific database using current settings.
    Returns a dict with server_ok, db_ok, and error messages if any.
    """
    result = {
        "server_ok": False,
        "db_ok": False,
        "server_error": None,
        "db_error": None,
    }

    url = make_url(settings.database_url)
    server_url = URL.create(
        drivername=url.drivername,
        username=url.username,
        password=url.password,
        host=url.host,
        port=url.port,
        database=None,
        query={"charset": "utf8mb4"},
    )
    try:
        server_engine = create_engine(server_url, pool_pre_ping=True, future=True)
        with server_engine.connect() as _:
            pass
        result["server_ok"] = True
    except SQLAlchemyError as e:
        result["server_error"] = str(e)
        return result

    # If server is OK, try DB connection via main engine
    try:
        with engine.connect() as _:
            pass
        result["db_ok"] = True
    except SQLAlchemyError as e:
        result["db_error"] = str(e)

    return result


def init_db():
    """Create all tables if not exist."""
    # Import models inside to avoid circular imports
    from . import models  # noqa: F401

    models.Base.metadata.create_all(bind=engine)
    _apply_migrations()


def _apply_migrations():
    """Apply lightweight, idempotent migrations for existing databases.
    Currently ensures the 'email' column exists on 'users' for older installs.
    """
    try:
        url = make_url(settings.database_url)
        db_name = url.database
        with engine.connect() as conn:
            # Check if users table has email column
            has_email = False
            try:
                result = conn.execute(text(
                    """
                    SELECT COUNT(*) AS cnt
                    FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = :db
                      AND TABLE_NAME = 'users'
                      AND COLUMN_NAME = 'email'
                    """
                ), {"db": db_name}).scalar()
                has_email = bool(result)
            except Exception:
                # information_schema may be unavailable on non-MySQL backends; skip safely
                has_email = True

            if not has_email:
                # Add as NULLable first to avoid failing when existing rows have no value
                conn.execute(text("ALTER TABLE users ADD COLUMN email VARCHAR(50) NULL"))
                # Add a non-unique index to speed up lookups (uniqueness enforced at app layer for now)
                try:
                    conn.execute(text("CREATE INDEX idx_users_email ON users (email)"))
                except Exception:
                    pass
                conn.commit()
    except Exception:
        # Never hard-fail on optional migrations; app can still run
        pass
