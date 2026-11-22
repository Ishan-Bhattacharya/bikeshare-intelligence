import pandas as pd
from pathlib import Path
import sys

PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from src.extract import extract_data
from src.clean import clean_data
from src.transform import transform_data
from src.export import export_data

from src.config import (
    TRANSFORMED_CSV_PATH,
    TRANSFORMED_PARQUET_PATH,
)


if __name__ == "__main__":

    # Run the ETL preparation steps
    raw_df = extract_data()
    cleaned_df = clean_data(raw_df)
    transformed_df = transform_data(cleaned_df)

    # Export transformed data
    export_data(transformed_df)

    # Read exported files back
    csv_df = pd.read_csv(
        TRANSFORMED_CSV_PATH,
        parse_dates=["dteday", "timestamp"]
    )

    parquet_df = pd.read_parquet(
        TRANSFORMED_PARQUET_PATH
    )

    # Validate exported data
    print("\n--- Export Validation ---")

    print("CSV exists:", TRANSFORMED_CSV_PATH.exists())
    print("Parquet exists:", TRANSFORMED_PARQUET_PATH.exists())

    print("Original shape:", transformed_df.shape)
    print("CSV shape:", csv_df.shape)
    print("Parquet shape:", parquet_df.shape)

    print(
        "CSV columns match:",
        csv_df.columns.tolist() == transformed_df.columns.tolist()
    )

    print(
        "Parquet columns match:",
        parquet_df.columns.tolist() == transformed_df.columns.tolist()
    )

    print(
        "CSV row count preserved:",
        len(csv_df) == len(transformed_df)
    )

    print(
        "Parquet row count preserved:",
        len(parquet_df) == len(transformed_df)
    )

    print(
        "Parquet timestamp dtype:",
        parquet_df["timestamp"].dtype
    )