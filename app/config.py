"""
Application configuration.

All secrets and environment-specific values are loaded from environment
variables (via a local .env file in development) instead of being
hardcoded — this is the #1 fix over the original prototype.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    db_path: str = os.getenv("DB_PATH", "data/products.db")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    def validate(self) -> None:
        if not self.groq_api_key:
            raise EnvironmentError(
                "GROQ_API_KEY is not set. Copy .env.example to .env and add your key."
            )


settings = Settings()
