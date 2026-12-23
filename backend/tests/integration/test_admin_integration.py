"""Integration tests for administrative authentication."""
from app.cli.main import main as cli_main

from app.cli.commands import (
    create_owner as create_owner_command,
    reset_owner_password as reset_owner_command,
)

import ipaddress

from http.cookies import SimpleCookie

from fastapi.testclient import TestClient

from sqlalchemy.exc import SQLAlchemyError

from app.modules.auth.models import AuthRateLimit

from app.modules.auth import recovery_service

from app.modules.auth.cookies import (
    get_session_cookie_name,
)

from app.modules.auth.rate_limit import (
    hash_rate_limit_identifier,
)

from app.modules.auth.session_security import (
    hash_session_token,
)
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace
from uuid import uuid4

import pytest

from sqlalchemy import delete, select, func

from app.db.session import SessionLocal

from app.modules.auth.models import (
    Role,
    User,
    UserSession,
)

from app.modules.auth.roles import RoleCode

from app.modules.auth.role_service import (
    seed_system_roles,
)

from app.modules.auth.provisioning_service import (
    provision_initial_owner,
    OwnerAlreadyExistsError,
    UsernameAlreadyExistsError,
)

from app.modules.auth.security import (
    hash_password,
    verify_password,
)


pytestmark = pytest.mark.integration

NEW_PASSWORD = "SyntheticRecoveryPassword!2026"

LOGIN_URL = "/api/v1/auth/login"

ME_URL = "/api/v1/auth/me"

TEST_PASSWORD = "SyntheticAdminPassword!2026"

TEST_FULL_NAME = "Synthetic Admin Integration User"


# --------------------------------------------------
# Helpers
# --------------------------------------------------


def read_owner_accounts():

    with SessionLocal() as db:

        return db.scalars(
            select(User)
            .join(Role, User.role_id == Role.id)
            .where(
                Role.code == RoleCode.OWNER.value
            )
        ).all()


def read_user(username):

    with SessionLocal() as db:

        return db.scalar(
            select(User)
            .where(User.username == username)
        )


def create_owner(username):

    with SessionLocal.begin() as db:

        result = provision_initial_owner(
            db,
            username=username,
            full_name=TEST_FULL_NAME,
            password=TEST_PASSWORD,
        )

    return result


# --------------------------------------------------
# Fixtures
# --------------------------------------------------



@pytest.fixture
def admin_accounts(integration_settings):
    """Provide isolated synthetic account identities."""

    if read_owner_accounts():

        pytest.fail(
            "An OWNER account already exists. "
            "Administrative integration tests aborted."
        )

    suffix = uuid4().hex

    username = f"admin_test_{suffix}"

    second_username = f"admin_alt_{suffix}"

    usernames = {
        username,
        second_username,
    }

    base_ip = int(
        ipaddress.IPv6Address("2001:db8::")
    )

    random_part = (
        uuid4().int & ((1 << 64) - 1)
    )

    client_ip = str(
        ipaddress.IPv6Address(
            base_ip | random_part
        )
    )

    account_hashes = {
        hash_rate_limit_identifier(
            "ACCOUNT",
            name,
            integration_settings,
        )
        for name in usernames
    }

    ip_hash = hash_rate_limit_identifier(
        "IP",
        client_ip,
        integration_settings,
    )

    with SessionLocal() as db:

        existing = db.scalar(
            select(User.id)
            .where(User.username.in_(usernames))
            .limit(1)
        )

        if existing is not None:

            pytest.fail(
                "Synthetic username collision."
            )

        existing_rate = db.scalar(
            select(AuthRateLimit.id)
            .where(
                AuthRateLimit.identifier_hash.in_(
                    account_hashes | {ip_hash}
                )
            )
            .limit(1)
        )

        if existing_rate is not None:

            pytest.fail(
                "Synthetic rate-limit identity collision."
            )

    print(
        f"\nSynthetic admin usernames: "
        f"{username}, {second_username}"
    )

    print(f"Synthetic client IP: {client_ip}")

    try:

        yield SimpleNamespace(
            username=username,
            second_username=second_username,
            usernames=usernames,
            password=TEST_PASSWORD,
            client_ip=client_ip,
        )

    finally:

        with SessionLocal.begin() as db:

            users = db.scalars(
                select(User)
                .where(
                    User.username.in_(usernames)
                )
                .with_for_update()
            ).all()

            if any(
                user.full_name != TEST_FULL_NAME
                for user in users
            ):

                raise RuntimeError(
                    "Unexpected account identity. "
                    "Cleanup aborted."
                )

            user_ids = [
                user.id for user in users
            ]

            if user_ids:

                db.execute(
                    delete(UserSession).where(
                        UserSession.user_id.in_(
                            user_ids
                        )
                    )
                )

                db.execute(
                    delete(User).where(
                        User.id.in_(user_ids)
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
                    AuthRateLimit.identifier_hash
                    == ip_hash,
                )
            )

        # Verify cleanup after commit.
        with SessionLocal() as db:

            remaining = db.scalar(
                select(func.count(User.id))
                .where(
                    User.username.in_(usernames)
                )
            )

            assert remaining == 0

            if user_ids:

                remaining_sessions = db.scalar(
                    select(func.count(UserSession.id))
                    .where(
                        UserSession.user_id.in_(
                            user_ids
                        )
                    )
                )

                assert remaining_sessions == 0

            remaining_rates = db.scalar(
                select(func.count(AuthRateLimit.id))
                .where(
                    AuthRateLimit.identifier_hash.in_(
                        account_hashes | {ip_hash}
                    )
                )
            )

            assert remaining_rates == 0

        assert not read_owner_accounts()

        print(
            "[PASS] Synthetic admin accounts, "
            "sessions and rate limits cleaned up."
        )
