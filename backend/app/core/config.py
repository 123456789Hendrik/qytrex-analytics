"""Configuration de l'application, lue depuis les variables d'environnement.

Aucune valeur secrète n'a de défaut ici : les secrets viennent exclusivement de l'environnement.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Qytrex Analytics API"
    app_version: str = "0.1.0"
    app_env: str = Field(default="development", description="development | test | production")

    database_url: str = Field(
        default="postgresql+psycopg://qytrex:qytrex@localhost:5432/qytrex",
        description="URL SQLAlchemy de la base PostgreSQL",
    )

    # Origines autorisées pour le frontend, séparées par des virgules.
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
