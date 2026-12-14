from sqlalchemy import text

from app.db.engine import engine


def check_engine():
    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT 1")
            ).scalar_one()

            print("SQLAlchemy connection successful!")
            print(f"Connectivity test: {result}")
            print(f"Database: {engine.url.database}")
            print(f"Host: {engine.url.host}")

        print(f"Pool status: {engine.pool.status()}")

        return True

    except Exception as error:
        print("SQLAlchemy connection failed.")
        print(f"Error type: {type(error).__name__}")
        return False

    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(0 if check_engine() else 1)
