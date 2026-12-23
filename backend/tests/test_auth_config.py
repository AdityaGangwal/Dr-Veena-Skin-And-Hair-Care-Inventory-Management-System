import pytest

from pydantic import ValidationError

from app.core.config import Settings


TEST_SECRET = "0123456789abcdef" * 4


@pytest.fixture
def settings_factory(monkeypatch):
    """Create isolated settings without reading local .env."""

    for name in Settings.model_fields:
        monkeypatch.delenv(name, raising=False)

    def create(**overrides):
        values = {
            "APP_ENV": "testing",
            "DEBUG": False,
            "DATABASE_URL_UNPOOLED": (
                "postgresql://test:test@localhost/test"
            ),
            "AUTH_RATE_LIMIT_SECRET": TEST_SECRET,
        }

        values.update(overrides)

        return Settings(
            _env_file=None,
            **values,
        )

    return create


def test_default_account_limit(settings_factory):
    settings = settings_factory()

    assert settings.AUTH_ACCOUNT_MAX_FAILURES == 5


def test_default_ip_limit(settings_factory):
    settings = settings_factory()

    assert settings.AUTH_IP_MAX_FAILURES == 20


def test_default_rate_limit_window(settings_factory):
    settings = settings_factory()

    assert settings.AUTH_RATE_LIMIT_WINDOW_SECONDS == 900


def test_default_rate_limit_block(settings_factory):
    settings = settings_factory()

    assert settings.AUTH_RATE_LIMIT_BLOCK_SECONDS == 900


def test_default_concurrent_checks(settings_factory):
    settings = settings_factory()

    assert settings.AUTH_MAX_CONCURRENT_PASSWORD_CHECKS == 4


def test_valid_rate_limit_secret(settings_factory):
    settings = settings_factory()

    assert len(
        settings.AUTH_RATE_LIMIT_SECRET.get_secret_value()
    ) == 64


def test_secret_masked(settings_factory):
    settings = settings_factory()

    assert TEST_SECRET not in repr(settings)


@pytest.mark.parametrize(
    "secret",
    [
        "",
        "short-secret",
        "a" * 63,
        "a" * 65,
        "z" * 64,
        "0" * 64,
        "a" * 64,
    ],
)
def test_invalid_secret_rejected(
    settings_factory,
    secret,
):
    with pytest.raises(ValidationError):
        settings_factory(
            AUTH_RATE_LIMIT_SECRET=secret,
        )


def test_missing_secret_rejected(settings_factory):
    with pytest.raises(ValidationError):
        settings_factory(
            AUTH_RATE_LIMIT_SECRET=None,
        )


def test_development_cookie_name(settings_factory):
    settings = settings_factory(
        APP_ENV="development",
    )

    assert settings.AUTH_COOKIE_NAME == "veena_session"


def test_development_cookie_not_secure(settings_factory):
    settings = settings_factory(
        APP_ENV="development",
    )

    assert settings.AUTH_COOKIE_SECURE is False


def test_production_cookie_name(settings_factory):
    settings = settings_factory(
        APP_ENV="production",
        AUTH_ALLOWED_ORIGIN="https://example.com",
    )

    assert settings.AUTH_COOKIE_NAME == (
        "__Host-veena_session"
    )


def test_production_cookie_secure(settings_factory):
    settings = settings_factory(
        APP_ENV="production",
        AUTH_ALLOWED_ORIGIN="https://example.com",
    )

    assert settings.AUTH_COOKIE_SECURE is True


def test_https_development_cookie_secure(settings_factory):
    settings = settings_factory(
        APP_ENV="development",
        AUTH_ALLOWED_ORIGIN="https://localhost:3000",
    )

    assert settings.AUTH_COOKIE_SECURE is True
    assert settings.AUTH_COOKIE_NAME == (
        "__Host-veena_session"
    )


def test_production_http_rejected(settings_factory):
    with pytest.raises(ValidationError):
        settings_factory(
            APP_ENV="production",
            AUTH_ALLOWED_ORIGIN="http://example.com",
        )


def test_production_debug_rejected(settings_factory):
    with pytest.raises(ValidationError):
        settings_factory(
            APP_ENV="production",
            DEBUG=True,
            AUTH_ALLOWED_ORIGIN="https://example.com",
        )


@pytest.mark.parametrize(
    "origin",
    [
        "",
        "*",
        "localhost:3000",
        "ftp://example.com",
        "http://",
        "http://localhost:3000/",
        "https://example.com/login",
        "https://example.com?query=value",
        "https://example.com#fragment",
        "https://user:password@example.com",
        "http://localhost:99999",
        "http://localhost:abc",
        "https://example.com:443",
        "https://EXAMPLE.COM",
        "https://example.com?",
        "http://localhost:0",
    ],
)
def test_invalid_origin_rejected(
    settings_factory,
    origin,
):
    with pytest.raises(ValidationError):
        settings_factory(
            AUTH_ALLOWED_ORIGIN=origin,
        )


@pytest.mark.parametrize(
    "origin",
    [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://example.com",
        "https://example.com:8443",
        "http://[::1]:3000",
    ],
)
def test_valid_origin_accepted(
    settings_factory,
    origin,
):
    settings = settings_factory(
        AUTH_ALLOWED_ORIGIN=origin,
    )

    assert settings.AUTH_ALLOWED_ORIGIN == origin


@pytest.mark.parametrize(
    "field,value",
    [
        ("AUTH_ACCOUNT_MAX_FAILURES", 0),
        ("AUTH_ACCOUNT_MAX_FAILURES", 101),
        ("AUTH_IP_MAX_FAILURES", 0),
        ("AUTH_IP_MAX_FAILURES", 1001),
        ("AUTH_RATE_LIMIT_WINDOW_SECONDS", 59),
        ("AUTH_RATE_LIMIT_WINDOW_SECONDS", 86401),
        ("AUTH_RATE_LIMIT_BLOCK_SECONDS", 59),
        ("AUTH_RATE_LIMIT_BLOCK_SECONDS", 86401),
        ("AUTH_MAX_CONCURRENT_PASSWORD_CHECKS", 0),
        ("AUTH_MAX_CONCURRENT_PASSWORD_CHECKS", 17),
    ],
)
def test_invalid_numeric_configuration(
    settings_factory,
    field,
    value,
):
    with pytest.raises(ValidationError):
        settings_factory(
            **{field: value}
        )


def test_rate_limit_configuration_overrides(
    settings_factory,
):
    settings = settings_factory(
        AUTH_ACCOUNT_MAX_FAILURES=3,
        AUTH_IP_MAX_FAILURES=10,
        AUTH_RATE_LIMIT_WINDOW_SECONDS=600,
        AUTH_RATE_LIMIT_BLOCK_SECONDS=1200,
        AUTH_MAX_CONCURRENT_PASSWORD_CHECKS=2,
    )

    assert settings.AUTH_ACCOUNT_MAX_FAILURES == 3
    assert settings.AUTH_IP_MAX_FAILURES == 10
    assert settings.AUTH_RATE_LIMIT_WINDOW_SECONDS == 600
    assert settings.AUTH_RATE_LIMIT_BLOCK_SECONDS == 1200
    assert settings.AUTH_MAX_CONCURRENT_PASSWORD_CHECKS == 2
