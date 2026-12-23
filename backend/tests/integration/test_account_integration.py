"""HTTP-to-PostgreSQL account integration tests."""
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import timedelta
from http.cookies import SimpleCookie
from threading import Barrier
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import SessionLocal
from app.modules.auth import password_change_service as password_service
from app.modules.auth.cookies import get_session_cookie_name
from app.modules.auth.models import User, UserSession
from app.modules.auth.security import verify_password
from app.modules.auth.session_security import hash_session_token, utc_now

pytestmark = pytest.mark.integration
AUTH_URL = "/api/v1/auth"
LOGIN_URL = f"{AUTH_URL}/login"
ME_URL = f"{AUTH_URL}/me"
CSRF_URL = f"{AUTH_URL}/csrf"
LOGOUT_URL = f"{AUTH_URL}/logout"
LOGOUT_ALL_URL = f"{AUTH_URL}/logout-all"
SESSIONS_URL = f"{AUTH_URL}/sessions"
PASSWORD_URL = f"{AUTH_URL}/change-password"
ACTIVITY_URL = f"{AUTH_URL}/activity"
NEW_PASSWORD = "SyntheticNewPassword!2026"
ALTERNATE_PASSWORD = "SyntheticAlternatePassword!2026"
WRONG_PASSWORD = "SyntheticIncorrectPassword!2026"


def assert_no_store(response):
    assert response.headers["Cache-Control"] == "no-store"


def assert_cookie_cleared(response, settings):
    cookie_name = get_session_cookie_name(settings)
    cookie = SimpleCookie()
    cookie.load(response.headers["set-cookie"])
    assert cookie_name in cookie
    assert cookie[cookie_name].value == ""
    assert cookie[cookie_name]["max-age"] == "0"


def read_session(session_id):
    with SessionLocal() as db:
        session = db.get(UserSession, session_id)
        assert session is not None
        return session


def read_user(user_id):
    with SessionLocal() as db:
        user = db.get(User, user_id)
        assert user is not None
        return user


def auth_headers(identity, *, csrf=True):
    headers = {"Origin": identity.origin,
               "Cookie": f"{identity.cookie_name}={identity.token}"}
    if csrf:
        headers["X-CSRF-Token"] = identity.csrf_token
    return headers


def assert_session_active(identity):
    response = identity.client.get(ME_URL, headers=auth_headers(identity))
    assert response.status_code == 200
    assert response.json()["id"] == str(identity.user_id)
    assert read_session(identity.session_id).revoked_at is None
    assert_no_store(response)


def assert_session_revoked(identity):
    response = identity.client.get(ME_URL, headers=auth_headers(identity))
    assert response.status_code == 401
    assert read_session(identity.session_id).revoked_at is not None
    assert_no_store(response)


@pytest.fixture
def login_identity(live_app, test_account, integration_settings):
    with ExitStack() as stack:
        def factory(account=None):
            if account is None:
                account = test_account
            http_client = TestClient(live_app, base_url="https://testserver",
                                     client=(account.client_ip, 12345))
            stack.callback(http_client.close)
            origin = integration_settings.AUTH_ALLOWED_ORIGIN
            response = http_client.post(LOGIN_URL, headers={"Origin": origin},
                json={"username": account.username, "password": account.password})
            assert response.status_code == 200
            assert_no_store(response)
            data = response.json()
            cookie_name = get_session_cookie_name(integration_settings)
            cookie = SimpleCookie()
            cookie.load(response.headers["set-cookie"])
            token = cookie[cookie_name].value
            with SessionLocal() as db:
                session = db.scalar(select(UserSession).where(
                    UserSession.user_id == account.user_id,
                    UserSession.token_hash == hash_session_token(token)))
                assert session is not None
                assert session.csrf_token == data["csrf_token"]
                return SimpleNamespace(client=http_client, user_id=account.user_id,
                    username=account.username, session_id=session.id, token=token,
                    csrf_token=data["csrf_token"], cookie_name=cookie_name,
                    origin=origin, expires_at=session.expires_at)
        yield factory


