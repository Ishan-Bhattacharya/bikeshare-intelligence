import time
import pandas as pd

from sqlalchemy.engine import Engine
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.forecast import generate_forecast
from src.forecast_repository import (
    load_history_from_database,
    save_forecast_to_db
)
from src.project_logging import get_logger


logger = get_logger("forecast_replay")


def replay_forecasts(
    engine: Engine,
    bundle: dict,
    model_version: str,
    start_origin: str,
    end_origin: str
) -> pd.DataFrame:

    start = pd.Timestamp(start_origin)
    end = pd.Timestamp(end_origin)

    for timestamp in (start, end):
        if pd.isna(timestamp) or timestamp != (
            timestamp.normalize() + pd.Timedelta(hours=23)
        ):
            raise ValueError("Forecast origins must be at 23:00.")

    if start > end:
        raise ValueError("Start origin cannot exceed end origin.")

    forecast_origins = pd.date_range(
        start=start,
        end=end,
        freq="D"
    )

    results = []
    total_runs = len(forecast_origins)

    logger.info("Starting replay: %d forecast origins", total_runs)

    for i, origin in enumerate(forecast_origins, start=1):

        start_time = time.perf_counter()

        logger.info(
            "[%d/%d] Processing forecast origin: %s",
            i, total_runs, origin
        )

        try:
            # Load point-in-time historical data
            history = load_history_from_database(
                engine=engine,
                cutoff=origin
            )

            if history.index.max() != origin:
                raise ValueError(
                    f"Historical data unavailable at {origin}"
                )

            # Generate predictions
            forecast = generate_forecast(
                history=history,
                forecast_origin=origin,
                bundle=bundle
            )

            # Persist predictions
            inserted_count = save_forecast_to_db(
                engine=engine,
                forecast=forecast,
                forecast_origin=origin,
                model_version=model_version
            )

            results.append({
                "forecast_origin": origin,
                "status": "success",
                "inserted_records": inserted_count,
                "duration_seconds": (
                    time.perf_counter() - start_time
                ),
                "error": None
            })

        except Exception as error:

            logger.exception(
                "Replay failed for origin %s", origin
            )

            results.append({
                "forecast_origin": origin,
                "status": "failed",
                "inserted_records": 0,
                "duration_seconds": (
                    time.perf_counter() - start_time
                ),
                "error": str(error)
            })

    logger.info("Forecast replay completed.")

    return pd.DataFrame(results)

def summarize_replay(results: pd.DataFrame) -> dict:

    if results.empty:
        raise ValueError("Replay results are empty.")

    total = len(results)

    successful = int(
        (results["status"] == "success").sum()
    )

    failed = int(
        (results["status"] == "failed").sum()
    )

    summary = {
        "total_runs": total,
        "successful_runs": successful,
        "failed_runs": failed,
        "success_rate": round(successful / total * 100, 2),
        "inserted_records": int(
            results["inserted_records"].sum()
        ),
        "total_duration_seconds": round(
            results["duration_seconds"].sum(), 2
        ),
        "average_duration_seconds": round(
            results["duration_seconds"].mean(), 4
        )
    }

    return summary