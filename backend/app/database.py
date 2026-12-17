from __future__ import annotations

import json
import os
import ssl
from collections.abc import Generator
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool


load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)


class Base(DeclarativeBase):
    pass


def _database_url():
    raw = os.environ.get("DATABASE_URL")
    if not raw:
        raise RuntimeError("DATABASE_URL is required to start MeterMate.")
    url = make_url(raw)
    if url.drivername == "mysql":
        url = url.set(drivername="mysql+pymysql")
    return url


def _create_engine():
    url = _database_url()
    options: dict = {"pool_pre_ping": True, "pool_recycle": 240}

    if url.get_backend_name() == "mysql":
        query = dict(url.query)
        tls_option = query.pop("ssl", None)
        require_tls = os.environ.get("DB_SSL_REQUIRED", "").lower() in {"1", "true", "yes"}
        # The platform DSN expresses Node-style TLS as {"rejectUnauthorized":true}.
        # PyMySQL accepts an SSLContext; use the system trust store and verify the
        # certificate/hostname rather than forwarding that driver-specific option.
        if tls_option is not None:
            try:
                tls_config = json.loads(str(tls_option))
            except (TypeError, ValueError):
                tls_config = {"rejectUnauthorized": True}
            if tls_config.get("rejectUnauthorized", True) is False:
                raise RuntimeError("MeterMate requires verified TLS for the managed database.")
            require_tls = True
        if require_tls:
            options["connect_args"] = {"ssl": ssl.create_default_context()}
        options.update({"pool_size": 5, "max_overflow": 2, "pool_timeout": 30})
        url = url.set(query=query)
    elif url.get_backend_name() == "sqlite":
        options["connect_args"] = {"check_same_thread": False}
        if url.database in (None, "", ":memory:"):
            options["poolclass"] = StaticPool
    return create_engine(url, **options)


engine = _create_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