def test_account_profile(login_identity, test_account):
    identity = login_identity()
    response = identity.client.get(ME_URL, headers=auth_headers(identity))
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_account.user_id)
    assert data["username"] == test_account.username
    assert data["is_active"] is True
    assert data["last_login_at"] is not None
    assert data["role"]["id"] == str(read_user(identity.user_id).role_id)
    for key in ("password_hash", "csrf_token", "session_token"):
        assert key not in data
    assert identity.token not in response.text
    assert_no_store(response)


def test_account_profile_without_cookie(client):
    response = client.get(ME_URL)
    assert response.status_code == 401
    assert_no_store(response)


def test_account_csrf_recovery(login_identity):
    first, second = login_identity(), login_identity()
    for identity in (first, second):
        response = identity.client.get(CSRF_URL, headers=auth_headers(identity, csrf=False))
        assert response.status_code == 200
        assert response.json() == {"csrf_token": identity.csrf_token}
        assert "set-cookie" not in response.headers
        assert_no_store(response)
    assert first.csrf_token != second.csrf_token


def test_account_list_active_sessions(login_identity):
    first, second, third = login_identity(), login_identity(), login_identity()
    response = first.client.get(SESSIONS_URL, headers=auth_headers(first))
    assert response.status_code == 200
    sessions = response.json()["sessions"]
    assert len(sessions) == 3
    assert {s["id"] for s in sessions} == {str(i.session_id) for i in (first, second, third)}
    for session in sessions:
        for key in ("token_hash", "csrf_token", "session_token"):
            assert key not in session
    assert_no_store(response)


def test_account_current_session_indicator(login_identity):
    first, second = login_identity(), login_identity()
    for identity in (first, second):
        response = identity.client.get(SESSIONS_URL, headers=auth_headers(identity))
        assert response.status_code == 200
        current = [s for s in response.json()["sessions"] if s["is_current"]]
        assert len(current) == 1
        assert current[0]["id"] == str(identity.session_id)


def test_account_session_listing_isolation(login_identity, second_account):
    first, second = login_identity(), login_identity(second_account)
    for identity, other in ((first, second), (second, first)):
        response = identity.client.get(SESSIONS_URL, headers=auth_headers(identity))
        assert response.status_code == 200
        ids = {s["id"] for s in response.json()["sessions"]}
        assert ids == {str(identity.session_id)}
        assert str(other.session_id) not in ids
        assert_no_store(response)


def test_account_logout_current_session(login_identity, integration_settings):
    identity = login_identity()
    response = identity.client.post(LOGOUT_URL, headers=auth_headers(identity))
    assert response.status_code == 200
    assert response.json() == {"message": "Logged out successfully."}
    assert_cookie_cleared(response, integration_settings)
    assert read_session(identity.session_id).revoked_at is not None
    assert_no_store(response)


def test_account_logged_out_token_rejected(login_identity):
    identity = login_identity()
    response = identity.client.post(LOGOUT_URL, headers=auth_headers(identity))
    assert response.status_code == 200
    assert_session_revoked(identity)


def test_account_logout_preserves_other_sessions(login_identity):
    first, second, third = login_identity(), login_identity(), login_identity()
    response = first.client.post(LOGOUT_URL, headers=auth_headers(first))
    assert response.status_code == 200
    assert_session_revoked(first)
    assert_session_active(second)
    assert_session_active(third)


def test_account_logout_all(login_identity, second_account, integration_settings):
    first, second, third = login_identity(), login_identity(), login_identity()
    other = login_identity(second_account)
    response = first.client.post(LOGOUT_ALL_URL, headers=auth_headers(first))
    assert response.status_code == 200
    assert response.json() == {"message": "Logged out from all devices."}
    assert_cookie_cleared(response, integration_settings)
    for identity in (first, second, third):
        assert_session_revoked(identity)
    assert_session_active(other)
    assert_no_store(response)


