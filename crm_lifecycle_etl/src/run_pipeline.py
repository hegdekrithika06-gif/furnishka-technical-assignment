
import subprocess
import sys
import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "pipeline.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

STEPS = [
    "deduplicate",
    "quarantine_orphans",
    "clean_activities",
    "normalize_datasets",
    "check_future_activities",
    "lead_scoring",
    "lifecycle_routing",
    "validate_routing",
    "load_warehouse",
    "run_analytics"
]

def run_pipeline():
    logging.info("CRM ETL pipeline started")

    for step in STEPS:
        module = f"crm_lifecycle_etl.src.{step}"

        print(f"\nRunning: {step}")
        logging.info("Starting step: %s", step)

        result = subprocess.run(
            [sys.executable, "-m", module],
            cwd=PROJECT_ROOT.parent,
            capture_output=True,
            text=True
        )

        if result.stdout:
            print(result.stdout)

        if result.returncode != 0:
            print(f"FAILED: {step}")
            print(result.stderr)

            logging.error(
                "Step failed: %s | Error: %s",
                step,
                result.stderr
            )
            logging.error("Pipeline stopped due to failure")
            return 1

        logging.info("Completed step: %s", step)

    logging.info("CRM ETL pipeline completed successfully")
    print("\nSUCCESS: CRM ETL pipeline completed!")
    return 0


if __name__ == "__main__":
    sys.exit(run_pipeline())
