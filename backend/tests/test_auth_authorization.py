"""Tests for role-based authorization."""

import uuid

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Annotated

import pytest

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.testclient import TestClient

from app.modules.auth.authorization import (
    OwnerAuth,
    enforce_roles,
    require_roles,
)

from app.modules.auth.context import AuthContext

from app.modules.auth.dependencies import (
    get_current_auth,
    unauthorized,
)

from app.modules.auth.roles import RoleCode

from app.modules.auth.session_security import (
    generate_csrf_token,
)


@pytest.fixture
def owner_auth():

    return AuthContext(
        user_id=uuid.uuid4(),
        username="synthetic_owner",
        full_name="Synthetic Owner",
        role_id=uuid.uuid4(),
        role_code="OWNER",
        role_name="Owner",
        session_id=uuid.uuid4(),
        csrf_token=generate_csrf_token(),
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(hours=12)
        ),
    )


def test_role_codes_are_strings():

    assert RoleCode.OWNER == "OWNER"

    assert isinstance(RoleCode.OWNER, str)


def test_supported_role_codes():

    assert {role.value for role in RoleCode} == {
        "OWNER",
        "MANAGER",
        "INVENTORY_STAFF",
        "SALES_STAFF",
        "ACCOUNTANT",
        "VIEWER",
    }


def test_owner_access_allowed(owner_auth):

    result = enforce_roles(
        owner_auth,
        RoleCode.OWNER,
    )

    assert result is owner_auth


def test_multiple_allowed_roles(owner_auth):

    result = enforce_roles(
        owner_auth,
        RoleCode.MANAGER,
        RoleCode.OWNER,
        RoleCode.ACCOUNTANT,
    )

    assert result is owner_auth


@pytest.mark.parametrize(
    "role",
    [
        RoleCode.MANAGER,
        RoleCode.INVENTORY_STAFF,
        RoleCode.SALES_STAFF,
        RoleCode.ACCOUNTANT,
        RoleCode.VIEWER,
    ],
)
def test_non_owner_access_denied(
    owner_auth,
    role,
):
    auth = replace(
        owner_auth,
        role_code=role.value,
    )

    with pytest.raises(HTTPException) as exc:

        enforce_roles(
            auth,
            RoleCode.OWNER,
        )

    assert exc.value.status_code == 403

    assert exc.value.detail == (
        "Insufficient permissions."
    )


def test_unknown_role_denied(owner_auth):

    auth = replace(
        owner_auth,
        role_code="UNKNOWN_ROLE",
    )

    with pytest.raises(HTTPException) as exc:

        enforce_roles(
            auth,
            RoleCode.OWNER,
        )

    assert exc.value.status_code == 403


def test_role_matching_is_case_sensitive(
    owner_auth,
):
    auth = replace(
        owner_auth,
        role_code="owner",
    )

    with pytest.raises(HTTPException) as exc:

        enforce_roles(
            auth,
            RoleCode.OWNER,
        )

    assert exc.value.status_code == 403


def test_owner_has_no_implicit_bypass(
    owner_auth,
):
    with pytest.raises(HTTPException) as exc:

        enforce_roles(
            owner_auth,
            RoleCode.ACCOUNTANT,
        )

    assert exc.value.status_code == 403


def test_empty_role_enforcement_rejected(
    owner_auth,
):
    with pytest.raises(ValueError):

        enforce_roles(owner_auth)


def test_invalid_role_enforcement_rejected(
    owner_auth,
):
    with pytest.raises(ValueError):

        enforce_roles(
            owner_auth,
            "OWNER",
        )


def test_empty_dependency_configuration():

    with pytest.raises(ValueError):

        require_roles()


def test_invalid_dependency_configuration():

    with pytest.raises(ValueError):

        require_roles("OWNER")


def test_dependency_returns_auth_context(
    owner_auth,
):
    dependency = require_roles(
        RoleCode.OWNER
    )

    assert dependency(owner_auth) is owner_auth


def test_dependency_denies_wrong_role(
    owner_auth,
):
    auth = replace(
        owner_auth,
        role_code="VIEWER",
    )

    dependency = require_roles(
        RoleCode.OWNER
    )

    with pytest.raises(HTTPException) as exc:

        dependency(auth)

    assert exc.value.status_code == 403


def test_forbidden_response_not_cached(
    owner_auth,
):
    with pytest.raises(HTTPException) as exc:

        enforce_roles(
            owner_auth,
            RoleCode.ACCOUNTANT,
        )

    assert exc.value.headers["Cache-Control"] == (
        "no-store"
    )


@pytest.fixture
def test_app():

    app = FastAPI()

    @app.get("/owner-only")
    def owner_only(
        auth: OwnerAuth,
        response: Response,
    ):
        response.headers["Cache-Control"] = (
            "no-store"
        )

        return {
            "username": auth.username,
            "role": auth.role_code,
        }

    @app.get("/finance")
    def finance(
        auth: Annotated[
            AuthContext,
            Depends(
                require_roles(
                    RoleCode.OWNER,
                    RoleCode.ACCOUNTANT,
                )
            ),
        ],
        response: Response,
    ):
        response.headers["Cache-Control"] = (
            "no-store"
        )

        return {
            "role": auth.role_code,
        }

    return app


def test_owner_endpoint_success(
    test_app,
    owner_auth,
):
    test_app.dependency_overrides[
        get_current_auth
    ] = lambda: owner_auth

    with TestClient(test_app) as client:

        response = client.get("/owner-only")

    assert response.status_code == 200

    assert response.json()["role"] == "OWNER"

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


def test_owner_endpoint_forbidden(
    test_app,
    owner_auth,
):
    viewer_auth = replace(
        owner_auth,
        role_code="VIEWER",
    )

    test_app.dependency_overrides[
        get_current_auth
    ] = lambda: viewer_auth

    with TestClient(test_app) as client:

        response = client.get("/owner-only")

    assert response.status_code == 403


def test_authentication_runs_before_authorization(
    test_app,
):
    def reject_authentication():

        raise unauthorized()

    test_app.dependency_overrides[
        get_current_auth
    ] = reject_authentication

    with TestClient(test_app) as client:

        response = client.get("/owner-only")

    assert response.status_code == 401


@pytest.mark.parametrize(
    "role, expected_status",
    [
        ("OWNER", 200),
        ("ACCOUNTANT", 200),
        ("MANAGER", 403),
        ("SALES_STAFF", 403),
        ("INVENTORY_STAFF", 403),
        ("VIEWER", 403),
    ],
)
def test_finance_endpoint_role_enforcement(
    test_app,
    owner_auth,
    role,
    expected_status,
):
    auth = replace(
        owner_auth,
        role_code=role,
    )

    test_app.dependency_overrides[
        get_current_auth
    ] = lambda: auth

    with TestClient(test_app) as client:

        response = client.get("/finance")

    assert response.status_code == expected_status


def test_client_cannot_override_role(
    test_app,
    owner_auth,
):
    viewer_auth = replace(
        owner_auth,
        role_code="VIEWER",
    )

    test_app.dependency_overrides[
        get_current_auth
    ] = lambda: viewer_auth

    with TestClient(test_app) as client:

        response = client.get(
            "/owner-only?role=OWNER",
            headers={
                "X-Role": "OWNER",
                "X-User-Role": "OWNER",
            },
        )

    assert response.status_code == 403
