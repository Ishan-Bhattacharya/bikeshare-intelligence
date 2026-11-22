import pandas as pd
from pathlib import Path
import sys
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.database import get_database_engine


STAGING_TABLE = "staging.hourly_rentals_raw"
ANALYTICS_TABLE = "analytics.hourly_rentals"


def load_to_staging(df: pd.DataFrame) -> None:
    """Load transformed records into the PostgreSQL staging table."""

    engine = get_database_engine()

    try:
        with engine.begin() as connection:

            # Clear previous staging records
            connection.execute(
                text(f"TRUNCATE TABLE {STAGING_TABLE}")
            )

            # Insert new records
            df.to_sql(
                name="hourly_rentals_raw",
                schema="staging",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000,
                method="multi"
            )

        print("Staging load successful.")
        print(f"Records loaded: {len(df)}")

    except SQLAlchemyError as error:
        raise RuntimeError(
            f"Staging load failed: {error}"
        ) from error

    finally:
        engine.dispose()

def promote_to_analytics() -> None:
    """Promote validated staging records into the analytics fact table."""

    engine = get_database_engine()

    try:
        with engine.begin() as connection:

            # 1. Check staging record count
            staging_count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM staging.hourly_rentals_raw
                """)
            ).scalar_one()

            if staging_count == 0:
                raise ValueError("Staging table is empty.")

            # 2. Validate rental totals
            invalid_records = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM staging.hourly_rentals_raw
                    WHERE cnt != casual + registered
                       OR instant IS NULL
                       OR timestamp IS NULL
                """)
            ).scalar_one()

            if invalid_records > 0:
                raise ValueError(
                    f"Staging contains {invalid_records} invalid records."
                )

            # 3. Replace existing analytics records
            connection.execute(
                text("""
                    TRUNCATE TABLE analytics.hourly_rentals
                """)
            )

            # 4. Promote staging records
            connection.execute(
                text("""
                    INSERT INTO analytics.hourly_rentals
                    SELECT *
                    FROM staging.hourly_rentals_raw
                """)
            )

            # 5. Verify promoted record count
            analytics_count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM analytics.hourly_rentals
                """)
            ).scalar_one()

            if analytics_count != staging_count:
                raise ValueError(
                    "Analytics record count does not match staging."
                )

        print("Analytics promotion successful.")
        print(f"Records promoted: {analytics_count}")

    except SQLAlchemyError as error:
        raise RuntimeError(
            f"Analytics promotion failed: {error}"
        ) from error

    finally:
        engine.dispose()

def verify_analytics(expected_df: pd.DataFrame) -> None:
    """Verify analytics data against the transformed source DataFrame."""

    engine = get_database_engine()

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        COUNT(*),
                        SUM(cnt),
                        MIN(timestamp),
                        MAX(timestamp)
                    FROM analytics.hourly_rentals
                """)
            ).fetchone()

            actual_count = result[0]
            actual_total = result[1]
            actual_min_timestamp = result[2]
            actual_max_timestamp = result[3]

            expected_count = len(expected_df)
            expected_total = int(expected_df["cnt"].sum())
            expected_min_timestamp = expected_df["timestamp"].min()
            expected_max_timestamp = expected_df["timestamp"].max()

            checks = {
                "Record count": actual_count == expected_count,
                "Total rentals": actual_total == expected_total,
                "Earliest timestamp": actual_min_timestamp == expected_min_timestamp,
                "Latest timestamp": actual_max_timestamp == expected_max_timestamp,
            }

            print("\n--- Final Database Integrity Check ---")

            for check, passed in checks.items():
                print(f"{check}: {'PASS' if passed else 'FAIL'}")

            if not all(checks.values()):
                raise ValueError(
                    "Analytics database integrity verification failed."
                )

            print("\nAll database integrity checks passed.")

    finally:
        engine.dispose()