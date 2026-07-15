from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    app_name: str = "Carbon Lens AI"
    environment: str = os.getenv("ENVIRONMENT", "local")
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://carbonlens:carbonlens@localhost:5432/carbonlens",
    )
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    api_key_salt: str = os.getenv("API_KEY_SALT", "local-dev-salt")
    public_rate_limit_per_hour: int = int(os.getenv("PUBLIC_RATE_LIMIT_PER_HOUR", "100"))
    authenticated_rate_limit_per_hour: int = int(os.getenv("AUTH_RATE_LIMIT_PER_HOUR", "1000"))
    project_root: Path = Path(__file__).resolve().parents[3]


settings = Settings()