# --------------------------------------------------
# Role seeding tests
# --------------------------------------------------


def test_system_roles_seeded(integration_settings):

    with SessionLocal.begin() as db:

        result = seed_system_roles(db)

        assert result.total == len(RoleCode)

        assert (
            result.created + result.existing
            == result.total
        )

    with SessionLocal() as db:

        codes = set(
            db.scalars(
                select(Role.code)
            ).all()
        )

    expected_codes = {
        role.value for role in RoleCode
    }

    assert expected_codes.issubset(codes)


def test_role_seeding_is_idempotent(
    integration_settings,
):

    with SessionLocal.begin() as db:

        seed_system_roles(db)

    with SessionLocal() as db:

        before = dict(
            db.execute(
                select(Role.code, Role.id)
                .where(
                    Role.code.in_(
                        [role.value for role in RoleCode]
                    )
                )
            ).all()
        )

    with SessionLocal.begin() as db:

        result = seed_system_roles(db)

        assert result.created == 0

        assert result.existing == len(RoleCode)

    with SessionLocal() as db:

        after = dict(
            db.execute(
                select(Role.code, Role.id)
                .where(
                    Role.code.in_(
                        [role.value for role in RoleCode]
                    )
                )
            ).all()
        )

    assert before == after

    assert len(after) == len(RoleCode)


# --------------------------------------------------
# Owner provisioning tests
# --------------------------------------------------


def test_successful_owner_provisioning(
    admin_accounts,
):

    result = create_owner(
        admin_accounts.username
    )

    user = read_user(
        admin_accounts.username
    )

    assert user is not None

    assert user.id == result.user_id

    assert user.username == (
        admin_accounts.username
    )

    assert user.full_name == TEST_FULL_NAME

    assert user.is_active is True

    assert user.password_hash.startswith(
        "$argon2id$"
    )

    assert user.password_hash != TEST_PASSWORD

    assert verify_password(
        TEST_PASSWORD,
        user.password_hash,
    )

    owners = read_owner_accounts()

    assert len(owners) == 1

    assert owners[0].id == user.id


def test_duplicate_owner_rejected(
    admin_accounts,
):

    first = create_owner(
        admin_accounts.username
    )

    with pytest.raises(
        OwnerAlreadyExistsError
    ):

        create_owner(
            admin_accounts.second_username
        )

    owners = read_owner_accounts()

    assert len(owners) == 1

    assert owners[0].id == first.user_id

    assert read_user(
        admin_accounts.second_username
    ) is None


def test_inactive_owner_prevents_provisioning(
    admin_accounts,
):

    first = create_owner(
        admin_accounts.username
    )

    with SessionLocal.begin() as db:

        user = db.get(
            User,
            first.user_id,
        )

        user.is_active = False

    with pytest.raises(
        OwnerAlreadyExistsError
    ):

        create_owner(
            admin_accounts.second_username
        )

    owners = read_owner_accounts()

    assert len(owners) == 1

    assert owners[0].id == first.user_id

    assert owners[0].is_active is False


