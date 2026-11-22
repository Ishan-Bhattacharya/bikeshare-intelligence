import pandas as pd


REQUIRED_COLUMNS = [
    "instant",
    "timestamp",
    "dteday",
    "season",
    "yr",
    "mnth",
    "hr",
    "holiday",
    "weekday",
    "workingday",
    "weathersit",
    "temp",
    "atemp",
    "hum",
    "windspeed",
    "casual",
    "registered",
    "cnt",
]


def validate_columns(df: pd.DataFrame) -> None:
    """Ensure all required columns exist."""

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )


def validate_missing_values(df: pd.DataFrame) -> None:
    """Check for missing values."""

    missing = df[REQUIRED_COLUMNS].isnull().sum()
    missing = missing[missing > 0]

    if not missing.empty:
        raise ValueError(
            f"Missing values detected:\n{missing}"
        )


def validate_duplicates(df: pd.DataFrame) -> None:
    """Check primary identifiers and timestamps."""

    if df["instant"].duplicated().any():
        raise ValueError("Duplicate instant IDs detected.")

    if df["timestamp"].duplicated().any():
        raise ValueError("Duplicate timestamps detected.")


def validate_rental_totals(df: pd.DataFrame) -> None:
    """Ensure total rentals equal casual + registered rentals."""

    inconsistent = (
        df["cnt"] != df["casual"] + df["registered"]
    )

    if inconsistent.any():
        raise ValueError(
            f"{inconsistent.sum()} inconsistent rental records found."
        )


def validate_data(df: pd.DataFrame) -> None:
    """Run all validation checks."""

    validate_columns(df)
    validate_missing_values(df)
    validate_duplicates(df)
    validate_rental_totals(df)

    print("All data validation checks passed.")