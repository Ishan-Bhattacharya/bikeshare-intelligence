from sqlalchemy import text
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0,PROJECT_ROOT)
from src.load import promote_to_analytics
from src.database import get_database_engine


if __name__ == "__main__":

    # Promote staging records into analytics
    promote_to_analytics()

    engine = get_database_engine()

    try:
        with engine.connect() as connection:

            # Validate fact table
            fact_results = connection.execute(
                text("""
                    SELECT
                        COUNT(*),
                        SUM(cnt),
                        MIN(timestamp),
                        MAX(timestamp)
                    FROM analytics.hourly_rentals
                """)
            ).fetchone()

            # Validate all five analytical views
            views = [
                "demand_by_hour",
                "weekday_weekend_demand",
                "customer_kpis",
                "seasonal_demand",
                "weather_analysis"
            ]

            print("\n--- Analytics Validation ---")

            print("Fact records:", fact_results[0])
            print("Total rentals:", fact_results[1])
            print("First timestamp:", fact_results[2])
            print("Last timestamp:", fact_results[3])

            print("\n--- SQL View Validation ---")

            for view in views:

                count = connection.execute(
                    text(f"""
                        SELECT COUNT(*)
                        FROM analytics.{view}
                    """)
                ).scalar_one()

                print(f"{view}: {count} rows")

    finally:
        engine.dispose()