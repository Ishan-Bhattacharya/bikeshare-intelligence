import pandas as pd


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """Create analytical features from the cleaned dataset."""

    transformed_df = df.copy()

    # 1. Create timestamp
    transformed_df["timestamp"] = (
        transformed_df["dteday"]
        + pd.to_timedelta(transformed_df["hr"], unit="h")
    )

    # 2. Calendar features
    transformed_df["year"] = transformed_df["timestamp"].dt.year
    transformed_df["month"] = transformed_df["timestamp"].dt.month
    transformed_df["day"] = transformed_df["timestamp"].dt.day
    transformed_df["hour"] = transformed_df["timestamp"].dt.hour
    transformed_df["day_of_week"] = (
        transformed_df["timestamp"].dt.dayofweek
    )
    transformed_df["day_name"] = (
        transformed_df["timestamp"].dt.day_name()
    )
    transformed_df["quarter"] = (
        transformed_df["timestamp"].dt.quarter
    )

    transformed_df["isweekend"] = (
        transformed_df["day_of_week"].isin([5, 6]).astype(int)
    )

    # 3. Categorical features
    season_mapping = {
        1: "Spring",
        2: "Summer",
        3: "Fall",
        4: "Winter"
    }

    weather_mapping = {
        1: "Clear",
        2: "Mist/Cloudy",
        3: "Light Rain/Snow",
        4: "Heavy Rain/Snow"
    }

    transformed_df["season_name"] = (
        transformed_df["season"].map(season_mapping)
    )

    transformed_df["weather_name"] = (
        transformed_df["weathersit"].map(weather_mapping)
    )

    # 4. Convert normalized weather measurements
    transformed_df["temp_c"] = transformed_df["temp"] * 41
    transformed_df["atemp_c"] = transformed_df["atemp"] * 50
    transformed_df["humidity_pct"] = transformed_df["hum"] * 100
    transformed_df["windspeed_kmh"] = (
        transformed_df["windspeed"] * 67
    )

    # 5. Validate transformation results
    if transformed_df["timestamp"].duplicated().any():
        raise ValueError("Duplicate timestamps detected.")

    if transformed_df["season_name"].isna().any():
        raise ValueError("Invalid season categories detected.")

    if transformed_df["weather_name"].isna().any():
        raise ValueError("Invalid weather categories detected.")

    print("Data transformation completed.")
    print(f"Records processed: {len(transformed_df)}")
    print(f"Total columns: {len(transformed_df.columns)}")

    return transformed_df