def test_account_revoke_owned_session(login_identity):
    first, second = login_identity(), login_identity()
    response = first.client.delete(f"{SESSIONS_URL}/{second.session_id}", headers=auth_headers(first))
    assert response.status_code == 200
    assert response.json() == {"message": "Session revoked successfully."}
    assert "set-cookie" not in response.headers
    assert_session_active(first)
    assert_session_revoked(second)
    listing = first.client.get(SESSIONS_URL, headers=auth_headers(first))
    assert listing.status_code == 200
    assert {s["id"] for s in listing.json()["sessions"]} == {str(first.session_id)}
    assert_no_store(response)


def test_account_revoke_current_session(login_identity, integration_settings):
    identity = login_identity()
    response = identity.client.delete(f"{SESSIONS_URL}/{identity.session_id}", headers=auth_headers(identity))
    assert response.status_code == 200
    assert_cookie_cleared(response, integration_settings)
    assert_session_revoked(identity)
    assert_no_store(response)


def test_account_revoke_foreign_session_denied(login_identity, second_account):
    first, other = login_identity(), login_identity(second_account)
    response = first.client.delete(f"{SESSIONS_URL}/{other.session_id}", headers=auth_headers(first))
    assert response.status_code == 404
    assert response.json() == {"detail": "Session not found."}
    assert "set-cookie" not in response.headers
    assert_session_active(first)
    assert_session_active(other)
    assert_no_store(response)


def test_account_revoke_unknown_session(login_identity):
    identity = login_identity()
    response = identity.client.delete(f"{SESSIONS_URL}/{uuid.uuid4()}", headers=auth_headers(identity))
    assert response.status_code == 404
    assert response.json() == {"detail": "Session not found."}
    assert_session_active(identity)
    assert_no_store(response)


def test_account_logout_missing_csrf(login_identity):
    identity = login_identity()
    response = identity.client.post(LOGOUT_URL, headers=auth_headers(identity, csrf=False))
    assert response.status_code == 403
    assert "set-cookie" not in response.headers
    assert_session_active(identity)
    assert_no_store(response)


def test_account_revoke_invalid_csrf(login_identity):
    first, second = login_identity(), login_identity()
    headers = auth_headers(first)
    headers["X-CSRF-Token"] = second.csrf_token
    response = first.client.delete(f"{SESSIONS_URL}/{second.session_id}", headers=headers)
    assert response.status_code == 403
    assert "set-cookie" not in response.headers
    assert_session_active(first)
    assert_session_active(second)
    assert_no_store(response)


def submit_password_change(identity, current_password, new_password=NEW_PASSWORD, *, csrf=True):
    response = identity.client.post(PASSWORD_URL, headers=auth_headers(identity, csrf=csrf),
        json={"current_password": current_password, "new_password": new_password})
    assert_no_store(response)
    return response


def submit_login(live_app, account, settings, password):
    client = TestClient(live_app, base_url="https://testserver", client=(account.client_ip, 12345))
    try:
        response = client.post(LOGIN_URL, headers={"Origin": settings.AUTH_ALLOWED_ORIGIN},
            json={"username": account.username, "password": password})
        assert_no_store(response)
        return response
    finally:
        client.close()


def test_password_change_success(login_identity, test_account, integration_settings):
    identity = login_identity()
    response = submit_password_change(identity, test_account.password)
    assert response.status_code == 200
    assert response.json() == {"message": "Password changed successfully. Please log in again."}
    assert_cookie_cleared(response, integration_settings)
    assert_session_revoked(identity)


def test_password_change_hash_persisted(login_identity, test_account):
    identity = login_identity()
    before = read_user(identity.user_id)
    assert submit_password_change(identity, test_account.password).status_code == 200
    after = read_user(identity.user_id)
    assert after.password_hash != before.password_hash
    assert after.password_hash.startswith("$argon2id$")
    assert verify_password(NEW_PASSWORD, after.password_hash)
    assert not verify_password(test_account.password, after.password_hash)
    assert after.password_changed_at > before.password_changed_at


def test_password_change_old_password_rejected(login_identity, test_account, live_app, integration_settings):
    identity = login_identity()
    assert submit_password_change(identity, test_account.password).status_code == 200
    assert submit_login(live_app, test_account, integration_settings, test_account.password).status_code == 401