def test_duplicate_username_rejected(
    admin_accounts,
):

    with SessionLocal.begin() as db:

        viewer_role = db.scalar(
            select(Role)
            .where(
                Role.code == RoleCode.VIEWER.value
            )
        )

        assert viewer_role is not None

        user = User(
            username=admin_accounts.username,
            full_name=TEST_FULL_NAME,
            role_id=viewer_role.id,
            password_hash=hash_password(
                TEST_PASSWORD
            ),
            is_active=True,
        )

        db.add(user)

        db.flush()

        original_user_id = user.id

        original_role_id = viewer_role.id

    with pytest.raises(
        UsernameAlreadyExistsError
    ):

        create_owner(
            admin_accounts.username
        )

    existing = read_user(
        admin_accounts.username
    )

    assert existing.id == original_user_id

    assert existing.role_id == original_role_id

    assert not read_owner_accounts()


def test_owner_provisioning_rollback(
    admin_accounts,
):

    class SyntheticRollbackError(Exception):
        pass

    with pytest.raises(
        SyntheticRollbackError
    ):

        with SessionLocal.begin() as db:

            result = provision_initial_owner(
                db,
                username=admin_accounts.username,
                full_name=TEST_FULL_NAME,
                password=TEST_PASSWORD,
            )

            assert result.user_id is not None

            raise SyntheticRollbackError(
                "Force transaction rollback."
            )

    assert read_user(
        admin_accounts.username
    ) is None

    assert not read_owner_accounts()


def test_concurrent_owner_provisioning(
    admin_accounts,
):

    barrier = Barrier(2)

    def worker(username):

        barrier.wait(timeout=30)

        try:

            result = create_owner(username)

            return (
                "CREATED",
                result.user_id,
            )

        except OwnerAlreadyExistsError:

            return (
                "REJECTED",
                None,
            )

    with ThreadPoolExecutor(
        max_workers=2
    ) as executor:

        first = executor.submit(
            worker,
            admin_accounts.username,
        )

        second = executor.submit(
            worker,
            admin_accounts.second_username,
        )

        results = [
            first.result(timeout=60),
            second.result(timeout=60),
        ]

    statuses = sorted(
        status
        for status, _ in results
    )

    assert statuses == [
        "CREATED",
        "REJECTED",
    ]

    owners = read_owner_accounts()

    assert len(owners) == 1

    assert owners[0].username in (
        admin_accounts.usernames
    )

    winning_id = next(
        user_id
        for status, user_id in results
        if status == "CREATED"
    )

    assert owners[0].id == winning_id


    # --------------------------------------------------
# Password recovery helpers
# --------------------------------------------------


def recover_owner(
    username,
    password=NEW_PASSWORD,
):

    with SessionLocal.begin() as db:

        result = recovery_service.reset_owner_password(
            db,
            username=username,
            new_password=password,
        )

    return result


def create_viewer(username):

    with SessionLocal.begin() as db:

        role = db.scalar(
            select(Role)
            .where(
                Role.code == RoleCode.VIEWER.value
            )
        )

        assert role is not None

        user = User(
            username=username,
            full_name=TEST_FULL_NAME,
            role_id=role.id,
            password_hash=hash_password(
                TEST_PASSWORD
            ),
            is_active=True,
        )

        db.add(user)

        db.flush()

        user_id = user.id

    return user_id


def read_sessions(user_id):

    with SessionLocal() as db:

        return db.scalars(
            select(UserSession)
            .where(
                UserSession.user_id == user_id
            )
        ).all()


def submit_admin_login(
    live_app,
    admin_accounts,
    settings,
    username,
    password,
):

    client = TestClient(
        live_app,
        base_url="https://testserver",
        client=(
            admin_accounts.client_ip,
            12345,
        ),
    )

    try:

        response = client.post(
            LOGIN_URL,
            headers={
                "Origin": settings.AUTH_ALLOWED_ORIGIN,
            },
            json={
                "username": username,
                "password": password,
            },
        )

        assert response.headers[
            "cache-control"
        ] == "no-store"

        return response

    finally:

        client.close()


def create_login_token(
    live_app,
    admin_accounts,
    settings,
    username,
    password=TEST_PASSWORD,
):

    response = submit_admin_login(
        live_app,
        admin_accounts,
        settings,
        username,
        password,
    )

    assert response.status_code == 200

    cookie_name = get_session_cookie_name(
        settings
    )

    cookie = SimpleCookie()

    cookie.load(
        response.headers["set-cookie"]
    )

    token = cookie[cookie_name].value

    assert len(token) == 43

    return token


