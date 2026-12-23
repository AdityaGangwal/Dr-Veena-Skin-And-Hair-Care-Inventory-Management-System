"""Safety checks for administrative CLI operations."""

from app.core.config import get_settings
from app.db.engine import engine


EXPECTED_DEVELOPMENT_HOST = (
    "ep-morning-voice-bikmdnu6"
    ".c-5.ap-southeast-1.aws.neon.tech"
)

EXPECTED_DATABASE_NAME = "neondb"


class UnsafeDatabaseError(Exception):
    """Administrative operation targets an unsafe database."""


def require_development_database() -> None:
    """Reject administrative operations outside development."""

    settings = get_settings()

    if settings.APP_ENV != "development":

        raise UnsafeDatabaseError(
            "Administrative operations are currently "
            "restricted to development."
        )

    if engine.url.host != EXPECTED_DEVELOPMENT_HOST:

        raise UnsafeDatabaseError(
            "Unexpected database host. Operation aborted."
        )

    if engine.url.database != EXPECTED_DATABASE_NAME:

        raise UnsafeDatabaseError(
            "Unexpected database name. Operation aborted."
        )