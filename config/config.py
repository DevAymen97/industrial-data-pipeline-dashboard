"""Central configuration for the industrial data pipeline project."""

from pathlib import Path
import logging
import os

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXPORTS_DIR = DATA_DIR / "exports"
REPORTS_DIR = DATA_DIR / "reports"
LOGS_DIR = PROJECT_ROOT / "logs"
SQL_DIR = PROJECT_ROOT / "sql"

RAW_DATA_FILE = RAW_DATA_DIR / "industrial_data_raw.csv"
CLEAN_DATA_FILE = PROCESSED_DATA_DIR / "industrial_data_clean.csv"
POWERBI_DATASET_FILE = EXPORTS_DIR / "industrial_dashboard_dataset.csv"
KPI_SUMMARY_FILE = EXPORTS_DIR / "kpi_summary.csv"
MONTHLY_SUMMARY_FILE = EXPORTS_DIR / "monthly_summary.csv"
DATA_QUALITY_REPORT_FILE = REPORTS_DIR / "data_quality_report.txt"
PIPELINE_LOG_FILE = LOGS_DIR / "pipeline.log"

for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, EXPORTS_DIR, REPORTS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

load_dotenv(PROJECT_ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "industrial_data"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}


def get_database_url() -> str:
    """Build a PostgreSQL connection URL for SQLAlchemy."""
    return (
        f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
        f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )


def setup_logging() -> None:
    """Configure logging for pipeline scripts."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(PIPELINE_LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
