"""Application role definitions."""

from enum import StrEnum


class RoleCode(StrEnum):
    """Supported application role codes."""

    OWNER = "OWNER"

    MANAGER = "MANAGER"

    INVENTORY_STAFF = "INVENTORY_STAFF"

    SALES_STAFF = "SALES_STAFF"

    ACCOUNTANT = "ACCOUNTANT"

    VIEWER = "VIEWER"
