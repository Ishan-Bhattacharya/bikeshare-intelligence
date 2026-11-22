from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.config import (
    PROCESSED_DATA_DIR,
    TRANSFORMED_CSV_PATH,
    TRANSFORMED_PARQUET_PATH
)

def export_data(df):

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        TRANSFORMED_CSV_PATH,
        index = False
    )

    df.to_parquet(
        TRANSFORMED_PARQUET_PATH,
        index = False
    )

    print("Data export completed.")
    print(f"CSV: {TRANSFORMED_CSV_PATH}")
    print(f"Parquet: {TRANSFORMED_PARQUET_PATH}")