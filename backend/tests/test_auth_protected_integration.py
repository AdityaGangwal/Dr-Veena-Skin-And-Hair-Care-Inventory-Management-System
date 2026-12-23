"""PostgreSQL integration tests for protected endpoints."""

import uuid

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event
from types import SimpleNamespace

import pytest

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.testclient import TestClient

from sqlalchemy import delete, select, text
from sqlalchemy.engine import make_url

from app.core.config import get_settings

from app.db.session import SessionLocal
from app.db.dependencies import DatabaseSession

from app.modules.auth.authorization import OwnerAuth
from app.modules.auth.dependencies import CurrentAuth

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.http_security import (
    apply_no_store_headers,
)

from app.modules.auth.models import (
    Role,
    User,
    UserSession,
)

from app.modules.auth.roles import RoleCode

from app.modules.auth.security import hash_password

from app.modules.auth.session_security import utc_now

from app.modules.auth.session_service import (
    create_session,
    revoke_session,
)

from app.modules.auth.transactions import (
    authorized_transaction,
)


pytestmark = pytest.mark.integration


EXPECTED_DEV_HOST = (
    "ep-morning-voice-bikmdnu6"
    ".c-5.ap-southeast-1.aws.neon.tech"
)


@pytest.fixture(scope="module", autouse=True)
def verify_development_database():

    settings = get_settings()

    url = make_url(
        settings.DATABASE_URL_UNPOOLED.get_secret_value()
    )

    if settings.APP_ENV != "development":
        pytest.fail(
            "Integration tests require development mode."
        )

    if url.host != EXPECTED_DEV_HOST:
        pytest.fail(
            "Integration tests require the approved "
            "Neon development host."
        )

    if url.database != "neondb":
        pytest.fail(
            "Unexpected integration database."
        )


@pytest.fixture(scope="module")
def synthetic_password_hash():

    return hash_password(
        "Synthetic-Integration-Test-Password-2026!"
    )


@pytest.fixture
def make_identity(synthetic_password_hash):

    created_user_ids = []
    created_role_ids = []

    def factory(role_code=RoleCode.OWNER):

        suffix = uuid.uuid4().hex

        with SessionLocal() as db:

            with db.begin():

                role = db.scalar(
                    select(Role).where(
                        Role.code == role_code.value
                    )
                )

                if role is None:

                    role = Role(
                        code=role_code.value,
                        name=role_code.value.title(),
                        description=(
                            "Synthetic integration role"
                        ),
                    )

                    db.add(role)
                    db.flush()

                    created_role_ids.append(role.id)

                user = User(
                    role_id=role.id,
                    username=f"test_{suffix}",
                    full_name="Synthetic Test User",
                    password_hash=synthetic_password_hash,
                    is_active=True,
                )

                db.add(user)
                db.flush()

                created_user_ids.append(user.id)

                session = create_session(
                    db,
                    user.id,
                    ip_address="192.0.2.10",
                    user_agent="ProtectedIntegrationTest",
                )

                identity = SimpleNamespace(
                    user_id=user.id,
                    role_id=role.id,
                    session_id=session.session_id,
                    token=session.token,
                    csrf_token=session.csrf_token,
                )

        return identity

    try:

        yield factory

    finally:

        with SessionLocal() as db:

            with db.begin():

                if created_user_ids:

                    db.execute(
                        delete(UserSession).where(
                            UserSession.user_id.in_(
                                created_user_ids
                            )
                        )
                    )

                    db.execute(
                        delete(User).where(
                            User.id.in_(
                                created_user_ids
                            )
                        )
                    )

                for role_id in created_role_ids:

                    remaining_user = db.scalar(
                        select(User.id).where(
                            User.role_id == role_id
                        ).limit(1)
                    )

                    if remaining_user is None:

                        db.execute(
                            delete(Role).where(
                                Role.id == role_id
                            )
                        )


@pytest.fixture
def owner(make_identity):

    return make_identity(RoleCode.OWNER)


@pytest.fixture
def viewer(make_identity):

    return make_identity(RoleCode.VIEWER)

