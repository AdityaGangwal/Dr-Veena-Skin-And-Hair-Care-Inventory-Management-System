"""Idempotent provisioning of predefined system roles."""

from dataclasses import dataclass

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.auth.models import Role
from app.modules.auth.roles import RoleCode


@dataclass(frozen=True, slots=True)
class RoleDefinition:
    """Immutable definition of a system role."""

    code: RoleCode
    name: str
    description: str


SYSTEM_ROLES = (
    RoleDefinition(
        code=RoleCode.OWNER,
        name="Owner",
        description="Complete business administration.",
    ),
    RoleDefinition(
        code=RoleCode.MANAGER,
        name="Manager",
        description="Business operations and supervision.",
    ),
    RoleDefinition(
        code=RoleCode.INVENTORY_STAFF,
        name="Inventory Staff",
        description="Stock and inventory operations.",
    ),
    RoleDefinition(
        code=RoleCode.SALES_STAFF,
        name="Sales Staff",
        description="Sales, orders and billing.",
    ),
    RoleDefinition(
        code=RoleCode.ACCOUNTANT,
        name="Accountant",
        description="Finance and accounting operations.",
    ),
    RoleDefinition(
        code=RoleCode.VIEWER,
        name="Viewer",
        description="Authorized read-only access.",
    ),
)


@dataclass(frozen=True, slots=True)
class RoleSeedResult:
    """Result of a role seeding operation."""

    created: int
    existing: int
    total: int


def seed_system_roles(db: Session) -> RoleSeedResult:
    """Insert missing system roles without modifying existing roles.

    The caller is responsible for transaction management.
    """

    values = [
        {
            "code": role.code.value,
            "name": role.name,
            "description": role.description,
        }
        for role in SYSTEM_ROLES
    ]

    statement = (
        insert(Role)
        .values(values)
        .on_conflict_do_nothing(
            index_elements=[Role.code]
        )
        .returning(Role.code)
    )

    created_codes = db.scalars(statement).all()

    created = len(created_codes)

    total = len(SYSTEM_ROLES)

    return RoleSeedResult(
        created=created,
        existing=total - created,
        total=total,
    )