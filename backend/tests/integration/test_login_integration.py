"""Complete HTTP-to-PostgreSQL login integration tests."""

import asyncio
import time
import uuid

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from http.cookies import SimpleCookie
from threading import Barrier

import pytest

from argon2 import PasswordHasher

from fastapi.testclient import TestClient

from sqlalchemy import select, func

from app.db.session import SessionLocal

from app.modules.auth.models import (
    User,
    UserSession,
    AuthRateLimit,
)

from app.modules.auth.cookies import (
    get_session_cookie_name,
    is_secure_cookie,
)

from app.modules.auth.rate_limit import (
    hash_rate_limit_identifier,
)

from app.modules.auth.security import (
    needs_rehash,
    verify_password,
)

from app.modules.auth.session_security import (
    hash_session_token,
    SESSION_IDLE_TIMEOUT,
    MAX_ACTIVE_SESSIONS,
)


pytestmark = pytest.mark.integration

LOGIN_URL = "/api/v1/auth/login"


def login(client, headers, username, password):

    return client.post(
        LOGIN_URL,
        json={
            "username": username,
            "password": password,
        },
        headers=headers,
    )


def get_rate_record(scope, identifier, settings):

    digest = hash_rate_limit_identifier(
        scope,
        identifier,
        settings,
    )

    with SessionLocal() as db:

        return db.scalar(
            select(AuthRateLimit).where(
                AuthRateLimit.scope == scope,
                AuthRateLimit.identifier_hash == digest,
            )
        )


def get_session_count(user_id):

    with SessionLocal() as db:

        return db.scalar(
            select(func.count())
            .select_from(UserSession)
            .where(UserSession.user_id == user_id)
        )


def assert_no_store(response):

    assert response.headers["cache-control"] == (
        "no-store"
    )


def test_successful_login(
    client,
    headers,
    test_account,
):
    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user"]["username"] == (
        test_account.username
    )

    assert data["user"]["id"] == str(
        test_account.user_id
    )

    assert data["user"]["is_active"] is True

    assert data["user"]["last_login_at"] is not None

    assert len(data["csrf_token"]) == 43

    assert get_session_count(
        test_account.user_id
    ) == 1

    assert_no_store(response)


def test_wrong_password(
    client,
    headers,
    test_account,
    integration_settings,
):
    response = login(
        client,
        headers,
        test_account.username,
        "incorrect-password",
    )

    assert response.status_code == 401

    assert response.json() == {
        "detail": "Invalid username or password."
    }

    assert "set-cookie" not in response.headers

    assert get_session_count(
        test_account.user_id
    ) == 0

    account_record = get_rate_record(
        "ACCOUNT",
        test_account.username,
        integration_settings,
    )

    ip_record = get_rate_record(
        "IP",
        test_account.client_ip,
        integration_settings,
    )

    assert account_record.failed_attempts == 1
    assert ip_record.failed_attempts == 1

    assert_no_store(response)


def test_unknown_username(
    client,
    headers,
    test_account,
    integration_settings,
):
    response = login(
        client,
        headers,
        test_account.unknown_username,
        test_account.password,
    )

    assert response.status_code == 401

    assert response.json() == {
        "detail": "Invalid username or password."
    }

    record = get_rate_record(
        "ACCOUNT",
        test_account.unknown_username,
        integration_settings,
    )

    assert record.failed_attempts == 1

    assert "set-cookie" not in response.headers

    assert_no_store(response)


def test_inactive_account(
    client,
    headers,
    test_account,
):
    with SessionLocal.begin() as db:

        user = db.get(User, test_account.user_id)

        user.is_active = False

    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 401

    assert response.json() == {
        "detail": "Invalid username or password."
    }

    assert get_session_count(
        test_account.user_id
    ) == 0