def submit_profile_request(
    live_app,
    admin_accounts,
    settings,
    token,
):

    client = TestClient(
        live_app,
        base_url="https://testserver",
        client=(
            admin_accounts.client_ip,
            12345,
        ),
    )

    cookie_name = get_session_cookie_name(
        settings
    )

    try:

        response = client.get(
            ME_URL,
            headers={
                "Cookie": (
                    f"{cookie_name}={token}"
                ),
            },
        )

        assert response.headers[
            "cache-control"
        ] == "no-store"

        return response

    finally:

        client.close()


def test_recovery_updates_password(
    admin_accounts,
):

    owner = create_owner(
        admin_accounts.username
    )

    before = read_user(
        admin_accounts.username
    )

    result = recover_owner(
        admin_accounts.username
    )

    after = read_user(
        admin_accounts.username
    )

    assert result.user_id == owner.user_id

    assert result.username == (
        admin_accounts.username
    )

    assert after.id == before.id

    assert after.role_id == before.role_id

    assert after.is_active is True

    assert after.password_hash.startswith(
        "$argon2id$"
    )

    assert (
        after.password_hash
        != before.password_hash
    )

    assert verify_password(
        NEW_PASSWORD,
        after.password_hash,
    )

    assert not verify_password(
        TEST_PASSWORD,
        after.password_hash,
    )

    assert (
        after.password_changed_at
        > before.password_changed_at
    )

    assert result.revoked_sessions == 0


def test_recovery_rejects_old_password(
    admin_accounts,
    live_app,
    integration_settings,
):

    create_owner(
        admin_accounts.username
    )

    recover_owner(
        admin_accounts.username
    )

    response = submit_admin_login(
        live_app,
        admin_accounts,
        integration_settings,
        admin_accounts.username,
        TEST_PASSWORD,
    )

    assert response.status_code == 401

    assert response.json() == {
        "detail": "Invalid username or password."
    }

    assert "set-cookie" not in response.headers


def test_recovery_accepts_new_password(
    admin_accounts,
    live_app,
    integration_settings,
):

    owner = create_owner(
        admin_accounts.username
    )

    recover_owner(
        admin_accounts.username
    )

    response = submit_admin_login(
        live_app,
        admin_accounts,
        integration_settings,
        admin_accounts.username,
        NEW_PASSWORD,
    )

    assert response.status_code == 200

    assert response.json()["user"]["id"] == (
        str(owner.user_id)
    )

    assert response.json()["user"]["username"] == (
        admin_accounts.username
    )

    assert response.json()["user"]["role"]["code"] == (
        "OWNER"
    )

    assert "set-cookie" in response.headers


def test_recovery_revokes_all_sessions(
    admin_accounts,
    live_app,
    integration_settings,
):

    owner = create_owner(
        admin_accounts.username
    )

    tokens = [
        create_login_token(
            live_app,
            admin_accounts,
            integration_settings,
            admin_accounts.username,
        )
        for _ in range(3)
    ]

    assert len(set(tokens)) == 3

    sessions_before = read_sessions(
        owner.user_id
    )

    assert len(sessions_before) == 3

    assert all(
        session.revoked_at is None
        for session in sessions_before
    )

    assert {
        session.token_hash
        for session in sessions_before
    } == {
        hash_session_token(token)
        for token in tokens
    }

    for token in tokens:

        response = submit_profile_request(
            live_app,
            admin_accounts,
            integration_settings,
            token,
        )

        assert response.status_code == 200

    result = recover_owner(
        admin_accounts.username
    )

    assert result.revoked_sessions == 3

    sessions_after = read_sessions(
        owner.user_id
    )

    assert len(sessions_after) == 3

    assert all(
        session.revoked_at is not None
        for session in sessions_after
    )

    for token in tokens:

        response = submit_profile_request(
            live_app,
            admin_accounts,
            integration_settings,
            token,
        )

        assert response.status_code == 401

def test_recovery_rejects_inactive_owner(
    admin_accounts,
):

    owner = create_owner(
        admin_accounts.username
    )

    with SessionLocal.begin() as db:

        user = db.get(
            User,
            owner.user_id,
        )

        user.is_active = False

    before = read_user(
        admin_accounts.username
    )

    with pytest.raises(
        recovery_service.InactiveOwnerError
    ):

        recover_owner(
            admin_accounts.username
        )

    after = read_user(
        admin_accounts.username
    )

    assert after.is_active is False

    assert (
        after.password_hash
        == before.password_hash
    )

    assert (
        after.password_changed_at
        == before.password_changed_at
    )


