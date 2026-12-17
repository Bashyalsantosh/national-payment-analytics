
import logging
import sys
import time
from pathlib import Path

from src.generate_data import generate_data
from src.extract import extract_data
from src.transform import transform
from src.load import load_data


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "pipeline.log"


def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )


def run_pipeline():
    setup_logging()
    logger = logging.getLogger(__name__)

    start_time = time.perf_counter()

    logger.info("===== ETL PIPELINE STARTED =====")

    try:
        # Step 1: Generate
        logger.info("STEP 1: Generating synthetic data")
        generate_data()

        # Step 2: Extract
        logger.info("STEP 2: Extracting raw data")
        extracted_df = extract_data()

        logger.info(
            "Extracted records: %s",
            f"{len(extracted_df):,}"
        )

        # Step 3: Transform
        logger.info("STEP 3: Transforming data")
        transform_result = transform()

        # Step 4: Load
        logger.info("STEP 4: Loading Gold warehouse")
        load_result = load_data()

        duration = time.perf_counter() - start_time

        logger.info("===== PIPELINE SUMMARY =====")
        logger.info(
            "Raw records: %s",
            f"{transform_result['raw_records']:,}"
        )
        logger.info(
            "Clean records: %s",
            f"{transform_result['clean_records']:,}"
        )
        logger.info(
            "New records inserted: %s",
            f"{load_result['inserted_records']:,}"
        )
        logger.info(
            "Total fact records: %s",
            f"{load_result['fact_records']:,}"
        )
        logger.info("Duration: %.2f seconds", duration)
        logger.info("===== PIPELINE COMPLETED =====")

        return 0

    except Exception:
        logger.exception("ETL PIPELINE FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(run_pipeline())
