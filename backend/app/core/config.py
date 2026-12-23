"""Centralized application configuration."""

import re

from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import (
    Field,
    SecretStr,
    field_validator,
    model_validator,
)

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application and security configuration."""

    # Application configuration

    APP_NAME: str = "Veena Business OS API"
    APP_VERSION: str = "0.1.0"

    APP_ENV: Literal[
        "development",
        "testing",
        "production",
    ] = "development"

    DEBUG: bool = False

    # Database configuration

    DATABASE_URL_UNPOOLED: SecretStr

    # Authentication configuration

    AUTH_ALLOWED_ORIGIN: str = "http://localhost:3000"

    AUTH_RATE_LIMIT_SECRET: SecretStr

    AUTH_ACCOUNT_MAX_FAILURES: int = Field(
        default=5,
        ge=1,
        le=100,
    )

    AUTH_IP_MAX_FAILURES: int = Field(
        default=20,
        ge=1,
        le=1000,
    )

    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = Field(
        default=900,
        ge=60,
        le=86400,
    )

    AUTH_RATE_LIMIT_BLOCK_SECONDS: int = Field(
        default=900,
        ge=60,
        le=86400,
    )

    AUTH_MAX_CONCURRENT_PASSWORD_CHECKS: int = Field(
        default=4,
        ge=1,
        le=16,
    )

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        hide_input_in_errors=True,
    )

    @field_validator("AUTH_RATE_LIMIT_SECRET")
    @classmethod
    def validate_rate_limit_secret(
        cls,
        value: SecretStr,
    ) -> SecretStr:
        """Require a 32-byte hexadecimal secret."""

        secret = value.get_secret_value()

        if re.fullmatch(
            r"[0-9a-fA-F]{64}",
            secret,
        ) is None:
            raise ValueError(
                "AUTH_RATE_LIMIT_SECRET must contain "
                "64 hexadecimal characters."
            )

        if len(set(secret.lower())) == 1:
            raise ValueError(
                "AUTH_RATE_LIMIT_SECRET must not "
                "be a repeated character."
            )

        return value

    @field_validator("AUTH_ALLOWED_ORIGIN")
    @classmethod
    def validate_allowed_origin(
        cls,
        value: str,
    ) -> str:
        """Require a valid HTTP or HTTPS origin."""

        if (
            not value
            or not value.isascii()
            or any(
                character.isspace()
                or ord(character) < 32
                or ord(character) == 127
                for character in value
            )
            or "\\" in value
        ):
            raise ValueError(
                "Invalid authentication origin."
            )

        try:
            parsed = urlsplit(value)
            port = parsed.port

        except ValueError:
            raise ValueError(
                "Invalid authentication origin."
            ) from None

        if parsed.scheme not in {"http", "https"}:
            raise ValueError(
                "Authentication origin must use "
                "HTTP or HTTPS."
            )

        if (
            not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path
            or parsed.query
            or parsed.fragment
            or "?" in value
            or "#" in value
        ):
            raise ValueError(
                "Authentication origin must contain "
                "only scheme, hostname and optional port."
            )

        if port is not None and port == 0:
            raise ValueError(
                "Authentication origin port is invalid."
            )

        hostname = parsed.hostname.lower()

        if ":" in hostname:
            hostname = f"[{hostname}]"

        default_port = (
            443 if parsed.scheme == "https" else 80
        )

        if port is not None and port != default_port:
            hostname = f"{hostname}:{port}"

        canonical_origin = (
            f"{parsed.scheme}://{hostname}"
        )

        if value != canonical_origin:
            raise ValueError(
                "Authentication origin must use "
                "canonical browser origin format."
            )

        return canonical_origin

    @model_validator(mode="after")
    def validate_environment_security(self):
        """Enforce minimum production security settings."""

        if self.APP_ENV == "production":

            if self.DEBUG:
                raise ValueError(
                    "DEBUG must be disabled in production."
                )

            if not self.AUTH_ALLOWED_ORIGIN.startswith(
                "https://"
            ):
                raise ValueError(
                    "Production authentication "
                    "requires an HTTPS origin."
                )

        return self

    @property
    def AUTH_COOKIE_SECURE(self) -> bool:
        """Require secure cookies in production or HTTPS."""

        return (
            self.APP_ENV == "production"
            or self.AUTH_ALLOWED_ORIGIN.startswith(
                "https://"
            )
        )

    @property
    def AUTH_COOKIE_NAME(self) -> str:
        """Return the environment-specific cookie name."""

        if self.AUTH_COOKIE_SECURE:
            return "__Host-veena_session"

        return "veena_session"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
