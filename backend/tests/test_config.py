import pytest

from app.core.config import Settings, WeakDatabasePasswordError, check_database_password

STRONG = "9f2c41d0a7e3b85c6d1e4f70a2b93c58"


def url(password: str | None) -> str:
    auth = "app" if password is None else f"app:{password}"
    return f"postgresql+psycopg://{auth}@localhost:5432/db"


@pytest.mark.parametrize(
    "password",
    [None, "", "short", "change-me-change-me-123", "MyPostgresPassword2026", "qytrexqytrexqytrex"],
)
def test_weak_passwords_are_refused(password):
    with pytest.raises(WeakDatabasePasswordError):
        check_database_password(url(password), label="DATABASE_URL")


def test_strong_password_is_accepted():
    check_database_password(url(STRONG), label="DATABASE_URL")


def test_settings_refuse_weak_password_outside_test_env():
    with pytest.raises(ValueError, match="trop court"):
        Settings(app_env="development", database_url=url("qytrex"))


def test_settings_check_migration_url_too():
    with pytest.raises(ValueError, match="MIGRATION_DATABASE_URL"):
        Settings(
            app_env="production",
            database_url=url(STRONG),
            migration_database_url=url("change-me"),
        )


def test_database_url_is_mandatory(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValueError):
        Settings(_env_file=None)


def test_migrations_fall_back_to_database_url():
    s = Settings(app_env="test", database_url=url("x"))
    assert s.migrations_url == s.database_url
