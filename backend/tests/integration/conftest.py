"""Development database fixtures for integration tests."""

import ipaddress
import uuid

from types import SimpleNamespace

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import delete, select
from sqlalchemy.engine import make_url

from app.main import app
from app.core.config import get_settings
from app.db.engine import engine
from app.db.session import SessionLocal

from app.modules.auth.models import (
    Role,
    User,
    UserSession,
    AuthRateLimit,
)

from app.modules.auth.security import hash_password

from app.modules.auth.rate_limit import (
    hash_rate_limit_identifier,
)


EXPECTED_HOST = (
    "ep-morning-voice-bikmdnu6."
    "c-5.ap-southeast-1.aws.neon.tech"
)

TEST_PASSWORD = "Synthetic Integration Password 2026!"


@pytest.fixture(scope="session")
def integration_settings():

    settings = get_settings()

    url = make_url(
        settings.DATABASE_URL_UNPOOLED.get_secret_value()
    )

    if (
        settings.APP_ENV != "development"
        or url.host != EXPECTED_HOST
        or url.database != "neondb"
    ):
        pytest.fail(
            "Integration tests require the approved "
            "development database."
        )

    engine_url = engine.url

    if (
        engine_url.host != EXPECTED_HOST
        or engine_url.database != "neondb"
    ):
        pytest.fail("Unexpected database engine target.")

    if (
        settings.AUTH_ACCOUNT_MAX_FAILURES != 5
        or settings.AUTH_IP_MAX_FAILURES != 20
    ):
        pytest.fail("Default rate limits required.")

    if settings.AUTH_MAX_CONCURRENT_PASSWORD_CHECKS < 2:
        pytest.fail(
            "At least two password slots are required."
        )

    if app.dependency_overrides:
        pytest.fail(
            "Integration tests require real dependencies."
        )

    return settings


@pytest.fixture(scope="module")
def live_app(integration_settings):

    with TestClient(app):
        yield app


@pytest.fixture
def test_account(integration_settings):

    suffix = uuid.uuid4().hex

    username = f"login_test_{suffix}"
    unknown_username = f"unknown_{suffix}"

    role_code = f"TEST_{suffix.upper()}"

    base_ip = int(
        ipaddress.IPv6Address("2001:db8::")
    )

    random_part = (
        uuid.uuid4().int & ((1 << 64) - 1)
    )

    client_ip = str(
        ipaddress.IPv6Address(base_ip | random_part)
    )

    usernames = {
        username,
        unknown_username,
    }

    client_ips = {client_ip}

    try:

        with SessionLocal.begin() as db:

            role = Role(
                code=role_code,
                name="Synthetic Integration Role",
            )

            db.add(role)
            db.flush()

            user = User(
                username=username,
                full_name="Synthetic Integration User",
                role_id=role.id,
                password_hash=hash_password(
                    TEST_PASSWORD
                ),
            )

            db.add(user)
            db.flush()

            user_id = user.id

        yield SimpleNamespace(
            user_id=user_id,
            username=username,
            unknown_username=unknown_username,
            password=TEST_PASSWORD,
            client_ip=client_ip,
            usernames=usernames,
            client_ips=client_ips,
        )

    finally:

        account_hashes = [
            hash_rate_limit_identifier(
                "ACCOUNT",
                name,
                integration_settings,
            )
            for name in usernames
        ]

        ip_hashes = [
            hash_rate_limit_identifier(
                "IP",
                ip,
                integration_settings,
            )
            for ip in client_ips
        ]

        with SessionLocal.begin() as db:

            user_ids = select(User.id).where(
                User.username.in_(usernames)
            )

            db.execute(
                delete(UserSession).where(
                    UserSession.user_id.in_(user_ids)
                )
            )

            db.execute(
                delete(User).where(
                    User.username.in_(usernames)
                )
            )

            db.execute(
                delete(Role).where(
                    Role.code == role_code
                )
            )

            db.execute(
                delete(AuthRateLimit).where(
                    AuthRateLimit.scope == "ACCOUNT",
                    AuthRateLimit.identifier_hash.in_(
                        account_hashes
                    ),
                )
            )

            db.execute(
                delete(AuthRateLimit).where(
                    AuthRateLimit.scope == "IP",
                    AuthRateLimit.identifier_hash.in_(
                        ip_hashes
                    ),
                )
            )

        with SessionLocal() as db:

            assert db.scalar(
                select(User.id).where(
                    User.username.in_(usernames)
                )
            ) is None

            assert db.scalar(
                select(Role.id).where(
                    Role.code == role_code
                )
            ) is None

            assert db.scalar(
                select(AuthRateLimit.id).where(
                    AuthRateLimit.identifier_hash.in_(
                        account_hashes + ip_hashes
                    )
                ).limit(1)
            ) is None

        print("[PASS] Synthetic records cleaned up")


@pytest.fixture
def client(live_app, test_account):

    test_client = TestClient(
        live_app,
        client=(test_account.client_ip, 12345),
    )

    try:
        yield test_client

    finally:
        test_client.close()


@pytest.fixture
def headers(integration_settings):

    return {
        "Origin": (
            integration_settings.AUTH_ALLOWED_ORIGIN
        )
    }


@pytest.fixture
def second_account(test_account):
    """Create a second isolated synthetic account."""

    suffix = uuid.uuid4().hex

    username = f"account_test_{suffix}"

    base_ip = int(
        ipaddress.IPv6Address("2001:db8::")
    )

    random_part = (
        uuid.uuid4().int & ((1 << 64) - 1)
    )

    client_ip = str(
        ipaddress.IPv6Address(base_ip | random_part)
    )

    # Register records with the existing cleanup fixture.
    test_account.usernames.add(username)
    test_account.client_ips.add(client_ip)

    with SessionLocal.begin() as db:

        primary_user = db.get(
            User,
            test_account.user_id,
        )

        user = User(
            username=username,
            full_name="Second Synthetic Integration User",
            role_id=primary_user.role_id,
            password_hash=hash_password(TEST_PASSWORD),
            is_active=True,
        )

        db.add(user)
        db.flush()

        user_id = user.id

    return SimpleNamespace(
        user_id=user_id,
        username=username,
        password=TEST_PASSWORD,
        client_ip=client_ip,
    )
