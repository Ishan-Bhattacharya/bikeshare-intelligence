import numpy as np
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0,PROJECT_ROOT)
from src.database import get_database_engine
from src.forecast import generate_forecast
from uuid import uuid4

def load_history_from_database(
    engine: Engine,
    cutoff: pd.Timestamp | None = None
) -> pd.Series:

    if cutoff is None:
        query = text("""
            SELECT timestamp, cnt
            FROM analytics.hourly_rentals
            ORDER BY timestamp ASC
        """)
        params = {}

    else:
        cutoff = pd.Timestamp(cutoff)

        if pd.isna(cutoff):
            raise ValueError("Invalid cutoff timestamp.")

        query = text("""
            SELECT timestamp, cnt
            FROM analytics.hourly_rentals
            WHERE timestamp <= :cutoff
            ORDER BY timestamp ASC
        """)
        params = {"cutoff": cutoff.to_pydatetime()}

    try:
        with engine.connect() as connection:
            result = pd.read_sql_query(
                sql=query,
                con=connection,
                params=params
            )

    except SQLAlchemyError as error:
        raise RuntimeError(
            "Failed to retrieve historical demand from PostgreSQL."
        ) from error

    if result.empty:
        raise ValueError("Historical demand dataset is empty.")

    result["timestamp"] = pd.to_datetime(
        result["timestamp"],
        errors="raise"
    )

    result = result.set_index("timestamp").sort_index()

    if result.index.hasnans:
        raise ValueError("Invalid historical timestamps.")

    if result.index.has_duplicates:
        raise ValueError("Duplicate historical timestamps.")

    demand = result["cnt"]

    return demand

def save_forecast_to_db(engine: Engine, forecast: pd.DataFrame, forecast_origin: pd.Timestamp,model_version: str) -> int:
    required_columns = {
    "forecast_timestamp",
    "predicted_cnt"
    }

    if not required_columns.issubset(forecast.columns):
        raise ValueError("Required forecast columns are missing.")

    if len(forecast) != 24:
        raise ValueError("Expected exactly 24 forecasts.")

    forecast = forecast.copy()

    forecast["forecast_timestamp"] = pd.to_datetime(
        forecast["forecast_timestamp"],
        errors="raise"
    )

    if forecast[list(required_columns)].isna().any().any():
        raise ValueError("Forecast contains missing values.")

    if not np.isfinite(forecast["predicted_cnt"]).all():
        raise ValueError("Forecast contains non-finite predictions.")

    if (forecast["predicted_cnt"] < 0).any():
        raise ValueError("Forecast contains negative predictions.")

    if forecast["forecast_timestamp"].duplicated().any():
        raise ValueError("Duplicate forecast timestamps.")

    if not model_version.strip() or len(model_version) > 20:
        raise ValueError("Invalid model version.")

        forecast_origin = pd.Timestamp(forecast_origin)

    if pd.isna(forecast_origin):
        raise ValueError("Invalid forecast origin.")

    if forecast_origin != (
        forecast_origin.normalize() + pd.Timedelta(hours=23)
    ):
        raise ValueError("Forecast origin must be at 23:00.")

    expected_timestamps = pd.date_range(
        start=forecast_origin + pd.Timedelta(hours=1),
        periods=24,
        freq="h"
    )

    actual_timestamps = pd.DatetimeIndex(
        forecast["forecast_timestamp"]
    ).sort_values()

    if not actual_timestamps.equals(expected_timestamps):
        raise ValueError("Invalid forecast horizon.")

    run_id = str(uuid4())

    records_df = forecast[
        ["forecast_timestamp", "predicted_cnt"]
    ].copy()

    records_df["forecast_origin"] = forecast_origin
    records_df["model_version"] = model_version
    records_df["run_id"] = run_id

    records = records_df.to_dict(orient="records")

    query = text("""
        INSERT INTO analytics.demand_forecasts (
            forecast_origin,
            forecast_timestamp,
            predicted_cnt,
            model_version,
            run_id
        )
        VALUES (
            :forecast_origin,
            :forecast_timestamp,
            :predicted_cnt,
            :model_version,
            :run_id
        )
        ON CONFLICT (
            forecast_origin,
            forecast_timestamp,
            model_version
        )
        DO NOTHING
    """)

    try:
        with engine.begin() as connection:
            result = connection.execute(query, records)

            inserted_count = result.rowcount

            if inserted_count not in (0, 24):
                raise RuntimeError(
                    f"Unexpected insertion count: {inserted_count}"
                )

        return inserted_count

    except SQLAlchemyError as error:
        raise RuntimeError(
            "Failed to persist demand forecasts."
        ) from error
