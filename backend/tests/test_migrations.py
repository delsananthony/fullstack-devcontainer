import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, inspect

from app.database import BACKEND_DIR


def alembic(database_url: str, *args: str) -> None:
    # A subprocess, because the app reads DATABASE_URL on import and Alembic's
    # logging setup would disable the app's loggers for other tests.
    result = subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=BACKEND_DIR,
        env=os.environ | {"DATABASE_URL": database_url},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def table_names(database_url: str) -> set[str]:
    engine = create_engine(database_url)
    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


def test_migrations_match_models_and_can_be_undone(tmp_path: Path):
    database_url = f"sqlite:///{tmp_path / 'test.db'}"

    alembic(database_url, "upgrade", "head")
    assert "todos" in table_names(database_url)

    # Fails if a model change has no migration.
    alembic(database_url, "check")

    alembic(database_url, "downgrade", "base")
    assert "todos" not in table_names(database_url)