def test_recovery_rejects_non_owner(
    admin_accounts,
):

    viewer_id = create_viewer(
        admin_accounts.username
    )

    before = read_user(
        admin_accounts.username
    )

    with pytest.raises(
        recovery_service.OwnerNotFoundError
    ):

        recover_owner(
            admin_accounts.username
        )

    after = read_user(
        admin_accounts.username
    )

    assert after.id == viewer_id

    assert (
        after.password_hash
        == before.password_hash
    )

    assert (
        after.password_changed_at
        == before.password_changed_at
    )

    assert after.role_id == before.role_id


def test_recovery_preserves_other_accounts(
    admin_accounts,
    live_app,
    integration_settings,
):

    owner = create_owner(
        admin_accounts.username
    )

    viewer_id = create_viewer(
        admin_accounts.second_username
    )

    owner_token = create_login_token(
        live_app,
        admin_accounts,
        integration_settings,
        admin_accounts.username,
    )

    viewer_token = create_login_token(
        live_app,
        admin_accounts,
        integration_settings,
        admin_accounts.second_username,
    )

    viewer_before = read_user(
        admin_accounts.second_username
    )

    result = recover_owner(
        admin_accounts.username
    )

    assert result.user_id == owner.user_id

    assert result.revoked_sessions == 1

    viewer_after = read_user(
        admin_accounts.second_username
    )

    assert viewer_after.id == viewer_id

    assert (
        viewer_after.password_hash
        == viewer_before.password_hash
    )

    assert (
        viewer_after.password_changed_at
        == viewer_before.password_changed_at
    )

    viewer_sessions = read_sessions(
        viewer_id
    )

    assert len(viewer_sessions) == 1

    assert viewer_sessions[0].revoked_at is None

    owner_response = submit_profile_request(
        live_app,
        admin_accounts,
        integration_settings,
        owner_token,
    )

    viewer_response = submit_profile_request(
        live_app,
        admin_accounts,
        integration_settings,
        viewer_token,
    )

    assert owner_response.status_code == 401

    assert viewer_response.status_code == 200

    assert viewer_response.json()["id"] == (
        str(viewer_id)
    )


def test_recovery_rolls_back_on_revocation_failure(
    admin_accounts,
    live_app,
    integration_settings,
    monkeypatch,
):

    owner = create_owner(
        admin_accounts.username
    )

    tokens = [
        create_login_token(
            live_app,
            admin_accounts,
            integration_settings,
            admin_accounts.username,
        )
        for _ in range(2)
    ]

    before = read_user(
        admin_accounts.username
    )

    original_revoke = (
        recovery_service.revoke_all_sessions
    )

    def failing_revoke(db, user_id):

        revoked = original_revoke(
            db,
            user_id,
        )

        assert revoked == 2

        db.flush()

        raise SQLAlchemyError(
            "Synthetic session revocation failure."
        )

    monkeypatch.setattr(
        recovery_service,
        "revoke_all_sessions",
        failing_revoke,
    )

    with pytest.raises(
        SQLAlchemyError,
        match="Synthetic session revocation failure",
    ):

        recover_owner(
            admin_accounts.username
        )

    after = read_user(
        admin_accounts.username
    )

    assert (
        after.password_hash
        == before.password_hash
    )

    assert (
        after.password_changed_at
        == before.password_changed_at
    )

    assert verify_password(
        TEST_PASSWORD,
        after.password_hash,
    )

    assert not verify_password(
        NEW_PASSWORD,
        after.password_hash,
    )

    sessions = read_sessions(
        owner.user_id
    )

    assert len(sessions) == 2

    assert all(
        session.revoked_at is None
        for session in sessions
    )

    for token in tokens:

        response = submit_profile_request(
            live_app,
            admin_accounts,
            integration_settings,
            token,
        )

        assert response.status_code == 200

# --------------------------------------------------
# Administrative CLI integration helpers
# --------------------------------------------------