def test_password_change_new_password_accepted(login_identity, test_account, live_app, integration_settings):
    identity = login_identity()
    assert submit_password_change(identity, test_account.password).status_code == 200
    response = submit_login(live_app, test_account, integration_settings, NEW_PASSWORD)
    assert response.status_code == 200
    assert response.json()["user"]["id"] == str(identity.user_id)


def test_password_change_revokes_all_sessions(login_identity, test_account):
    first, second, third = login_identity(), login_identity(), login_identity()
    assert submit_password_change(first, test_account.password).status_code == 200
    for identity in (first, second, third):
        assert_session_revoked(identity)


def test_password_change_wrong_current_password(login_identity):
    identity = login_identity()
    before = read_user(identity.user_id)
    response = submit_password_change(identity, WRONG_PASSWORD)
    assert response.status_code == 400
    assert response.json() == {"detail": "Current password is incorrect."}
    after = read_user(identity.user_id)
    assert after.password_hash == before.password_hash
    assert after.password_changed_at == before.password_changed_at
    assert "set-cookie" not in response.headers
    assert_session_active(identity)


def test_password_change_failures_persist(login_identity, test_account, integration_settings):
    first, second = login_identity(), login_identity()
    for attempt in range(integration_settings.AUTH_ACCOUNT_MAX_FAILURES):
        identity = first if attempt % 2 == 0 else second
        assert submit_password_change(identity, WRONG_PASSWORD).status_code == 400
    response = submit_password_change(second, test_account.password)
    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) > 0
    assert_session_active(first)
    assert_session_active(second)


def test_password_change_rate_limit(login_identity, test_account, integration_settings):
    identity = login_identity()
    before = read_user(identity.user_id)
    for _ in range(integration_settings.AUTH_ACCOUNT_MAX_FAILURES):
        assert submit_password_change(identity, WRONG_PASSWORD).status_code == 400
    response = submit_password_change(identity, test_account.password)
    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) > 0
    after = read_user(identity.user_id)
    assert after.password_hash == before.password_hash
    assert after.password_changed_at == before.password_changed_at
    assert_session_active(identity)


def test_password_change_shared_login_rate_limit(login_identity, test_account, live_app, integration_settings):
    identity = login_identity()
    for _ in range(integration_settings.AUTH_ACCOUNT_MAX_FAILURES - 1):
        assert submit_login(live_app, test_account, integration_settings, WRONG_PASSWORD).status_code == 401
    assert submit_password_change(identity, WRONG_PASSWORD).status_code == 400
    assert submit_password_change(identity, test_account.password).status_code == 429
    assert submit_login(live_app, test_account, integration_settings, test_account.password).status_code == 429


def test_password_change_missing_csrf(login_identity, test_account):
    identity = login_identity()
    before = read_user(identity.user_id)
    assert submit_password_change(identity, test_account.password, csrf=False).status_code == 403
    assert read_user(identity.user_id).password_hash == before.password_hash
    assert_session_active(identity)


def test_password_change_invalid_new_password(login_identity, test_account):
    identity = login_identity()
    before = read_user(identity.user_id)
    response = submit_password_change(identity, test_account.password, new_password="short")
    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid authentication request."}
    assert read_user(identity.user_id).password_hash == before.password_hash
    assert_session_active(identity)


def test_password_change_expired_session(login_identity, test_account):
    identity = login_identity()
    before = read_user(identity.user_id)
    now = utc_now()
    with SessionLocal.begin() as db:
        session = db.get(UserSession, identity.session_id)
        session.created_at = now - timedelta(hours=13)
        session.last_activity_at = now - timedelta(hours=2)
        session.expires_at = now - timedelta(hours=1)
    assert submit_password_change(identity, test_account.password).status_code == 401
    assert read_user(identity.user_id).password_hash == before.password_hash


def test_password_change_account_isolation(login_identity, test_account, second_account):
    first, other = login_identity(), login_identity(second_account)
    before = read_user(other.user_id)
    assert submit_password_change(first, test_account.password).status_code == 200
    after = read_user(other.user_id)
    assert after.password_hash == before.password_hash
    assert after.password_changed_at == before.password_changed_at
    assert verify_password(second_account.password, after.password_hash)
    assert_session_revoked(first)
    assert_session_active(other)


