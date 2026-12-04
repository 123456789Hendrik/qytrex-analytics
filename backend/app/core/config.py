"""Configuration de l'application, lue depuis les variables d'environnement.

Aucun identifiant n'a de valeur par défaut ici : DATABASE_URL est obligatoire, et un mot de passe
faible est refusé au démarrage (sauf APP_ENV=test, pour les bases de test jetables).
"""

from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

MIN_PASSWORD_LENGTH = 16
FORBIDDEN_PASSWORD_FRAGMENTS = ("change-me", "changeme", "password", "qytrex", "postgres")


class WeakDatabasePasswordError(ValueError):
    pass


def check_database_password(url: str, *, label: str) -> None:
    """Refuse une URL sans mot de passe, ou avec un mot de passe court ou évident."""
    password = make_url(url).password or ""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise WeakDatabasePasswordError(
            f"{label} : mot de passe absent ou trop court"
            f" (minimum {MIN_PASSWORD_LENGTH} caractères)."
            " Générez-en un avec : openssl rand -hex 24"
        )
    lowered = password.lower()
    if any(fragment in lowered for fragment in FORBIDDEN_PASSWORD_FRAGMENTS):
        raise WeakDatabasePasswordError(f"{label} : mot de passe trop prévisible.")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Qytrex Analytics API"
    app_version: str = "0.1.0"
    app_env: str = Field(default="development", description="development | test | production")

    # Compte applicatif à droits limités : lecture/écriture des données, schéma non modifiable.
    database_url: str = Field(description="URL SQLAlchemy du compte applicatif")
    # Compte propriétaire du schéma, utilisé uniquement par les migrations Alembic.
    # S'il est absent, les migrations utilisent DATABASE_URL (cas des bases de test).
    migration_database_url: str | None = None

    # Origines autorisées pour le frontend, séparées par des virgules.
    cors_origins: str = "http://localhost:3000"

    @model_validator(mode="after")
    def _reject_weak_passwords(self) -> "Settings":
        if self.app_env != "test":
            check_database_password(self.database_url, label="DATABASE_URL")
            if self.migration_database_url:
                check_database_password(self.migration_database_url, label="MIGRATION_DATABASE_URL")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def migrations_url(self) -> str:
        return self.migration_database_url or self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  (valeurs lues dans l'environnement)
