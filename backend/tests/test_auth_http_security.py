"""Tests for authentication cookies and HTTP security."""

from datetime import datetime, timedelta, timezone
from http.cookies import SimpleCookie

import pytest

from fastapi import HTTPException, Request, Response

from app.core.config import Settings

from app.modules.auth.cookies import (
    get_session_cookie_name,
    is_secure_cookie,
    set_session_cookie,
    clear_session_cookie,
)

from app.modules.auth.http_security import (
    require_trusted_origin,
    get_client_ip,
    get_user_agent,
    get_session_token,
    require_valid_csrf,
    apply_no_store_headers,
)

from app.modules.auth.session_security import (
    generate_session_token,
    generate_csrf_token,
)


@pytest.fixture
def settings():
    return Settings(
        _env_file=None,
        APP_ENV="testing",
        DEBUG=False,
        DATABASE_URL_UNPOOLED=(
            "postgresql://test:test@localhost/test"
        ),
        AUTH_ALLOWED_ORIGIN="http://localhost:3000",
        AUTH_RATE_LIMIT_SECRET="0123456789abcdef" * 4,
    )


@pytest.fixture
def production_settings():
    return Settings(
        _env_file=None,
        APP_ENV="production",
        DEBUG=False,
        DATABASE_URL_UNPOOLED=(
            "postgresql://test:test@localhost/test"
        ),
        AUTH_ALLOWED_ORIGIN="https://example.com",
        AUTH_RATE_LIMIT_SECRET="0123456789abcdef" * 4,
    )


def make_request(
    headers=None,
    client=("127.0.0.1", 12345),
):
    encoded_headers = [
        (
            name.lower().encode("latin-1"),
            value.encode("latin-1"),
        )
        for name, value in (headers or [])
    ]

    return Request({
        "type": "http",
        "method": "POST",
        "path": "/api/v1/auth/login",
        "headers": encoded_headers,
        "client": client,
        "scheme": "http",
        "server": ("localhost", 8000),
        "query_string": b"",
    })


def parse_cookie(response, name):
    cookie = SimpleCookie()
    cookie.load(response.headers["set-cookie"])

    return cookie[name]


def future_expiry():
    return (
        datetime.now(timezone.utc)
        + timedelta(hours=12)
    )


def test_development_cookie_name(settings):
    assert get_session_cookie_name(settings) == (
        "veena_session"
    )


def test_production_cookie_name(production_settings):
    assert get_session_cookie_name(
        production_settings
    ) == "__Host-veena_session"


def test_development_cookie_not_secure(settings):
    assert not is_secure_cookie(settings)


def test_production_cookie_secure(production_settings):
    assert is_secure_cookie(production_settings)


def test_development_cookie_attributes(settings):
    response = Response()
    token = generate_session_token()

    set_session_cookie(
        response, token, future_expiry(), settings
    )

    cookie = parse_cookie(
        response, "veena_session"
    )

    assert cookie.value == token
    assert cookie["httponly"]
    assert cookie["samesite"] == "lax"
    assert cookie["path"] == "/"
    assert not cookie["domain"]
    assert not cookie["secure"]
    assert 0 < int(cookie["max-age"]) <= 43200
    assert cookie["expires"]


def test_production_cookie_attributes(
    production_settings,
):
    response = Response()

    set_session_cookie(
        response,
        generate_session_token(),
        future_expiry(),
        production_settings,
    )

    cookie = parse_cookie(
        response, "__Host-veena_session"
    )

    assert cookie["secure"]
    assert cookie["httponly"]
    assert cookie["path"] == "/"
    assert not cookie["domain"]
    assert cookie["samesite"] == "lax"


def test_cookie_lifetime_matches_remaining_session(
    settings,
):
    response = Response()

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    )

    set_session_cookie(
        response,
        generate_session_token(),
        expires_at,
        settings,
    )

    cookie = parse_cookie(
        response, "veena_session"
    )

    assert 0 < int(cookie["max-age"]) <= 600


def test_cookie_lifetime_capped(settings):
    response = Response()

    set_session_cookie(
        response,
        generate_session_token(),
        datetime.now(timezone.utc)
        + timedelta(hours=24),
        settings,
    )

    cookie = parse_cookie(
        response, "veena_session"
    )

    assert int(cookie["max-age"]) == 43200


def test_invalid_cookie_token_rejected(settings):
    with pytest.raises(ValueError):
        set_session_cookie(
            Response(),
            "invalid-token",
            future_expiry(),
            settings,
        )


def test_expired_cookie_rejected(settings):
    with pytest.raises(ValueError):
        set_session_cookie(
            Response(),
            generate_session_token(),
            datetime.now(timezone.utc)
            - timedelta(seconds=1),
            settings,
        )


def test_naive_cookie_expiry_rejected(settings):
    with pytest.raises(ValueError):
        set_session_cookie(
            Response(),
            generate_session_token(),
            future_expiry().replace(tzinfo=None),
            settings,
        )


def test_clear_development_cookie(settings):
    response = Response()

    clear_session_cookie(response, settings)

    cookie = parse_cookie(
        response, "veena_session"
    )

    assert cookie["max-age"] == "0"
    assert cookie["path"] == "/"
    assert cookie["httponly"]
    assert not cookie["domain"]


