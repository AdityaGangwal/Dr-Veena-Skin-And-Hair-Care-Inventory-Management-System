"""Interactive CLI command for initial owner provisioning."""

import argparse
import sys
import warnings

from getpass import getpass, GetPassWarning

from sqlalchemy.exc import SQLAlchemyError

from app.cli.safeguards import (
    UnsafeDatabaseError,
    require_development_database,
)

from app.db.session import SessionLocal

from app.modules.auth.provisioning_service import (
    ProvisioningError,
    normalize_owner_username,
    normalize_owner_full_name,
    provision_initial_owner,
)


def register(subparsers) -> None:
    """Register the create-owner command."""

    parser = subparsers.add_parser(
        "create-owner",
        help="Securely create the initial owner account.",
    )

    parser.set_defaults(handler=execute)


def execute(args: argparse.Namespace) -> int:
    """Interactively provision the initial owner."""

    print("Veena Business OS - Owner Provisioning")
    print()

    try:

        require_development_database()

    except UnsafeDatabaseError as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 1

    print("Development database verified.")
    print()

    try:

        username = normalize_owner_username(
            input("Username: ")
        )

        full_name = normalize_owner_full_name(
            input("Full name: ")
        )

        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                GetPassWarning,
            )

            password = getpass("Password: ")

            confirmation = getpass(
                "Confirm password: "
            )

        if password != confirmation:

            print(
                "[ERROR] Passwords do not match.",
                file=sys.stderr,
            )

            return 1

        print()
        print("Account details:")
        print(f"Username: {username}")
        print(f"Full name: {full_name}")
        print("Role: OWNER")
        print()

        approval = input(
            "Type CREATE to confirm owner creation: "
        )

        if approval != "CREATE":

            print("Owner creation cancelled.")

            return 1

        with SessionLocal.begin() as db:

            result = provision_initial_owner(
                db,
                username=username,
                full_name=full_name,
                password=password,
            )

    except (KeyboardInterrupt, EOFError):

        print("\nOwner creation cancelled.")

        return 1

    except GetPassWarning:

        print(
            "[ERROR] Secure password input is unavailable.",
            file=sys.stderr,
        )

        return 1

    except ProvisioningError as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 1

    except ValueError:

        print(
            "[ERROR] Invalid account details or password.",
            file=sys.stderr,
        )

        return 1

    except SQLAlchemyError:

        print(
            "[ERROR] Owner provisioning failed. "
            "Database transaction was not confirmed.",
            file=sys.stderr,
        )

        return 1

    print()
    print("[SUCCESS] Owner account created.")
    print(f"User ID: {result.user_id}")
    print(f"Username: {result.username}")
    print(f"Role: {result.role_code}")

    return 0