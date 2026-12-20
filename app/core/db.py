from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    database_url: str
    database_url_unpooled: str | None = None
    # jwt_secret_key: str
    # jwt_algorithm: str = "HS256"
    # access_token_expire_minutes: int
    # cloudinary_cloud_name: str | None = None
    # cloudinary_api_key: str | None = None
    # cloudinary_api_secret: str | None = None
    openrouter_key: str
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = DatabaseSettings()


def normalize_database_url(database_url: str) -> str:
    """Select psycopg 3 explicitly for SQLAlchemy Postgres URLs."""
    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql+psycopg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return database_url


engine = create_engine(
    normalize_database_url(settings.database_url),
    pool_pre_ping=True,
)


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@contextmanager
def get_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
