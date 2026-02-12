"""
Configuration settings for the Signal Transceiver application.
Uses Pydantic Settings for environment variable management.
"""
import os
import re
import secrets
from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


# ---------------------------------------------------------------------------
# Auto-generate .env from .env.example when it doesn't exist
# ---------------------------------------------------------------------------

# Fields whose values should be replaced with secure random strings
_AUTO_GENERATE_KEYS = {
    "SECRET_KEY",
    "ADMIN_API_KEY",
}


def _generate_secret(length: int = 48) -> str:
    """Generate a URL-safe random secret string."""
    return secrets.token_urlsafe(length)


def ensure_env_file(
    env_path: str = ".env",
    example_path: str = ".env.example",
) -> None:
    """
    If .env does not exist, create it from .env.example with auto-generated
    secrets for sensitive fields (SECRET_KEY, ADMIN_API_KEY, etc.).
    """
    project_root = Path(__file__).resolve().parent.parent.parent
    env_file = project_root / env_path
    example_file = project_root / example_path

    if env_file.exists():
        return

    if not example_file.exists():
        # No template available – nothing we can do
        return

    lines: list[str] = []
    with open(example_file, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            # Skip comments and blank lines – keep as-is
            if not stripped or stripped.startswith("#"):
                lines.append(line)
                continue

            # Parse KEY=VALUE
            match = re.match(r"^([A-Z_][A-Z0-9_]*)=(.*)", stripped)
            if match:
                key, value = match.group(1), match.group(2)
                if key in _AUTO_GENERATE_KEYS:
                    value = _generate_secret()
                lines.append(f"{key}={value}\n")
            else:
                lines.append(line)

    with open(env_file, "w", encoding="utf-8") as f:
        f.writelines(lines)

    print(f"✅ 已自动创建 {env_file}")
    print(f"   SECRET_KEY 和 ADMIN_API_KEY 已生成随机安全字符串")
    print(f"   如需修改其他配置，请直接编辑 {env_file}")


# Run before Settings is instantiated
ensure_env_file()


# ---------------------------------------------------------------------------
# Pydantic Settings
# ---------------------------------------------------------------------------


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = Field(default="Signal Transceiver", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    secret_key: str = Field(default="your-super-secret-key", env="SECRET_KEY")

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/app.db",
        env="DATABASE_URL"
    )

    # API Settings
    api_v1_prefix: str = Field(default="/api/v1", env="API_V1_PREFIX")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # Admin Settings
    admin_api_key: str = Field(default="admin-secret-key", env="ADMIN_API_KEY")

    # CORS Settings
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        env="CORS_ORIGINS"
    )

    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/app.log", env="LOG_FILE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
