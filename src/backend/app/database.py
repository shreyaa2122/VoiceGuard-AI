from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import get_settings


settings = get_settings()

database_url = settings.database_url

# Ensure the SQLite database directory exists
if database_url.startswith("sqlite:///"):
    db_path = database_url.replace("sqlite:///", "", 1)

    if db_path != ":memory:":
        Path(db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

connect_args = {}

if database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}


engine = create_engine(
    database_url,
    connect_args=connect_args
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()