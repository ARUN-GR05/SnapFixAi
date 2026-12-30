import os
import tempfile

os.environ.setdefault("JWT_SECRET", "test-secret-that-is-at-least-32-bytes-long")
os.environ.setdefault("OPENAI_API_KEY", "")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{tempfile.mkdtemp()}/test_db.db")

import psycopg
from database.db import engine_kwargs, normalize_database_url


def test_psycopg_driver_installed():
    assert psycopg.__version__


def test_normalize_database_url():
    assert (
        normalize_database_url("postgresql://postgres.ref:pw@aws-0-ap-south-1.pooler.supabase.com:5432/postgres")
        == "postgresql+psycopg://postgres.ref:pw@aws-0-ap-south-1.pooler.supabase.com:5432/postgres"
    )
    assert (
        normalize_database_url("postgres://postgres.ref:pw@host:6543/postgres")
        == "postgresql+psycopg://postgres.ref:pw@host:6543/postgres"
    )
    assert normalize_database_url("sqlite:///data/snapfix.db") == "sqlite:///data/snapfix.db"


def test_engine_kwargs_per_dialect():
    assert engine_kwargs("sqlite:///data/snapfix.db") == {"connect_args": {"check_same_thread": False}}
    pg = engine_kwargs("postgresql+psycopg://user:pw@host:6543/postgres")
    assert pg["pool_pre_ping"] is True
    assert pg["pool_recycle"] == 300
    assert pg["connect_args"] == {"prepare_threshold": None}
