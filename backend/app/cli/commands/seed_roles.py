"""CLI command for seeding predefined system roles."""

import argparse
import sys

from sqlalchemy.exc import SQLAlchemyError

from app.cli.safeguards import (
    UnsafeDatabaseError,
    require_development_database,
)

from app.db.session import SessionLocal

from app.modules.auth.role_service import (
    seed_system_roles,
)


def register(subparsers) -> None:

    parser = subparsers.add_parser(
        "seed-roles",
        help="Initialize predefined system roles.",
    )

    parser.set_defaults(handler=execute)


def execute(args: argparse.Namespace) -> int:

    print("Veena Business OS - Role Seeding")

    try:

        require_development_database()

    except UnsafeDatabaseError as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 1

    print("Development database verified.")

    try:

        with SessionLocal.begin() as db:

            result = seed_system_roles(db)

    except SQLAlchemyError:

        print(
            "[ERROR] Role seeding failed. "
            "Database transaction was not confirmed.",
            file=sys.stderr,
        )

        return 1

    print()
    print(f"Created roles:  {result.created}")
    print(f"Existing roles: {result.existing}")
    print(f"System roles:   {result.total}")
    print()
    print("[SUCCESS] Role seeding completed.")

    return 0