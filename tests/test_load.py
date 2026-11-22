import pandas as pd
from sqlalchemy import text
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.extract import extract_data
from src.clean import clean_data
from src.transform import transform_data
from src.load import load_to_staging
from src.database import get_database_engine


if __name__ == "__main__":

    # Prepare transformed dataset
    raw_df = extract_data()
    cleaned_df = clean_data(raw_df)
    transformed_df = transform_data(cleaned_df)

    # Load into PostgreSQL staging
    load_to_staging(transformed_df)

    # Validate staging records
    engine = get_database_engine()

    try:
        with engine.connect() as connection:

            total_records = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM staging.hourly_rentals_raw
                """)
            ).scalar_one()

            duplicate_ids = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM (
                        SELECT instant
                        FROM staging.hourly_rentals_raw
                        GROUP BY instant
                        HAVING COUNT(*) > 1
                    ) duplicates
                """)
            ).scalar_one()

            inconsistent_totals = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM staging.hourly_rentals_raw
                    WHERE cnt != casual + registered
                """)
            ).scalar_one()

            null_timestamps = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM staging.hourly_rentals_raw
                    WHERE timestamp IS NULL
                """)
            ).scalar_one()

        print("\n--- Staging Validation ---")
        print("Expected records:", len(transformed_df))
        print("Database records:", total_records)
        print("Duplicate IDs:", duplicate_ids)
        print("Inconsistent rental totals:", inconsistent_totals)
        print("Null timestamps:", null_timestamps)

    finally:
        engine.dispose()