@pytest.fixture
def client():

    app = FastAPI()

    @app.get("/protected")
    def protected(
        auth: CurrentAuth,
        response: Response,
    ):

        apply_no_store_headers(response)

        return {
            "user_id": str(auth.user_id),
            "role": auth.role_code,
            "session_id": str(auth.session_id),
        }

    @app.get("/owner-only")
    def owner_only(
        auth: OwnerAuth,
        response: Response,
    ):

        apply_no_store_headers(response)

        return {
            "role": auth.role_code,
        }

    @app.post("/mutation")
    def mutation(
        request: Request,
        response: Response,
        db: DatabaseSession,
    ):

        with authorized_transaction(
            db,
            request,
            RoleCode.OWNER,
        ) as auth:

            user = db.get(
                User,
                auth.user_id,
            )

            user.full_name = "Updated Test User"

            db.flush()

        apply_no_store_headers(response)

        return {
            "message": "Mutation successful."
        }

    @app.post("/failed-mutation")
    def failed_mutation(
        request: Request,
        db: DatabaseSession,
    ):

        with authorized_transaction(
            db,
            request,
            RoleCode.OWNER,
        ) as auth:

            user = db.get(
                User,
                auth.user_id,
            )

            user.full_name = "Must Not Persist"

            db.flush()

            raise HTTPException(
                status_code=409,
                detail="Synthetic business failure.",
            )

    with TestClient(
        app,
        base_url="https://testserver",
    ) as test_client:

        yield test_client


def auth_headers(identity, *, csrf=True):

    settings = get_settings()

    cookie_name = get_session_cookie_name(
        settings
    )

    headers = {
        "Cookie": (
            f"{cookie_name}={identity.token}"
        ),
        "Origin": settings.AUTH_ALLOWED_ORIGIN,
    }

    if csrf:

        headers["X-CSRF-Token"] = (
            identity.csrf_token
        )

    return headers

def read_full_name(identity):

    with SessionLocal() as db:

        return db.scalar(
            select(User.full_name).where(
                User.id == identity.user_id
            )
        )


def read_activity(identity):

    with SessionLocal() as db:

        return db.scalar(
            select(
                UserSession.last_activity_at
            ).where(
                UserSession.id == identity.session_id
            )
        )


def set_old_activity(identity):

    with SessionLocal() as db:

        with db.begin():

            session = db.get(
                UserSession,
                identity.session_id,
            )

            now = utc_now()

            session.created_at = (
                now - timedelta(minutes=10)
            )

            session.last_activity_at = (
                now - timedelta(minutes=5)
            )

            return session.last_activity_at

def test_missing_cookie(client):

    response = client.get("/protected")

    assert response.status_code == 401


def test_valid_session(client, owner):

    response = client.get(
        "/protected",
        headers=auth_headers(owner),
    )

    assert response.status_code == 200

    assert response.json()["user_id"] == (
        str(owner.user_id)
    )

    assert response.json()["session_id"] == (
        str(owner.session_id)
    )

    assert response.json()["role"] == "OWNER"

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    assert owner.token not in response.text

    assert owner.csrf_token not in response.text


def test_revoked_session(client, owner):

    with SessionLocal() as db:

        with db.begin():

            assert revoke_session(
                db,
                owner.user_id,
                owner.session_id,
            )

    response = client.get(
        "/protected",
        headers=auth_headers(owner),
    )

    assert response.status_code == 401


def test_expired_session(client, owner):

    with SessionLocal() as db:

        with db.begin():

            session = db.get(
                UserSession,
                owner.session_id,
            )

            now = utc_now()

            session.created_at = (
                now - timedelta(hours=13)
            )

            session.last_activity_at = (
                now - timedelta(hours=2)
            )

            session.expires_at = (
                now - timedelta(hours=1)
            )

    response = client.get(
        "/protected",
        headers=auth_headers(owner),
    )

    assert response.status_code == 401


def test_inactive_user(client, owner):

    with SessionLocal() as db:

        with db.begin():

            user = db.get(
                User,
                owner.user_id,
            )

            user.is_active = False

    response = client.get(
        "/protected",
        headers=auth_headers(owner),
    )

    assert response.status_code == 401

def test_owner_access(client, owner):

    response = client.get(
        "/owner-only",
        headers=auth_headers(owner),
    )

    assert response.status_code == 200

    assert response.json()["role"] == "OWNER"


def test_viewer_denied(client, viewer):

    response = client.get(
        "/owner-only",
        headers=auth_headers(viewer),
    )

    assert response.status_code == 403


def test_role_override_denied(client, viewer):

    headers = auth_headers(viewer)

    headers["X-Role"] = "OWNER"

    headers["X-User-Role"] = "OWNER"

    response = client.get(
        "/owner-only?role=OWNER",
        headers=headers,
    )

    assert response.status_code == 403

