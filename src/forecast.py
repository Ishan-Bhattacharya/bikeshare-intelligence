import numpy as np
import pandas as pd
import joblib
from pathlib import Path

def load_model(model_path):
    """Load the trained forecasting model and its configuration."""

    model_path = Path(model_path)

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {model_path}"
        )

    bundle = joblib.load(model_path)

    required_keys = {
        "model",
        "features",
        "target",
        "forecast_horizon",
        "forecast_frequency",
        "forecast_origin",
        "prediction_postprocessing"
    }

    missing_keys = required_keys - bundle.keys()

    if missing_keys:
        raise ValueError(
            f"Invalid model bundle. Missing keys: {missing_keys}"
        )

    model = bundle["model"]
    features = bundle["features"]

    if model.n_features_in_ != len(features):
        raise ValueError("Model and feature configuration mismatch.")

    return bundle

def generate_forecast(history, forecast_origin, bundle):
    """Generate a non-negative 24-hour demand forecast."""
    history = prepare_history(history, max_gap=1)

    features = bundle["features"]

    X_future = build_forecast_features(
        history=history,
        forecast_origin=forecast_origin,
        features=features
    )

    model = bundle["model"]

    predictions = model.predict(X_future)

    # Enforce non-negative rental demand
    predictions = np.maximum(predictions, 0)

    forecast = pd.DataFrame(
        {
            "forecast_timestamp": X_future.index,
            "predicted_cnt": predictions
        }
    )

    return forecast

def prepare_history(history, max_gap=1):
    """Validate and prepare historical demand without global interpolation."""

    history = history.copy().sort_index()

    if not isinstance(history.index, pd.DatetimeIndex):
        raise TypeError("History must have a DatetimeIndex.")

    if history.index.has_duplicates:
        raise ValueError("Duplicate timestamps found.")

    if not isinstance(max_gap, int) or isinstance(max_gap, bool) or max_gap < 1:
        raise ValueError("max_gap must be a positive integer.")

    return history

def build_forecast_features(history, forecast_origin, features):
    """
    Build the feature matrix for the next 24 hours.

    Missing historical values are interpolated only when they are
    isolated one-hour gaps required by the forecast.
    """

    forecast_origin = pd.Timestamp(forecast_origin)

    # Validate forecast origin
    if (
        forecast_origin.hour != 23
        or forecast_origin.minute != 0
        or forecast_origin.second != 0
        or forecast_origin.microsecond != 0
    ):
        raise ValueError("Forecast origin must be 23:00.")

    if not isinstance(history.index, pd.DatetimeIndex):
        raise TypeError("History must have a DatetimeIndex.")

    if history.index.has_duplicates:
        raise ValueError("Historical timestamps must be unique.")

    if (history.index > forecast_origin).any():
        raise ValueError("Historical data contains future observations.")

    history = history.copy().sort_index()

    # Create the next 24 hourly timestamps
    future_index = pd.date_range(
        start=forecast_origin + pd.Timedelta(hours=1),
        periods=24,
        freq="h"
    )

    # Identify every historical timestamp required by the lag features
    lags = [24, 48, 168, 336]

    required_timestamps = pd.DatetimeIndex(
        [
            ts
            for lag in lags
            for ts in future_index - pd.Timedelta(hours=lag)
        ]
    ).unique()

    # Repair only isolated missing timestamps required by this forecast
    imputed_timestamps = []

    for ts in required_timestamps:

        if ts in history.index and pd.notna(history.loc[ts]):
            continue

        previous_ts = ts - pd.Timedelta(hours=1)
        next_ts = ts + pd.Timedelta(hours=1)

        # Both immediate neighbours must exist and contain valid values
        if (
            previous_ts not in history.index
            or next_ts not in history.index
            or pd.isna(history.loc[previous_ts])
            or pd.isna(history.loc[next_ts])
        ):
            raise ValueError(
                f"Cannot safely estimate missing historical demand at {ts}. "
                "The missing observation may belong to a longer gap."
            )

        # Linear interpolation for one missing hourly observation
        history.loc[ts] = (
            history.loc[previous_ts] + history.loc[next_ts]
        ) / 2

        imputed_timestamps.append(ts)

    history = history.sort_index()

    # Calendar features
    feature_df = pd.DataFrame(index=future_index)

    feature_df["hour"] = future_index.hour
    feature_df["day_of_week"] = future_index.dayofweek
    feature_df["month"] = future_index.month
    feature_df["day_of_year"] = future_index.dayofyear

    feature_df["is_weekend"] = (
        future_index.dayofweek >= 5
    ).astype(int)

    # Cyclical features: preserve training-time formulas
    feature_df["hour_sin"] = np.sin(
        2 * np.pi * feature_df["hour"] / 24
    )

    feature_df["hour_cos"] = np.cos(
        2 * np.pi * feature_df["hour"] / 24
    )

    feature_df["weekday_sin"] = np.sin(
        2 * np.pi * feature_df["day_of_week"] / 7
    )

    feature_df["weekday_cos"] = np.cos(
        2 * np.pi * feature_df["day_of_week"] / 7
    )

    feature_df["month_sin"] = np.sin(
        2 * np.pi * feature_df["month"] / 12
    )

    feature_df["month_cos"] = np.cos(
        2 * np.pi * feature_df["month"] / 12
    )

    # Historical demand lags
    for lag in lags:

        historical_timestamps = (
            future_index - pd.Timedelta(hours=lag)
        )

        feature_df[f"lag_{lag}"] = (
            history.reindex(historical_timestamps).to_numpy()
        )

    # Preserve exact training feature order
    feature_df = feature_df[features]

    # Final completeness check
    if feature_df.isna().any().any():
        missing = feature_df.isna().sum()
        missing = missing[missing > 0]

        raise ValueError(
            f"Insufficient historical information:\n{missing}"
        )

    # Attach audit metadata after all DataFrame transformations
    feature_df.attrs = {
        "imputed_history_timestamps": [
            ts.isoformat() for ts in imputed_timestamps
        ]
    }

    return feature_df


# history = forecast_df["cnt"].copy()

# forecast_origin = pd.Timestamp("2012-12-31 23:00:00")

# forecast_features = build_forecast_features(
#     history=history,
#     forecast_origin=forecast_origin,
#     features=selected_features
# )

# display(forecast_features)

# print("Shape:", forecast_features.shape)
# print("Missing values:", forecast_features.isna().sum().sum())