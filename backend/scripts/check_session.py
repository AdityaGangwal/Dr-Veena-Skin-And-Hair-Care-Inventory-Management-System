from sqlalchemy import text

from app.db.engine import engine
from app.db.session import SessionLocal


def check_session():
    try:
        with SessionLocal() as session:

            result = session.execute(
                text("SELECT 1")
            ).scalar_one()

            print("Database session successful!")
            print(f"Connectivity test: {result}")
            print(f"Transaction active: {session.in_transaction()}")

            session.rollback()

            print(f"Transaction after rollback: {session.in_transaction()}")

        print("Session closed successfully.")
        print(f"Checked out connections: {engine.pool.checkedout()}")

        return True

    except Exception as error:
        print("Database session failed.")
        print(f"Error type: {type(error).__name__}")
        return False

    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(0 if check_session() else 1)
