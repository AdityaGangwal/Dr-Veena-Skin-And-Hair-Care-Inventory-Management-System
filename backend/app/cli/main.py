"""Command-line interface for Veena Business OS."""

import argparse

from app.cli.commands import (
    seed_roles,
    create_owner,
    reset_owner_password,
)


def build_parser() -> argparse.ArgumentParser:

    parser = argparse.ArgumentParser(
        prog="veena-admin",
        description=(
            "Administrative CLI for Veena Business OS."
        ),
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        help="Available administrative commands.",
    )

    seed_roles.register(subparsers)

    create_owner.register(subparsers)

    reset_owner_password.register(subparsers)

    return parser


def main(argv: list[str] | None = None) -> int:

    parser = build_parser()

    args = parser.parse_args(argv)

    handler = getattr(args, "handler", None)

    if handler is None:

        parser.error("No command handler registered.")

    return handler(args)