def test_clear_production_cookie(
    production_settings,
):
    response = Response()

    clear_session_cookie(
        response, production_settings
    )

    cookie = parse_cookie(
        response, "__Host-veena_session"
    )

    assert cookie["max-age"] == "0"
    assert cookie["secure"]
    assert cookie["httponly"]
    assert cookie["path"] == "/"


def test_trusted_origin_accepted(settings):
    request = make_request([
        ("origin", "http://localhost:3000"),
    ])

    require_trusted_origin(request, settings)


@pytest.mark.parametrize(
    "origin",
    [
        "https://evil.example",
        "null",
        "",
        "http://localhost:3000/",
        "https://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://localhost:3000.evil.example",
    ],
)
def test_untrusted_origin_rejected(
    settings, origin
):
    request = make_request([
        ("origin", origin),
    ])

    with pytest.raises(HTTPException) as exc:
        require_trusted_origin(request, settings)

    assert exc.value.status_code == 403


def test_missing_origin_rejected(settings):
    with pytest.raises(HTTPException) as exc:
        require_trusted_origin(
            make_request(), settings
        )

    assert exc.value.status_code == 403


def test_duplicate_origin_rejected(settings):
    request = make_request([
        ("origin", "http://localhost:3000"),
        ("origin", "http://localhost:3000"),
    ])

    with pytest.raises(HTTPException) as exc:
        require_trusted_origin(request, settings)

    assert exc.value.status_code == 403


def test_client_ip_extracted():
    assert get_client_ip(make_request()) == (
        "127.0.0.1"
    )


def test_forwarded_ip_not_read_directly():
    request = make_request([
        ("x-forwarded-for", "192.0.2.100"),
        ("x-real-ip", "192.0.2.200"),
    ])

    assert get_client_ip(request) == "127.0.0.1"


def test_ipv6_client_ip_normalized():
    request = make_request(
        client=("0:0:0:0:0:0:0:1", 12345)
    )

    assert get_client_ip(request) == "::1"


@pytest.mark.parametrize(
    "client",
    [
        None,
        ("invalid-ip", 12345),
    ],
)
def test_invalid_client_ip_rejected(client):
    with pytest.raises(HTTPException) as exc:
        get_client_ip(
            make_request(client=client)
        )

    assert exc.value.status_code == 400


def test_user_agent_extracted():
    request = make_request([
        ("user-agent", "Synthetic Browser"),
    ])

    assert get_user_agent(request) == (
        "Synthetic Browser"
    )


def test_missing_user_agent():
    assert get_user_agent(make_request()) is None


def test_user_agent_length_limited():
    request = make_request([
        ("user-agent", "a" * 1000),
    ])

    assert len(get_user_agent(request)) == 512


def test_user_agent_null_removed():
    request = make_request([
        ("user-agent", "test\x00browser"),
    ])

    assert get_user_agent(request) == "testbrowser"


def test_session_cookie_extracted(settings):
    token = generate_session_token()

    request = make_request([
        ("cookie", f"veena_session={token}"),
    ])

    assert get_session_token(
        request, settings
    ) == token


def test_missing_session_cookie(settings):
    assert get_session_token(
        make_request(), settings
    ) is None


def test_malformed_session_cookie(settings):
    request = make_request([
        ("cookie", "veena_session=invalid"),
    ])

    assert get_session_token(
        request, settings
    ) is None


def test_production_session_cookie_extracted(
    production_settings,
):
    token = generate_session_token()

    request = make_request([
        ("cookie", f"__Host-veena_session={token}"),
    ])

    assert get_session_token(
        request, production_settings
    ) == token


def test_valid_csrf_accepted():
    token = generate_csrf_token()

    request = make_request([
        ("x-csrf-token", token),
    ])

    require_valid_csrf(request, token)


def test_incorrect_csrf_rejected():
    request = make_request([
        ("x-csrf-token", generate_csrf_token()),
    ])

    with pytest.raises(HTTPException) as exc:
        require_valid_csrf(
            request, generate_csrf_token()
        )

    assert exc.value.status_code == 403


def test_missing_csrf_rejected():
    with pytest.raises(HTTPException) as exc:
        require_valid_csrf(
            make_request(),
            generate_csrf_token(),
        )

    assert exc.value.status_code == 403


def test_malformed_csrf_rejected():
    request = make_request([
        ("x-csrf-token", "invalid-token"),
    ])

    with pytest.raises(HTTPException) as exc:
        require_valid_csrf(
            request, generate_csrf_token()
        )

    assert exc.value.status_code == 403


def test_duplicate_csrf_rejected():
    token = generate_csrf_token()

    request = make_request([
        ("x-csrf-token", token),
        ("x-csrf-token", token),
    ])

    with pytest.raises(HTTPException) as exc:
        require_valid_csrf(request, token)

    assert exc.value.status_code == 403


def test_no_store_headers():
    response = Response()

    apply_no_store_headers(response)

    assert response.headers["cache-control"] == (
        "no-store"
    )

    assert response.headers["pragma"] == "no-cache"
    assert response.headers["expires"] == "0"
