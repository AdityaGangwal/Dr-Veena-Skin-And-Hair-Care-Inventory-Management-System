import uuid

from datetime import timedelta

from sqlalchemy import select, func
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db.engine import engine
from app.db.session import SessionLocal

from app.modules.auth.models import (
    Role,
    User,
    UserSession,
)

from app.modules.auth.session_security import (
    hash_session_token,
    generate_session_token,
    utc_now,
)

from app.modules.auth.session_service import (
    create_session,
    validate_session,
    revoke_session,
    revoke_all_sessions,
    SessionCreationError,
)


DEVELOPMENT_HOST = (
    "ep-morning-voice-bikmdnu6."
    "c-5.ap-southeast-1.aws.neon.tech"
)


def verify_environment():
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
            "Session tests require the development database."
        )


def main():
    verify_environment()

    suffix = uuid.uuid4().hex[:12]
    username = f"session_test_{suffix}"

    print("Session management integration tests")
    print("=" * 60)

    with SessionLocal() as db:
        try:
            role = Role(
                code=f"TEST_{suffix.upper()}",
                name="Temporary Test Role",
            )

            db.add(role)
            db.flush()

            user = User(
                role_id=role.id,
                username=username,
                full_name="Temporary Test User",
                password_hash="synthetic-test-hash",
            )

            db.add(user)
            db.flush()

            created = create_session(
                db,
                user.id,
                ip_address="127.0.0.1",
                user_agent="Session integration test",
            )

            print("PASS: Session creation")

            stored = db.get(
                UserSession,
                created.session_id,
            )

            assert stored is not None
            assert stored.token_hash != created.token
            assert stored.token_hash == hash_session_token(
                created.token
            )

            print("PASS: Only token digest stored")

            assert validate_session(
                db,
                created.token,
            ) is not None

            print("PASS: Valid session accepted")

            assert validate_session(
                db,
                "invalid-token",
            ) is None

            assert validate_session(
                db,
                generate_session_token(),
            ) is None

            print("PASS: Invalid and unknown tokens rejected")

            stored.created_at = (
                utc_now() - timedelta(minutes=10)
            )

            stored.last_activity_at = (
                utc_now() - timedelta(minutes=2)
            )

            db.flush()

            previous_activity = stored.last_activity_at

            validate_session(
                db,
                created.token,
                touch=False,
            )

            assert stored.last_activity_at == previous_activity

            print("PASS: Passive request does not extend session")

            validate_session(
                db,
                created.token,
                touch=True,
            )

            assert stored.last_activity_at > previous_activity

            print("PASS: Activity timestamp updated")

            recent_activity = stored.last_activity_at

            validate_session(
                db,
                created.token,
                touch=True,
            )

            assert stored.last_activity_at == recent_activity

            print("PASS: Activity update throttled")

            stored.created_at = (
                utc_now() - timedelta(hours=1)
            )

            stored.last_activity_at = (
                utc_now() - timedelta(minutes=31)
            )

            db.flush()

            assert validate_session(
                db,
                created.token,
            ) is None

            print("PASS: Idle session rejected")

            expired = create_session(db, user.id)

            expired_record = db.get(
                UserSession,
                expired.session_id,
            )

            expired_record.created_at = (
                utc_now() - timedelta(hours=13)
            )

            expired_record.last_activity_at = (
                utc_now() - timedelta(hours=1)
            )

            expired_record.expires_at = (
                utc_now() - timedelta(minutes=30)
            )

            db.flush()

            assert validate_session(
                db,
                expired.token,
            ) is None

            print("PASS: Absolutely expired session rejected")

            sessions = []

            for _ in range(6):
                sessions.append(
                    create_session(db, user.id)
                )

            first_session = db.get(
                UserSession,
                sessions[0].session_id,
            )

            assert first_session.revoked_at is not None

            print("PASS: Oldest active session revoked")

            now = utc_now()

            active_count = db.scalar(
                select(func.count())
                .select_from(UserSession)
                .where(
                    UserSession.user_id == user.id,
                    UserSession.revoked_at.is_(None),
                    UserSession.expires_at > now,
                    UserSession.last_activity_at
                    > now - timedelta(minutes=30),
                )
            )

            assert active_count == 5

            print("PASS: Maximum five active sessions")

            assert revoke_session(
                db,
                user.id,
                sessions[-1].session_id,
            )

            assert validate_session(
                db,
                sessions[-1].token,
            ) is None

            print("PASS: Individual session revocation")

            assert not revoke_session(
                db,
                uuid.uuid4(),
                sessions[1].session_id,
            )

            print("PASS: Session ownership enforced")

            revoke_all_sessions(db, user.id)

            for item in sessions:
                assert validate_session(
                    db,
                    item.token,
                ) is None

            print("PASS: All sessions revoked")

            inactive_session = create_session(
                db,
                user.id,
            )

            user.is_active = False
            db.flush()

            assert validate_session(
                db,
                inactive_session.token,
            ) is None

            print("PASS: Inactive account session rejected")

            try:
                create_session(db, user.id)

            except SessionCreationError:
                print("PASS: Inactive account login session denied")

            else:
                raise AssertionError(
                    "Inactive account session creation succeeded."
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

        print("PASS: Temporary account not persisted")

    print("=" * 60)
    print("All session management integration tests passed!")


if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
