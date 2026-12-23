import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError

from app.core.config import get_settings
from app.db.engine import engine
from app.db.session import SessionLocal
from app.modules.auth.models import (
    AuthRateLimit,
    Role,
    User,
    UserSession,
)


DEVELOPMENT_HOST = (
    "ep-morning-voice-bikmdnu6."
    "c-5.ap-southeast-1.aws.neon.tech"
)


def verify_environment() -> None:
    settings = get_settings()

    url = make_url(
        settings.DATABASE_URL_UNPOOLED.get_secret_value()
    )

    if (
        settings.APP_ENV != "development"
        or url.host != DEVELOPMENT_HOST
        or url.database != "neondb"
    ):
        raise RuntimeError(
            "Tests are permitted only on the development database."
        )


def expect_integrity_error(
    db, label, operation, expected_constraint
) -> None:
    try:
        with db.begin_nested():
            operation()
            db.flush()

    except IntegrityError as error:
        actual_constraint = getattr(
            getattr(error.orig, "diag", None),
            "constraint_name",
            None,
        )

        if actual_constraint != expected_constraint:
            raise AssertionError(
                f"{label}: unexpected constraint "
                f"{actual_constraint}"
            ) from error

        print(f"PASS: {label}")

    else:
        raise AssertionError(
            f"FAIL: {label} was not rejected"
        )


def main() -> None:
    verify_environment()

    suffix = uuid.uuid4().hex[:12]
    username = f"test_{suffix}"
    now = datetime.now(timezone.utc)

    print("Authentication constraint tests")
    print("=" * 60)

    with SessionLocal() as db:
        try:
            role = Role(
                code=f"TEST_{suffix.upper()}",
                name="Temporary Test Role",
            )

            db.add(role)
            db.flush()

            print("PASS: Valid role insertion")

            user = User(
                role_id=role.id,
                username=username,
                full_name="Temporary Test User",
                password_hash="synthetic-test-hash",
            )

            db.add(user)
            db.flush()

            print("PASS: Valid user insertion")

            session = UserSession(
                user_id=user.id,
                token_hash=hashlib.sha256(
                    secrets.token_bytes(32)
                ).hexdigest(),
                csrf_token=secrets.token_urlsafe(32),
                ip_address="127.0.0.1",
                user_agent="Database constraint test",
                created_at=now,
                last_activity_at=now,
                expires_at=now + timedelta(hours=12),
            )

            db.add(session)
            db.flush()

            print("PASS: Valid session insertion")

            rate_limit = AuthRateLimit(
                scope="ACCOUNT",
                identifier_hash=hashlib.sha256(
                    secrets.token_bytes(32)
                ).hexdigest(),
            )

            db.add(rate_limit)
            db.flush()

            print("PASS: Valid rate-limit insertion")

            assert user.is_active is True
            assert rate_limit.failed_attempts == 0

            print("PASS: Default values")

            expect_integrity_error(
                db,
                "Duplicate role code rejected",
                lambda: db.add(
                    Role(
                        code=role.code,
                        name="Duplicate Role",
                    )
                ),
                "uq_roles_code",
            )

            expect_integrity_error(
                db,
                "Duplicate username rejected",
                lambda: db.add(
                    User(
                        role_id=role.id,
                        username=username,
                        full_name="Duplicate User",
                        password_hash="synthetic-test-hash",
                    )
                ),
                "uq_users_username",
            )

            expect_integrity_error(
                db,
                "Invalid username rejected",
                lambda: db.add(
                    User(
                        role_id=role.id,
                        username="INVALID USERNAME",
                        full_name="Invalid User",
                        password_hash="synthetic-test-hash",
                    )
                ),
                "ck_users_username_format",
            )

            expect_integrity_error(
                db,
                "Invalid role foreign key rejected",
                lambda: db.add(
                    User(
                        role_id=uuid.uuid4(),
                        username=f"invalid_{suffix}",
                        full_name="Invalid Role User",
                        password_hash="synthetic-test-hash",
                    )
                ),
                "fk_users_role_id_roles",
            )

            expect_integrity_error(
                db,
                "Invalid session hash rejected",
                lambda: db.add(
                    UserSession(
                        user_id=user.id,
                        token_hash="invalid",
                        csrf_token=secrets.token_urlsafe(32),
                        created_at=now,
                        last_activity_at=now,
                        expires_at=now + timedelta(hours=12),
                    )
                ),
                "ck_user_sessions_token_hash_format",
            )

            expect_integrity_error(
                db,
                "Duplicate session token rejected",
                lambda: db.add(
                    UserSession(
                        user_id=user.id,
                        token_hash=session.token_hash,
                        csrf_token=secrets.token_urlsafe(32),
                        created_at=now,
                        last_activity_at=now,
                        expires_at=now + timedelta(hours=12),
                    )
                ),
                "uq_user_sessions_token_hash",
            )

            expect_integrity_error(
                db,
                "Invalid rate-limit scope rejected",
                lambda: db.add(
                    AuthRateLimit(
                        scope="INVALID",
                        identifier_hash=secrets.token_hex(32),
                    )
                ),
                "ck_auth_rate_limits_scope_valid",
            )

            expect_integrity_error(
                db,
                "Negative failure count rejected",
                lambda: db.add(
                    AuthRateLimit(
                        scope="IP",
                        identifier_hash=secrets.token_hex(32),
                        failed_attempts=-1,
                    )
                ),
                "ck_auth_rate_limits_failed_attempts_non_negative",
            )

            expect_integrity_error(
                db,
                "Duplicate rate-limit identifier rejected",
                lambda: db.add(
                    AuthRateLimit(
                        scope=rate_limit.scope,
                        identifier_hash=rate_limit.identifier_hash,
                    )
                ),
                "uq_auth_rate_limits_scope_identifier_hash",
            )

            expect_integrity_error(
                db,
                "Referenced role deletion rejected",
                lambda: db.delete(role),
                "fk_users_role_id_roles",
            )

            expect_integrity_error(
                db,
                "Referenced user deletion rejected",
                lambda: db.delete(user),
                "fk_user_sessions_user_id_users",
            )

        finally:
            db.rollback()
            print("Outer transaction rolled back")

    with SessionLocal() as db:
        remaining = db.scalar(
            select(func.count())
            .select_from(User)
            .where(User.username == username)
        )

        assert remaining == 0

        print("PASS: Temporary user not persisted")

    print("=" * 60)
    print("All authentication constraint tests passed!")


if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
