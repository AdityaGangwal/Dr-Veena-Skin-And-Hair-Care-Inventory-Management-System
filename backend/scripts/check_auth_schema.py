from sqlalchemy import inspect

from app.db.engine import engine


EXPECTED_TABLES = {
    "roles",
    "users",
    "user_sessions",
    "auth_rate_limits",
}


def main() -> None:
    inspector = inspect(engine)

    actual_tables = set(
        inspector.get_table_names(schema="public")
    )

    missing_tables = EXPECTED_TABLES - actual_tables

    if missing_tables:
        raise RuntimeError(
            f"Missing tables: {sorted(missing_tables)}"
        )

    print("Authentication schema inspection")
    print("=" * 60)

    for table in sorted(EXPECTED_TABLES):
        print(f"\nTABLE: {table}")
        print("-" * 60)

        print("Columns:")

        for column in inspector.get_columns(
            table, schema="public"
        ):
            print(
                f"  {column['name']}: "
                f"{column['type']} | "
                f"Nullable: {column['nullable']}"
            )

        print("\nPrimary key:")

        primary_key = inspector.get_pk_constraint(
            table, schema="public"
        )

        print(f"  {primary_key['constrained_columns']}")

        print("\nForeign keys:")

        for fk in inspector.get_foreign_keys(
            table, schema="public"
        ):
            print(
                f"  {fk['constrained_columns']} -> "
                f"{fk['referred_table']}."
                f"{fk['referred_columns']} | "
                f"Options: {fk.get('options', {})}"
            )

        print("\nUnique constraints:")

        for constraint in inspector.get_unique_constraints(
            table, schema="public"
        ):
            print(
                f"  {constraint['name']}: "
                f"{constraint['column_names']}"
            )

        print("\nCheck constraints:")

        for constraint in inspector.get_check_constraints(
            table, schema="public"
        ):
            print(f"  {constraint['name']}")

        print("\nIndexes:")

        for index in inspector.get_indexes(
            table, schema="public"
        ):
            print(
                f"  {index['name']}: "
                f"{index['column_names']}"
            )

    print("\n" + "=" * 60)
    print("All authentication tables found!")


if __name__ == "__main__":
    try:
        main()
    finally:
        engine.dispose()
