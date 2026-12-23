"""Administrative CLI for owner password recovery."""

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
)

from app.modules.auth.recovery_service import (
    RecoveryError,
    reset_owner_password,
)


def register(subparsers) -> None:
    """Register the password recovery command."""

    parser = subparsers.add_parser(
        "reset-owner-password",
        help="Securely recover the owner's password.",
    )

    parser.set_defaults(handler=execute)


def execute(args: argparse.Namespace) -> int:
    """Interactively recover the owner's password."""

    print("Veena Business OS - Password Recovery")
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
            input("Owner username: ")
        )

        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                GetPassWarning,
            )

            new_password = getpass(
                "New password: "
            )

            confirmation = getpass(
                "Confirm new password: "
            )

        if new_password != confirmation:

            print(
                "[ERROR] Passwords do not match.",
                file=sys.stderr,
            )

            return 1

        print()
        print(f"Account: {username}")
        print("Role: OWNER")
        print()
        print(
            "WARNING: All existing sessions "
            "will be revoked."
        )
        print()

        approval = input(
            "Type RESET to confirm password recovery: "
        )

        if approval != "RESET":

            print("Password recovery cancelled.")

            return 1

        with SessionLocal.begin() as db:

            result = reset_owner_password(
                db,
                username=username,
                new_password=new_password,
            )

    except (KeyboardInterrupt, EOFError):

        print("\nPassword recovery interrupted.")

        print(
            "If recovery had already started, "
            "verify the account state before retrying."
        )

        return 1

    except GetPassWarning:

        print(
            "[ERROR] Secure password input is unavailable.",
            file=sys.stderr,
        )

        return 1

    except (ProvisioningError, RecoveryError) as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 1

    except ValueError:

        print(
            "[ERROR] Invalid username or password.",
            file=sys.stderr,
        )

        return 1

    except SQLAlchemyError:

        print(
            "[ERROR] Password recovery failed. "
            "Database transaction was not confirmed.",
            file=sys.stderr,
        )

        return 1

    print()
    print("[SUCCESS] Owner password reset.")
    print(f"Username: {result.username}")
    print(
        f"Revoked sessions: {result.revoked_sessions}"
    )
    print()
    print("Log in again using the new password.")

    return 0