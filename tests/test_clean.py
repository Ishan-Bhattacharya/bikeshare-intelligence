from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.extract import extract_data
from src.clean import clean_data


if __name__ == "__main__":

    # Extract raw dataset
    raw_df = extract_data()

    # Clean dataset
    cleaned_df = clean_data(raw_df)

    print("\nCleaned dataset information:")
    cleaned_df.info()

    print("\nDataset shape:")
    print(cleaned_df.shape)

    print("\nDate column datatype:")
    print(cleaned_df["dteday"].dtype)

    print("\nRental consistency:")
    print(
        (
            cleaned_df["cnt"]
            == cleaned_df["casual"] + cleaned_df["registered"]
        ).all()
    )