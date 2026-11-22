from pathlib import Path
import sys
PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0,PROJECT_ROOT)
from src.extract import extract_data
from src.clean import clean_data
from src.transform import transform_data
from src.validation import validate_data
from src.export import export_data
from src.load import (
    load_to_staging,
    promote_to_analytics,
    verify_analytics,
)
from src.project_logging import get_logger


logger = get_logger("pipeline")


def run_pipeline():

    logger.info("========== BIKESHARE ETL PIPELINE STARTED ==========")

    try:

        # 1. Extract
        logger.info("[1/8] Extracting raw data")
        raw_df = extract_data()

        # 2. Clean
        logger.info("[2/8] Cleaning data")
        cleaned_df = clean_data(raw_df)

        # 3. Transform
        logger.info("[3/8] Transforming data")
        transformed_df = transform_data(cleaned_df)

        # 4. Validate
        logger.info("[4/8] Validating transformed data")
        validate_data(transformed_df)

        # 5. Export
        logger.info("[5/8] Exporting transformed data")
        export_data(transformed_df)

        # 6. Load staging
        logger.info("[6/8] Loading PostgreSQL staging")
        load_to_staging(transformed_df)

        # 7. Promote
        logger.info("[7/8] Promoting records to analytics")
        promote_to_analytics()

        logger.info("[8/8] Verifying PostgreSQL analytics data")
        verify_analytics(transformed_df)

        logger.info("========== PIPELINE COMPLETED SUCCESSFULLY ==========")

    except Exception:
        logger.exception("PIPELINE EXECUTION FAILED")
        raise


if __name__ == "__main__":
    run_pipeline()