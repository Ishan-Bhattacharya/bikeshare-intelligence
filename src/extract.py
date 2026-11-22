import pandas as pd
from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.config import RAW_DATA_PATH


def extract_data() -> pd.DataFrame:

    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {RAW_DATA_PATH}"
        )

    df = pd.read_csv(RAW_DATA_PATH)

    if df.empty:
        raise ValueError("The extracted dataset is empty.")

    print("Data extraction successful.")
    print(f"Records extracted: {len(df)}")
    print(f"Columns extracted: {len(df.columns)}")

    return df