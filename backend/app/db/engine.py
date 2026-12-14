from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

from app.core.config import get_settings


settings = get_settings()

database_url = make_url(
    settings.DATABASE_URL_UNPOOLED.get_secret_value()
)

database_url = database_url.set(
    drivername="postgresql+psycopg"
)

engine = create_engine(
    database_url,
    pool_size=5,
    max_overflow=5,
    pool_timeout=30,
    pool_recycle=1800,
    pool_pre_ping=True,
    echo=False,
    hide_parameters=True,
    connect_args={
        "connect_timeout": 15
    }
)
