import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingRegressor
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from forecast import build_forecast_features, load_model, generate_forecast


FEATURES = [
    "hour",
    "day_of_week",
    "month",
    "day_of_year",
    "is_weekend",
    "hour_sin",
    "hour_cos",
    "weekday_sin",
    "weekday_cos",
    "month_sin",
    "month_cos",
    "lag_24",
    "lag_48",
    "lag_168",
    "lag_336"
]


@pytest.fixture
def sample_history():
    """Create 400 hours of synthetic historical demand."""

    origin = pd.Timestamp("2024-06-30 23:00:00")

    index = pd.date_range(
        end=origin,
        periods=400,
        freq="h"
    )

    history = pd.Series(
        np.arange(400, dtype=float),
        index=index,
        name="cnt"
    )

    return history, origin


def test_forecast_features_shape(sample_history):
    history, origin = sample_history

    result = build_forecast_features(
        history,
        origin,
        FEATURES
    )

    assert result.shape == (24, 15)


def test_forecast_features_have_no_missing_values(sample_history):
    history, origin = sample_history

    result = build_forecast_features(
        history,
        origin,
        FEATURES
    )

    assert result.isna().sum().sum() == 0


def test_forecast_features_preserve_column_order(sample_history):
    history, origin = sample_history

    result = build_forecast_features(
        history,
        origin,
        FEATURES
    )

    assert result.columns.tolist() == FEATURES


def test_invalid_forecast_origin(sample_history):
    history, origin = sample_history

    invalid_origin = origin - pd.Timedelta(hours=1)

    with pytest.raises(ValueError):
        build_forecast_features(
            history,
            invalid_origin,
            FEATURES
        )


def test_duplicate_timestamps(sample_history):
    history, origin = sample_history

    duplicate_history = pd.concat([
        history,
        history.iloc[[-1]]
    ])

    with pytest.raises(ValueError):
        build_forecast_features(
            duplicate_history,
            origin,
            FEATURES
        )


def test_future_observations_rejected(sample_history):
    history, origin = sample_history

    future_timestamp = origin + pd.Timedelta(hours=1)

    history.loc[future_timestamp] = 100

    with pytest.raises(ValueError):
        build_forecast_features(
            history,
            origin,
            FEATURES
        )


def test_isolated_missing_value_is_interpolated(sample_history):
    history, origin = sample_history

    future_index = pd.date_range(
        start=origin + pd.Timedelta(hours=1),
        periods=24,
        freq="h"
    )

    missing_timestamp = (
        future_index[0] - pd.Timedelta(hours=168)
    )

    history.loc[missing_timestamp] = np.nan

    result = build_forecast_features(
        history,
        origin,
        FEATURES
    )

    assert result.isna().sum().sum() == 0

    assert (
        missing_timestamp.isoformat()
        in result.attrs["imputed_history_timestamps"]
    )


def test_long_missing_gap_is_rejected(sample_history):
    history, origin = sample_history

    future_index = pd.date_range(
        start=origin + pd.Timedelta(hours=1),
        periods=24,
        freq="h"
    )

    missing_timestamp = (
        future_index[0] - pd.Timedelta(hours=168)
    )

    history.loc[missing_timestamp] = np.nan
    history.loc[
        missing_timestamp + pd.Timedelta(hours=1)
    ] = np.nan

    with pytest.raises(ValueError):
        build_forecast_features(
            history,
            origin,
            FEATURES
        )

def test_load_model_success():
    model_path = Path("models/bikeshare_hgb_24h.joblib")

    bundle = load_model(model_path)

    assert "model" in bundle
    assert "features" in bundle
    assert bundle["model"].n_features_in_ == len(bundle["features"])


def test_generate_forecast(sample_history):
    history, origin = sample_history

    # Synthetic model for testing the inference interface
    X = pd.DataFrame(
        np.random.default_rng(42).random((100, 15)),
        columns=FEATURES
    )
    y = np.random.default_rng(42).uniform(0, 500, 100)

    model = HistGradientBoostingRegressor(random_state=42)
    model.fit(X, y)

    bundle = {
        "model": model,
        "features": FEATURES,
        "target": "cnt",
        "forecast_horizon": 24
    }

    result = generate_forecast(history, origin, bundle)

    assert result.shape == (24, 2)
    assert result["predicted_cnt"].notna().all()
    assert (result["predicted_cnt"] >= 0).all()
    assert result["forecast_timestamp"].is_monotonic_increasing