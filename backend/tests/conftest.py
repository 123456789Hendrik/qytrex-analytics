"""Les tests tournent sur une vraie base PostgreSQL de test (TEST_DATABASE_URL).

Le schéma est construit par les migrations Alembic elles-mêmes, ce qui teste aussi les migrations.
"""

import os
from pathlib import Path

import pytest

TEST_DB = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://qytrex:qytrex@localhost:5432/qytrex_test"
)
os.environ["DATABASE_URL"] = TEST_DB
os.environ["APP_ENV"] = "test"

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parent.parent


def _alembic_config() -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    return cfg


@pytest.fixture(scope="session")
def alembic_cfg() -> Config:
    return _alembic_config()


@pytest.fixture(scope="session", autouse=True)
def migrated_db(alembic_cfg):
    command.downgrade(alembic_cfg, "base")
    command.upgrade(alembic_cfg, "head")
    yield
    command.downgrade(alembic_cfg, "base")


@pytest.fixture()
def client() -> TestClient:
    from app.main import app

    return TestClient(app)
