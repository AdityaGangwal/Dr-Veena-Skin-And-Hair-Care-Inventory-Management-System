"""Tests for administrative database safeguards."""

from types import SimpleNamespace

import pytest

from app.cli import safeguards


@pytest.fixture
def safe_environment(monkeypatch):

    settings = SimpleNamespace(
        APP_ENV="development"
    )

    url = SimpleNamespace(
        host=safeguards.EXPECTED_DEVELOPMENT_HOST,
        database=safeguards.EXPECTED_DATABASE_NAME,
    )

    engine = SimpleNamespace(url=url)

    monkeypatch.setattr(
        safeguards,
        "get_settings",
        lambda: settings,
    )

    monkeypatch.setattr(
        safeguards,
        "engine",
        engine,
    )

    return settings, url


def test_development_database_allowed(
    safe_environment,
):

    safeguards.require_development_database()


@pytest.mark.parametrize(
    "environment",
    ["production", "testing"],
)
def test_unsafe_environment_rejected(
    safe_environment,
    environment,
):

    settings, _ = safe_environment

    settings.APP_ENV = environment

    with pytest.raises(
        safeguards.UnsafeDatabaseError
    ):

        safeguards.require_development_database()


def test_unexpected_host_rejected(
    safe_environment,
):

    _, url = safe_environment

    url.host = "unexpected.example.com"

    with pytest.raises(
        safeguards.UnsafeDatabaseError
    ):

        safeguards.require_development_database()


def test_unexpected_database_rejected(
    safe_environment,
):

    _, url = safe_environment

    url.database = "unexpected_database"

    with pytest.raises(
        safeguards.UnsafeDatabaseError
    ):

        safeguards.require_development_database()