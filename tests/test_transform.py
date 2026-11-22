from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
from src.extract import extract_data
from src.clean import clean_data
from src.transform import transform_data


if __name__ == "__main__":

    # Step 1: Extract
    raw_df = extract_data()

    # Step 2: Clean
    cleaned_df = clean_data(raw_df)

    # Step 3: Transform
    transformed_df = transform_data(cleaned_df)

    # Step 4: Validate output

    print("\n--- Transformation Validation ---")

    # Timestamp validation
    print(
        "Timestamp duplicates:",
        transformed_df["timestamp"].duplicated().sum()
    )

    print(
        "Timestamp range:",
        transformed_df["timestamp"].min(),
        "to",
        transformed_df["timestamp"].max()
    )

    # Calendar consistency
    print(
        "Year consistency:",
        (
            transformed_df["year"]
            == transformed_df["yr"] + 2011
        ).all()
    )

    print(
        "Month consistency:",
        (
            transformed_df["month"]
            == transformed_df["mnth"]
        ).all()
    )

    print(
        "Hour consistency:",
        (
            transformed_df["hour"]
            == transformed_df["hr"]
        ).all()
    )

    # Weekend consistency
    expected_weekend = (
        transformed_df["day_of_week"].isin([5, 6]).astype(int)
    )

    print(
        "Weekend consistency:",
        (
            transformed_df["isweekend"]
            == expected_weekend
        ).all()
    )

    # Category validation
    print(
        "Missing season categories:",
        transformed_df["season_name"].isna().sum()
    )

    print(
        "Missing weather categories:",
        transformed_df["weather_name"].isna().sum()
    )

    # Final dataset
    print("\nFinal dataset shape:", transformed_df.shape)

    print("\nFinal dataset columns:")
    print(transformed_df.columns.tolist())

    print("\nTransformation test completed.")