import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


ENV_PATH = Path(__file__).resolve().parents[1] / ".env"

load_dotenv(ENV_PATH)

database_url = os.getenv("DATABASE_URL_UNPOOLED")


def check_database():
    if not database_url:
        print("ERROR: Database connection string is missing.")
        return False

    try:
        with psycopg.connect(
            database_url,
            connect_timeout=15
        ) as connection:

            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        current_database(),
                        current_user,
                        current_setting('server_version'),
                        NOW()
                """)

                result = cursor.fetchone()

                print("Database connection successful!")
                print(f"Database: {result[0]}")
                print(f"Role: {result[1]}")
                print(f"PostgreSQL: {result[2]}")
                print(f"Server time: {result[3]}")

        return True

    except psycopg.Error as error:
        print("Database connection failed.")
        print(f"Error type: {type(error).__name__}")
        return False


if __name__ == "__main__":
    raise SystemExit(0 if check_database() else 1)