def mock_owner_creation_input(
    monkeypatch,
    username,
):

    answers = iter([
        username,
        TEST_FULL_NAME,
        "CREATE",
    ])

    passwords = iter([
        TEST_PASSWORD,
        TEST_PASSWORD,
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt="": next(answers),
    )

    monkeypatch.setattr(
        create_owner_command,
        "getpass",
        lambda prompt="": next(passwords),
    )


def mock_owner_recovery_input(
    monkeypatch,
    username,
):

    answers = iter([
        username,
        "RESET",
    ])

    passwords = iter([
        NEW_PASSWORD,
        NEW_PASSWORD,
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt="": next(answers),
    )

    monkeypatch.setattr(
        reset_owner_command,
        "getpass",
        lambda prompt="": next(passwords),
    )


def test_cli_seed_roles(
    integration_settings,
    capsys,
):

    with SessionLocal() as db:

        before = dict(
            db.execute(
                select(Role.code, Role.id)
                .where(
                    Role.code.in_(
                        [role.value for role in RoleCode]
                    )
                )
            ).all()
        )

    assert len(before) == len(RoleCode)

    exit_code = cli_main(["seed-roles"])

    assert exit_code == 0

    output = capsys.readouterr()

    assert "[SUCCESS]" in output.out

    with SessionLocal() as db:

        after = dict(
            db.execute(
                select(Role.code, Role.id)
                .where(
                    Role.code.in_(
                        [role.value for role in RoleCode]
                    )
                )
            ).all()
        )

    assert before == after

    assert len(after) == len(RoleCode)

def test_cli_create_owner(
    admin_accounts,
    monkeypatch,
    capsys,
):

    mock_owner_creation_input(
        monkeypatch,
        admin_accounts.username,
    )

    exit_code = cli_main(["create-owner"])

    assert exit_code == 0

    output = capsys.readouterr()

    assert "[SUCCESS]" in output.out

    assert TEST_PASSWORD not in output.out

    assert TEST_PASSWORD not in output.err

    user = read_user(
        admin_accounts.username
    )

    assert user is not None

    assert user.is_active is True

    assert user.full_name == TEST_FULL_NAME

    assert user.password_hash.startswith(
        "$argon2id$"
    )

    assert verify_password(
        TEST_PASSWORD,
        user.password_hash,
    )

    owners = read_owner_accounts()

    assert len(owners) == 1

    assert owners[0].id == user.id

def test_cli_duplicate_owner_rejected(
    admin_accounts,
    monkeypatch,
    capsys,
):

    original = create_owner(
        admin_accounts.username
    )

    before = read_user(
        admin_accounts.username
    )

    mock_owner_creation_input(
        monkeypatch,
        admin_accounts.second_username,
    )

    exit_code = cli_main(["create-owner"])

    assert exit_code == 1

    output = capsys.readouterr()

    assert "[ERROR]" in output.err

    assert "already exists" in output.err

    assert "[SUCCESS]" not in output.out

    owners = read_owner_accounts()

    assert len(owners) == 1

    assert owners[0].id == original.user_id

    assert read_user(
        admin_accounts.second_username
    ) is None

    after = read_user(
        admin_accounts.username
    )

    assert after.password_hash == (
        before.password_hash
    )

    assert after.role_id == before.role_id

def test_cli_reset_owner_password(
    admin_accounts,
    live_app,
    integration_settings,
    monkeypatch,
    capsys,
):

    owner = create_owner(
        admin_accounts.username
    )

    tokens = [
        create_login_token(
            live_app,
            admin_accounts,
            integration_settings,
            admin_accounts.username,
        )
        for _ in range(2)
    ]

    before = read_user(
        admin_accounts.username
    )

    mock_owner_recovery_input(
        monkeypatch,
        admin_accounts.username,
    )

    exit_code = cli_main([
        "reset-owner-password"
    ])

    assert exit_code == 0

    output = capsys.readouterr()

    assert "[SUCCESS]" in output.out

    assert "Revoked sessions: 2" in output.out

    assert NEW_PASSWORD not in output.out

    assert NEW_PASSWORD not in output.err

    after = read_user(
        admin_accounts.username
    )

    assert after.id == before.id

    assert after.role_id == before.role_id

    assert after.password_hash != (
        before.password_hash
    )

    assert verify_password(
        NEW_PASSWORD,
        after.password_hash,
    )

    assert not verify_password(
        TEST_PASSWORD,
        after.password_hash,
    )

    sessions = read_sessions(
        owner.user_id
    )

    assert len(sessions) == 2

    assert all(
        session.revoked_at is not None
        for session in sessions
    )

    for token in tokens:

        response = submit_profile_request(
            live_app,
            admin_accounts,
            integration_settings,
            token,
        )

        assert response.status_code == 401

    response = submit_admin_login(
        live_app,
        admin_accounts,
        integration_settings,
        admin_accounts.username,
        NEW_PASSWORD,
    )

    assert response.status_code == 200