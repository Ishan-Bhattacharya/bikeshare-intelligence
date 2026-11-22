import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Perform data cleaning on the extracted dataset."""

    cleaned_df = df.copy()

    # Convert date column to datetime
    cleaned_df["dteday"] = pd.to_datetime(
        cleaned_df["dteday"],
        format="%Y-%m-%d",
        errors="raise"
    )

    # Validate date conversion
    if cleaned_df["dteday"].isna().any():
        raise ValueError("Invalid dates detected.")

    # Verify rental count consistency
    inconsistent = (
        cleaned_df["cnt"]
        != cleaned_df["casual"] + cleaned_df["registered"]
    )

    if inconsistent.any():
        raise ValueError(
            f"{inconsistent.sum()} inconsistent rental records found."
        )

    print("Data cleaning completed.")
    print(f"Records retained: {len(cleaned_df)}")

    return cleaned_df