def test_session_cookie_and_database_hash(
    client,
    headers,
    test_account,
    integration_settings,
):
    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 200

    cookie_name = get_session_cookie_name(
        integration_settings
    )

    cookie = SimpleCookie()

    cookie.load(response.headers["set-cookie"])

    morsel = cookie[cookie_name]

    token = morsel.value

    assert len(token) == 43

    assert morsel["httponly"]
    assert morsel["samesite"] == "lax"
    assert morsel["path"] == "/"
    assert not morsel["domain"]

    assert bool(morsel["secure"]) == (
        is_secure_cookie(integration_settings)
    )

    assert 0 < int(morsel["max-age"]) <= 43200

    assert token not in response.text

    with SessionLocal() as db:

        session = db.scalar(
            select(UserSession).where(
                UserSession.user_id
                == test_account.user_id
            )
        )

        assert session is not None

        assert session.token_hash == (
            hash_session_token(token)
        )

        assert session.token_hash != token

        assert session.csrf_token == (
            response.json()["csrf_token"]
        )

        assert session.revoked_at is None

        assert session.expires_at > (
            datetime.now(timezone.utc)
        )

        user = db.get(User, test_account.user_id)

        assert user.last_login_at is not None

        assert user.password_hash not in response.text


def test_success_resets_account_only(
    client,
    headers,
    test_account,
    integration_settings,
):
    for _ in range(2):

        response = login(
            client,
            headers,
            test_account.username,
            "incorrect-password",
        )

        assert response.status_code == 401

    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 200

    account = get_rate_record(
        "ACCOUNT",
        test_account.username,
        integration_settings,
    )

    ip = get_rate_record(
        "IP",
        test_account.client_ip,
        integration_settings,
    )

    assert account.failed_attempts == 0
    assert ip.failed_attempts == 2


def test_account_rate_limit(
    client,
    headers,
    test_account,
    integration_settings,
):
    for _ in range(5):

        response = login(
            client,
            headers,
            test_account.username,
            "incorrect-password",
        )

        assert response.status_code == 401

    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 429

    assert int(response.headers["retry-after"]) > 0

    assert "set-cookie" not in response.headers

    assert_no_store(response)

    record = get_rate_record(
        "ACCOUNT",
        test_account.username,
        integration_settings,
    )

    assert record.failed_attempts == 5
    assert record.blocked_until is not None

    assert get_session_count(
        test_account.user_id
    ) == 0


def test_ip_rate_limit(
    client,
    headers,
    test_account,
    integration_settings,
):
    for _ in range(20):

        username = f"unknown_{uuid.uuid4().hex}"

        test_account.usernames.add(username)

        response = login(
            client,
            headers,
            username,
            "incorrect-password",
        )

        assert response.status_code == 401

    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 429

    assert int(response.headers["retry-after"]) > 0

    record = get_rate_record(
        "IP",
        test_account.client_ip,
        integration_settings,
    )

    assert record.failed_attempts == 20
    assert record.blocked_until is not None


def test_password_rehash_persisted(
    client,
    headers,
    test_account,
):
    legacy_hasher = PasswordHasher(
        time_cost=2,
        memory_cost=19456,
        parallelism=1,
    )

    legacy_hash = legacy_hasher.hash(
        test_account.password
    )

    assert needs_rehash(legacy_hash)

    with SessionLocal.begin() as db:

        user = db.get(User, test_account.user_id)

        user.password_hash = legacy_hash

        original_changed_at = user.password_changed_at

    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 200

    with SessionLocal() as db:

        user = db.get(User, test_account.user_id)

        assert user.password_hash != legacy_hash

        assert not needs_rehash(user.password_hash)

        assert verify_password(
            test_account.password,
            user.password_hash,
        )

        assert user.password_changed_at == (
            original_changed_at
        )


def concurrent_login_pair(
    live_app,
    headers,
    test_account,
    password,
):
    barrier = Barrier(2, timeout=10)


    # Each worker uses an independent HTTP client,
    # without restarting the application lifespan.

    def request_worker():

        http_client = TestClient(
            live_app,
            client=(test_account.client_ip, 12345),
        )

        try:

            barrier.wait()

            response = login(
                http_client,
                headers,
                test_account.username,
                password,
            )

            return response.status_code

        finally:
            http_client.close()

    with ThreadPoolExecutor(max_workers=2) as executor:

        futures = [
            executor.submit(request_worker)
            for _ in range(2)
        ]

        return [
            future.result(timeout=60)
            for future in futures
        ]