def test_password_change_revocation_failure_rolls_back(login_identity, test_account, monkeypatch):
    first, second = login_identity(), login_identity()
    before = read_user(first.user_id)
    original_revoke = password_service.revoke_all_sessions

    def fail_after_revocation(db, user_id):
        assert user_id == first.user_id
        original_revoke(db, user_id)
        db.flush()
        raise SQLAlchemyError("Synthetic revocation failure")

    monkeypatch.setattr(password_service, "revoke_all_sessions", fail_after_revocation)
    response = submit_password_change(first, test_account.password)
    assert response.status_code == 503
    assert response.headers["Retry-After"] == "3"
    assert "Synthetic revocation failure" not in response.text
    assert "set-cookie" not in response.headers
    after = read_user(first.user_id)
    assert after.password_hash == before.password_hash
    assert after.password_changed_at == before.password_changed_at
    assert verify_password(test_account.password, after.password_hash)
    assert_session_active(first)
    assert_session_active(second)


def test_password_change_concurrent_requests(login_identity, test_account):
    first, second = login_identity(), login_identity()
    barrier = Barrier(2)

    def change(identity, new_password):
        barrier.wait(timeout=15)
        response = submit_password_change(identity, test_account.password, new_password=new_password)
        return response.status_code, new_password

    with ThreadPoolExecutor(max_workers=2) as executor:
        first_future = executor.submit(change, first, NEW_PASSWORD)
        second_future = executor.submit(change, second, ALTERNATE_PASSWORD)
        results = [first_future.result(timeout=60), second_future.result(timeout=60)]
    successful = [password for status, password in results if status == 200]
    assert len(successful) == 1
    assert sorted(status for status, _ in results) == [200, 401]
    user = read_user(first.user_id)
    assert verify_password(successful[0], user.password_hash)
    assert not verify_password(test_account.password, user.password_hash)
    assert_session_revoked(first)
    assert_session_revoked(second)


def test_password_change_concurrent_login(login_identity, test_account, live_app, integration_settings):
    identity = login_identity()
    barrier = Barrier(2)

    def change():
        barrier.wait(timeout=15)
        return submit_password_change(identity, test_account.password)

    def login():
        barrier.wait(timeout=15)
        return submit_login(live_app, test_account, integration_settings, test_account.password)

    with ThreadPoolExecutor(max_workers=2) as executor:
        change_future = executor.submit(change)
        login_future = executor.submit(login)
        change_response = change_future.result(timeout=60)
        login_response = login_future.result(timeout=60)
    assert change_response.status_code == 200
    assert login_response.status_code in (200, 401)
    assert verify_password(NEW_PASSWORD, read_user(identity.user_id).password_hash)
    assert_session_revoked(identity)
    with SessionLocal() as db:
        active_sessions = db.scalars(select(UserSession).where(
            UserSession.user_id == identity.user_id, UserSession.revoked_at.is_(None))).all()
        assert active_sessions == []
    if login_response.status_code == 200:
        cookie = SimpleCookie()
        cookie.load(login_response.headers["set-cookie"])
        token = cookie[identity.cookie_name].value
        response = identity.client.get(ME_URL, headers={"Cookie": f"{identity.cookie_name}={token}"})
        assert response.status_code == 401
    assert submit_login(live_app, test_account, integration_settings, NEW_PASSWORD).status_code == 200


# Step 12.21.6C: session activity and expiration.
def set_session_age(identity, *, created_minutes=10, idle_minutes=5):
    now = utc_now()
    with SessionLocal.begin() as db:
        session = db.get(UserSession, identity.session_id)
        assert session is not None
        assert session.user_id == identity.user_id
        session.created_at = now - timedelta(minutes=created_minutes)
        session.last_activity_at = now - timedelta(minutes=idle_minutes)
        session.expires_at = session.created_at + timedelta(hours=12)
    return read_session(identity.session_id)


