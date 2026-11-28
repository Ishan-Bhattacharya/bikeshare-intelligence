from pathlib import Path
import sys
from sqlalchemy import text
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.forecast import load_model, generate_forecast
from src.project_logging import get_logger
from src.forecast_repository import (
    load_history_from_database,
    save_forecast_to_db
)
from src.database import get_database_engine
import json


engine = get_database_engine()

logger = get_logger("forecast")

MODEL_PATH = PROJECT_ROOT / "models/bikeshare_hgb_24h.joblib"

HISTORY_PATH = (
    PROJECT_ROOT / "data/processed/hourly_transformed.parquet"
)

OUTPUT_PATH = PROJECT_ROOT / "outputs/forecasts"


try:
    logger.info("========== FORECAST PIPELINE STARTED ==========")

    # 1. Load historical data

    logger.info("[1/6] Initializing database connection")

    logger.info("[2/6] Loading historical demand")
    history = load_history_from_database(engine)
    logger.info("[3/6] Loading model and metadata")
    METADATA_PATH = (
    PROJECT_ROOT / "models/bikeshare_hgb_24h_metadata.json")

    with METADATA_PATH.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    model_version = metadata["model_version"]
    forecast_origin = history.index.max()

    if (
        forecast_origin.hour != 23
        or forecast_origin.minute != 0
        or forecast_origin.second != 0
    ):
        raise ValueError(
            f"Invalid forecast origin: {forecast_origin}. "
            "Expected an hourly observation at 23:00."
        )

    bundle = load_model(MODEL_PATH)

    logger.info("Forecast origin: %s", forecast_origin)

    # 2. Generate predictions
    logger.info("[4/6] Generating and validating forecast")

    forecast = generate_forecast(
        history=history,
        forecast_origin=forecast_origin,
        bundle=bundle
    )

    if len(forecast) != 24:
        raise ValueError(
            f"Expected 24 forecasts, got {len(forecast)}."
        )

    if forecast.isna().any().any():
        raise ValueError("Forecast contains missing values.")

    if (forecast["predicted_cnt"] < 0).any():
        raise ValueError("Forecast contains negative predictions.")

    if not forecast["forecast_timestamp"].is_monotonic_increasing:
        raise ValueError("Forecast timestamps are not chronological.")

    # 4. Save forecast
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    logger.info("[5/6] Persisting forecast to PostgreSQL")
    inserted_count = save_forecast_to_db(
    engine=engine,
    forecast=forecast,
    forecast_origin=forecast_origin,
    model_version=model_version
    )

    logger.info(
        "SUCCESS! Database records inserted: %d",
        inserted_count
    )
    logger.info("[6/6] Exporting forecast CSV")
    filename = (
            f"forecast_{forecast_origin.strftime('%Y%m%d_%H%M%S')}.csv"
        )

    output_file = OUTPUT_PATH / filename

    forecast.to_csv(output_file, index=False)
    logger.info("SUCCESS! Forecast saved successfully: %s", output_file)

    logger.info("========== FORECAST PIPELINE COMPLETED ==========")

except Exception:
    logger.exception("FORECASTING FAILED!")
    raise
finally:
    engine.dispose()