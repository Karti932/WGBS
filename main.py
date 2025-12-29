import subprocess
import sys
import os
from utils.utils import setup_logging

def run_step(script_path, description, logger):
    """
    Run an individual pipeline step and handle errors cleanly.
    """
    logger.info(f"========== STARTING: {description} ==========")
    try:
        subprocess.run(
            [sys.executable, script_path],
            check=True
        )
        logger.info(f"========== COMPLETED: {description} ==========\n")
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Pipeline failed during step: {description}")
        logger.error(f"Error: {e}")
        sys.exit(1)

def main():
    # Ensure logs directory exists
    os.makedirs("logs", exist_ok=True)

    # Setup main pipeline logger
    logger = setup_logging("logs/pipeline.log")

    logger.info("🚀 Starting WGBS Analysis Pipeline")

    # Ordered pipeline steps
    steps = [
    ("scripts/01_qc.py", "Quality Control & Trimming"),
    ("scripts/02_alignment.py", "Bismark Alignment"),
    ("scripts/03_methylation_extraction.py", "Methylation Extraction"),
    ("scripts/04_age_prediction.py", "Biological Age Prediction"),
    ("scripts/05_cancer_screening.py", "Cancer Screening Analysis"),
]

    # Execute pipeline steps sequentially
    for script, description in steps:
        if not os.path.exists(script):
            logger.error(f"❌ Script not found: {script}")
            sys.exit(1)

        run_step(script, description, logger)

    logger.info("✅ WGBS Analysis Pipeline completed successfully")

if __name__ == "__main__":
    main()