def test_concurrent_failure_threshold(
    live_app,
    client,
    headers,
    test_account,
    integration_settings,
):
    for _ in range(4):

        response = login(
            client,
            headers,
            test_account.username,
            "incorrect-password",
        )

        assert response.status_code == 401

    statuses = concurrent_login_pair(
        live_app,
        headers,
        test_account,
        "incorrect-password",
    )

    assert sorted(statuses) == [401, 429]

    record = get_rate_record(
        "ACCOUNT",
        test_account.username,
        integration_settings,
    )

    assert record.failed_attempts == 5

    assert record.blocked_until is not None

    assert get_session_count(
        test_account.user_id
    ) == 0


def test_concurrent_session_limit(
    live_app,
    client,
    headers,
    test_account,
):
    for _ in range(MAX_ACTIVE_SESSIONS - 1):

        response = login(
            client,
            headers,
            test_account.username,
            test_account.password,
        )

        assert response.status_code == 200

    statuses = concurrent_login_pair(
        live_app,
        headers,
        test_account,
        test_account.password,
    )

    assert statuses == [200, 200]

    now = datetime.now(timezone.utc)

    with SessionLocal() as db:

        active_count = db.scalar(
            select(func.count())
            .select_from(UserSession)
            .where(
                UserSession.user_id
                == test_account.user_id,

                UserSession.revoked_at.is_(None),

                UserSession.expires_at > now,

                UserSession.last_activity_at
                > now - SESSION_IDLE_TIMEOUT,
            )
        )

    assert active_count == MAX_ACTIVE_SESSIONS

    assert get_session_count(
        test_account.user_id
    ) == MAX_ACTIVE_SESSIONS + 1


def test_streamed_oversized_request(
    live_app,
    headers,
):
    sent = []

    chunks = iter([
        {
            "type": "http.request",
            "body": b"x" * 4096,
            "more_body": True,
        },
        {
            "type": "http.request",
            "body": b"x" * 4097,
            "more_body": False,
        },
    ])

    async def receive():
        return next(chunks)

    async def send(message):
        sent.append(message)

    scope = {
        "type": "http",
        "asgi": {
            "version": "3.0",
            "spec_version": "2.4",
        },
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": LOGIN_URL,
        "raw_path": LOGIN_URL.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [
            (
                b"origin",
                headers["Origin"].encode(),
            ),
            (
                b"content-type",
                b"application/json",
            ),
        ],
        "client": ("127.0.0.1", 12345),
        "server": ("localhost", 8000),
    }

    asyncio.run(
        live_app(scope, receive, send)
    )

    start = next(
        message for message in sent
        if message["type"] == "http.response.start"
    )

    assert start["status"] == 413

    assert (
        b"cache-control",
        b"no-store",
    ) in start["headers"]


def test_session_creation_failure_rolls_back(
    client,
    headers,
    test_account,
    integration_settings,
    monkeypatch,
):
    response = login(
        client,
        headers,
        test_account.username,
        "incorrect-password",
    )

    assert response.status_code == 401

    def failing_session_creation(*args, **kwargs):

        raise RuntimeError(
            "Synthetic session creation failure"
        )

    monkeypatch.setattr(
        "app.modules.auth.auth_service.create_session",
        failing_session_creation,
    )

    response = login(
        client,
        headers,
        test_account.username,
        test_account.password,
    )

    assert response.status_code == 500

    assert response.json() == {
        "detail": "Internal server error."
    }

    assert "set-cookie" not in response.headers

    assert_no_store(response)

    with SessionLocal() as db:

        user = db.get(User, test_account.user_id)

        assert user.last_login_at is None

    assert get_session_count(
        test_account.user_id
    ) == 0

    account = get_rate_record(
        "ACCOUNT",
        test_account.username,
        integration_settings,
    )

    assert account.failed_attempts == 1