def submit_activity(identity, headers=None):
    response = identity.client.post(
        ACTIVITY_URL,
        headers=auth_headers(identity) if headers is None else headers,
    )
    assert_no_store(response)
    assert 'set-cookie' not in response.headers
    return response


def assert_activity_unchanged(identity, before):
    after = read_session(identity.session_id)
    assert after.last_activity_at == before.last_activity_at
    assert after.expires_at == before.expires_at
    assert after.revoked_at == before.revoked_at


def test_activity_success(login_identity):
    identity = login_identity()
    response = submit_activity(identity)
    assert response.status_code == 200
    assert response.json() == {'message': 'Session activity acknowledged.'}


def test_activity_timestamp_persisted(login_identity):
    identity = login_identity()
    before = set_session_age(identity)
    start = utc_now()
    assert submit_activity(identity).status_code == 200
    after = read_session(identity.session_id)
    assert after.last_activity_at > before.last_activity_at
    assert start <= after.last_activity_at <= utc_now()
    assert after.expires_at == before.expires_at


def test_activity_update_throttled(login_identity):
    identity = login_identity()
    set_session_age(identity)
    assert submit_activity(identity).status_code == 200
    before = read_session(identity.session_id)
    assert utc_now() - before.last_activity_at < timedelta(seconds=60)
    assert submit_activity(identity).status_code == 200
    assert_activity_unchanged(identity, before)


def test_activity_profile_is_passive(login_identity):
    identity = login_identity()
    before = set_session_age(identity)
    assert identity.client.get(ME_URL, headers=auth_headers(identity)).status_code == 200
    assert_activity_unchanged(identity, before)


def test_activity_session_listing_is_passive(login_identity):
    identity = login_identity()
    before = set_session_age(identity)
    assert identity.client.get(SESSIONS_URL, headers=auth_headers(identity)).status_code == 200
    assert_activity_unchanged(identity, before)


def test_activity_missing_csrf(login_identity):
    identity = login_identity()
    before = set_session_age(identity)
    assert submit_activity(identity, auth_headers(identity, csrf=False)).status_code == 403
    assert_activity_unchanged(identity, before)


def test_activity_wrong_csrf(login_identity):
    identity = login_identity()
    other = login_identity()
    before = set_session_age(identity)
    headers = auth_headers(identity)
    headers['X-CSRF-Token'] = other.csrf_token
    assert submit_activity(identity, headers).status_code == 403
    assert_activity_unchanged(identity, before)


def test_activity_untrusted_origin(login_identity):
    identity = login_identity()
    before = set_session_age(identity)
    headers = auth_headers(identity)
    headers['Origin'] = 'https://untrusted.example'
    assert submit_activity(identity, headers).status_code == 403
    assert_activity_unchanged(identity, before)


def test_activity_idle_expired(login_identity):
    identity = login_identity()
    before = set_session_age(identity, created_minutes=40, idle_minutes=31)
    assert before.expires_at > utc_now()
    assert submit_activity(identity).status_code == 401
    assert_activity_unchanged(identity, before)


def test_activity_absolute_expired(login_identity):
    identity = login_identity()
    before = set_session_age(identity, created_minutes=721, idle_minutes=2)
    assert before.expires_at < utc_now()
    assert utc_now() - before.last_activity_at < timedelta(minutes=30)
    assert submit_activity(identity).status_code == 401
    assert_activity_unchanged(identity, before)


def test_activity_revoked_session(login_identity):
    identity = login_identity()
    assert identity.client.post(LOGOUT_URL, headers=auth_headers(identity)).status_code == 200
    before = read_session(identity.session_id)
    assert before.revoked_at is not None
    assert submit_activity(identity).status_code == 401
    assert_activity_unchanged(identity, before)


def test_activity_preserves_absolute_expiry(login_identity):
    identity = login_identity()
    before = set_session_age(identity, created_minutes=710, idle_minutes=5)
    assert submit_activity(identity).status_code == 200
    after = read_session(identity.session_id)
    assert after.last_activity_at > before.last_activity_at
    assert after.expires_at == before.expires_at
    assert after.expires_at - after.created_at == timedelta(hours=12)
