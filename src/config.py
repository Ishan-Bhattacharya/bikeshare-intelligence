from pathlib import Path
import os
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw"
RAW_DATA_PATH = RAW_DATA_DIR / "hour.csv"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
TRANSFORMED_CSV_PATH = PROCESSED_DATA_DIR / "hourly_transformed.csv"
TRANSFORMED_PARQUET_PATH = PROCESSED_DATA_DIR / "hourly_transformed.parquet"

NOTEBOOK_DIR = PROJECT_ROOT / "notebooks"
REPORT_DIR = PROJECT_ROOT / "reports"
LOG_DIR = PROJECT_ROOT / "logs"