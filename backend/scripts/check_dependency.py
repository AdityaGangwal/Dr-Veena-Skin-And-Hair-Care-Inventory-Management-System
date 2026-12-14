from contextlib import contextmanager

from sqlalchemy import text

from app.db.dependencies import get_db
from app.db.engine import engine


def check_dependency():
    try:
        database_context = contextmanager(get_db)

        with database_context() as session:

            result = session.execute(
                text("SELECT 1")
            ).scalar_one()

            print("Database dependency successful!")
            print(f"Connectivity test: {result}")
            print(f"Transaction active: {session.in_transaction()}")

        print("Dependency cleanup successful.")
        print(f"Checked out connections: {engine.pool.checkedout()}")

        return True

    except Exception as error:
        print("Database dependency failed.")
        print(f"Error type: {type(error).__name__}")
        return False

    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(0 if check_dependency() else 1)
