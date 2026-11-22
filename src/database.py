from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv
import os

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_NAME = os.getenv("DB_NAME")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_SSLMODE = os.getenv("DB_SSLMODE")

def get_database_engine():
    if not DB_PASSWORD:
        raise ValueError(
            "DB_PASSWORD is missing. Check your .env file."
        )
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        host=DB_HOST,
        username=DB_USER,
        port=DB_PORT,
        password=DB_PASSWORD,
        database=DB_NAME,
        query={'sslmode':DB_SSLMODE}
    )

    engine = create_engine(connection_url,
                           pool_pre_ping=True,
                           pool_size=5,
                           max_overflow=2)
    return engine

def test_database_connection():
    """Verify that PostgreSQL is reachable and accepting queries."""

    engine = get_database_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), current_user, version()")
            )

            database, user, version = result.fetchone()

            print("Database connection successful.")
            print(f"Database: {database}")
            print(f"User: {user}")
            print(f"PostgreSQL: {version.split(',')[0]}")

    except SQLAlchemyError as error:
        raise ConnectionError(
            f"Database connection failed: {error}"
        ) from error

    finally:
        engine.dispose()