def test_missing_csrf(client, owner):

    response = client.post(
        "/mutation",
        headers=auth_headers(
            owner,
            csrf=False,
        ),
    )

    assert response.status_code == 403

    assert read_full_name(owner) == (
        "Synthetic Test User"
    )


def test_incorrect_csrf(client, owner):

    headers = auth_headers(owner)

    headers["X-CSRF-Token"] = "invalid-token"

    response = client.post(
        "/mutation",
        headers=headers,
    )

    assert response.status_code == 403

    assert read_full_name(owner) == (
        "Synthetic Test User"
    )


def test_untrusted_origin(client, owner):

    headers = auth_headers(owner)

    headers["Origin"] = "https://evil.example"

    response = client.post(
        "/mutation",
        headers=headers,
    )

    assert response.status_code == 403

    assert read_full_name(owner) == (
        "Synthetic Test User"
    )

def test_authorized_mutation(client, owner):

    response = client.post(
        "/mutation",
        headers=auth_headers(owner),
    )

    assert response.status_code == 200

    assert read_full_name(owner) == (
        "Updated Test User"
    )


def test_failed_mutation_rolls_back(
    client,
    owner,
):

    original_activity = set_old_activity(owner)

    response = client.post(
        "/failed-mutation",
        headers=auth_headers(owner),
    )

    assert response.status_code == 409

    assert read_full_name(owner) == (
        "Synthetic Test User"
    )

    assert read_activity(owner) == (
        original_activity
    )
def test_passive_authentication_no_touch(
    client,
    owner,
):

    original_activity = set_old_activity(owner)

    response = client.get(
        "/protected",
        headers=auth_headers(owner),
    )

    assert response.status_code == 200

    assert read_activity(owner) == (
        original_activity
    )


def test_successful_mutation_updates_activity(
    client,
    owner,
):

    original_activity = set_old_activity(owner)

    response = client.post(
        "/mutation",
        headers=auth_headers(owner),
    )

    assert response.status_code == 200

    assert read_activity(owner) > (
        original_activity
    )


def test_rejected_mutation_no_touch(
    client,
    owner,
):

    original_activity = set_old_activity(owner)

    response = client.post(
        "/mutation",
        headers=auth_headers(
            owner,
            csrf=False,
        ),
    )

    assert response.status_code == 403

    assert read_activity(owner) == (
        original_activity
    )

def test_concurrent_session_revocation(
    client,
    owner,
):

    from fastapi import Request
    from sqlalchemy.exc import OperationalError

    mutation_locked = Event()
    release_mutation = Event()

    headers = auth_headers(owner)

    request = Request({
        "type": "http",
        "method": "POST",
        "path": "/mutation",
        "headers": [
            (
                key.lower().encode("ascii"),
                value.encode("ascii"),
            )
            for key, value in headers.items()
        ],
    })

    def mutation_worker():

        with SessionLocal() as db:

            with authorized_transaction(
                db,
                request,
                RoleCode.OWNER,
            ) as auth:

                user = db.get(
                    User,
                    auth.user_id,
                )

                user.full_name = (
                    "Concurrent Test Update"
                )

                db.flush()

                mutation_locked.set()

                if not release_mutation.wait(
                    timeout=30
                ):

                    raise TimeoutError(
                        "Mutation release timed out."
                    )

    with ThreadPoolExecutor(
        max_workers=1
    ) as executor:

        future = executor.submit(
            mutation_worker
        )

        try:

            assert mutation_locked.wait(
                timeout=20
            ), "Mutation did not acquire its locks."

            with pytest.raises(
                OperationalError
            ) as exc:

                with SessionLocal() as db:

                    with db.begin():

                        db.execute(
                            text(
                                "SET LOCAL lock_timeout "
                                "= '1500ms'"
                            )
                        )

                        revoke_session(
                            db,
                            owner.user_id,
                            owner.session_id,
                        )

            assert (
                getattr(
                    exc.value.orig,
                    "sqlstate",
                    None,
                ) == "55P03"
            )

        finally:

            release_mutation.set()

        future.result(timeout=30)

    assert read_full_name(owner) == (
        "Concurrent Test Update"
    )

    with SessionLocal() as db:

        with db.begin():

            assert revoke_session(
                db,
                owner.user_id,
                owner.session_id,
            )

    response = client.get(
        "/protected",
        headers=auth_headers(owner),
    )

    assert response.status_code == 401
