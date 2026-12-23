"""Development integration checks for authentication."""

import uuid

from threading import BoundedSemaphore

from sqlalchemy import delete, select
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db.engine import engine
from app.db.session import SessionLocal

from app.modules.auth.models import (
    Role,
    User,
    UserSession,
    AuthRateLimit,
)

from app.modules.auth.schemas import LoginRequest

from app.modules.auth.security import hash_password

from app.modules.auth.session_security import (
    hash_session_token,
)

from app.modules.auth.rate_limit import (
    hash_rate_limit_identifier,
)

from app.modules.auth.auth_service import (
    authenticate_user,
    generate_dummy_password_hash,
    LoginStatus,
)


EXPECTED_HOST = (
    "ep-morning-voice-bikmdnu6."
    "c-5.ap-southeast-1.aws.neon.tech"
)

PASSWORD = "Synthetic Integration Password 2026!"


def main():
    settings = get_settings()

    url = make_url(
        settings.DATABASE_URL_UNPOOLED.get_secret_value()
    )

    if (
        settings.APP_ENV != "development"
        or url.host != EXPECTED_HOST
        or url.database != "neondb"
    ):
        raise RuntimeError(
            "Development database required."
        )

    if (
        settings.AUTH_ACCOUNT_MAX_FAILURES != 5
        or settings.AUTH_IP_MAX_FAILURES != 20
    ):
        raise RuntimeError(
            "Default rate limits required."
        )

    suffix = uuid.uuid4().hex

    username = f"login_test_{suffix}"
    unknown_username = f"unknown_{suffix}"

    role_code = f"TEST_{suffix.upper()}"

    client_ip = (
        "2001:db8:"
        + ":".join(
            suffix[i:i + 4]
            for i in range(0, 16, 4)
        )
        + "::1"
    )

    account_hash = hash_rate_limit_identifier(
        "ACCOUNT", username, settings
    )

    unknown_hash = hash_rate_limit_identifier(
        "ACCOUNT", unknown_username, settings
    )

    ip_hash = hash_rate_limit_identifier(
        "IP", client_ip, settings
    )

    dummy_hash = generate_dummy_password_hash()

    semaphore = BoundedSemaphore(
        settings.AUTH_MAX_CONCURRENT_PASSWORD_CHECKS
    )

    def login(name, password):
        with SessionLocal() as db:

            return authenticate_user(
                db,
                LoginRequest(
                    username=name,
                    password=password,
                ),
                client_ip=client_ip,
                user_agent="Synthetic integration test",
                settings=settings,
                semaphore=semaphore,
                dummy_password_hash=dummy_hash,
            )

    def failure_count(scope, digest):
        with SessionLocal() as db:

            record = db.scalar(
                select(AuthRateLimit).where(
                    AuthRateLimit.scope == scope,
                    AuthRateLimit.identifier_hash == digest,
                )
            )

            return record.failed_attempts

    try:

        with SessionLocal.begin() as db:

            role = Role(
                code=role_code,
                name="Synthetic Test Role",
            )

            db.add(role)
            db.flush()

            user = User(
                username=username,
                full_name="Synthetic Test User",
                role_id=role.id,
                password_hash=hash_password(PASSWORD),
            )

            db.add(user)
            db.flush()

            user_id = user.id

        print("[PASS] Synthetic account created")

        result = login(
            unknown_username,
            "incorrect-password",
        )

        assert result.status == (
            LoginStatus.INVALID_CREDENTIALS
        )

        print("[PASS] Unknown username rejected")

        result = login(
            username,
            "incorrect-password",
        )

        assert result.status == (
            LoginStatus.INVALID_CREDENTIALS
        )

        print("[PASS] Incorrect password rejected")

        assert failure_count(
            "ACCOUNT", account_hash
        ) == 1

        assert failure_count(
            "IP", ip_hash
        ) == 2

        print("[PASS] Failed attempts committed")

        result = login(username, PASSWORD)

        assert result.status == LoginStatus.SUCCESS
        assert result.session_token is not None
        assert result.response is not None

        print("[PASS] Correct credentials accepted")

        with SessionLocal() as db:

            stored_session = db.scalar(
                select(UserSession).where(
                    UserSession.user_id == user_id,
                    UserSession.token_hash
                    == hash_session_token(
                        result.session_token
                    ),
                )
            )

            assert stored_session is not None

            stored_user = db.get(User, user_id)

            assert stored_user.last_login_at is not None

        print("[PASS] Session and last login persisted")

        assert failure_count(
            "ACCOUNT", account_hash
        ) == 0

        assert failure_count(
            "IP", ip_hash
        ) == 2

        print("[PASS] Account reset; IP counter preserved")

        assert result.session_token not in (
            result.response.model_dump_json()
        )

        print("[PASS] Raw token excluded from response")

        for _ in range(5):

            failed = login(
                username,
                "incorrect-password",
            )

            assert failed.status == (
                LoginStatus.INVALID_CREDENTIALS
            )

        blocked = login(username, PASSWORD)

        assert blocked.status == LoginStatus.RATE_LIMITED
        assert blocked.retry_after_seconds > 0

        print("[PASS] Account cooldown blocks login")

        with SessionLocal.begin() as db:

            user = db.get(User, user_id)
            user.is_active = False

            db.execute(
                delete(AuthRateLimit).where(
                    AuthRateLimit.scope == "ACCOUNT",
                    AuthRateLimit.identifier_hash
                    == account_hash,
                )
            )

        disabled = login(username, PASSWORD)

        assert disabled.status == (
            LoginStatus.INVALID_CREDENTIALS
        )

        print("[PASS] Inactive account rejected")

    finally:

        try:

            with SessionLocal.begin() as db:

                user_ids = select(User.id).where(
                    User.username == username
                )

                db.execute(
                    delete(UserSession).where(
                        UserSession.user_id.in_(user_ids)
                    )
                )

                db.execute(
                    delete(User).where(
                        User.username == username
                    )
                )

                db.execute(
                    delete(Role).where(
                        Role.code == role_code
                    )
                )

                db.execute(
                    delete(AuthRateLimit).where(
                        AuthRateLimit.identifier_hash.in_(
                            [
                                account_hash,
                                unknown_hash,
                                ip_hash,
                            ]
                        )
                    )
                )

            print("[PASS] Synthetic records cleaned up")

        finally:
            engine.dispose()

    print("\nAll authentication integration checks passed.")


if __name__ == "__main__":
    main()
