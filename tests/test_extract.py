from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.extract import extract_data

if __name__ == "__main__":
    df = extract_data()

    print("\nDataset preview:")
    print(df.head())

    print("\nDataset information:")
    print(df.info())

    print("\nDataset shape:")
    print(df.shape)