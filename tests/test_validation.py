from pathlib import Path
import sys

import pandas as pd
import pytest

PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.validation import validate_data


def create_valid_dataframe():
    """Create a small dataset with valid rental records."""

    return pd.DataFrame({
        "instant": [1, 2],
        "timestamp": pd.to_datetime([
            "2011-01-01 00:00:00",
            "2011-01-01 01:00:00"
        ]),
        "dteday": pd.to_datetime([
            "2011-01-01",
            "2011-01-01"
        ]),
        "season": [1, 1],
        "yr": [0, 0],
        "mnth": [1, 1],
        "hr": [0, 1],
        "holiday": [0, 0],
        "weekday": [6, 6],
        "workingday": [0, 0],
        "weathersit": [1, 1],
        "temp": [0.24, 0.22],
        "atemp": [0.28, 0.27],
        "hum": [0.81, 0.80],
        "windspeed": [0.0, 0.0],
        "casual": [3, 8],
        "registered": [13, 32],
        "cnt": [16, 40],
    })

def test_valid_dataframe():
    df = create_valid_dataframe()

    validate_data(df)

def test_missing_column():
    df = create_valid_dataframe()
    df = df.drop(columns=["weathersit"])

    with pytest.raises(ValueError):
        validate_data(df)
def test_duplicate_timestamp():
    df = create_valid_dataframe()
    df.loc[1, "timestamp"] = df.loc[0, "timestamp"]

    with pytest.raises(ValueError):
        validate_data(df)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))

def test_inconsistent_rental_total():
    df = create_valid_dataframe()
    df.loc[0, "cnt"] = 999

    with pytest.raises(ValueError):
        validate_data(df)