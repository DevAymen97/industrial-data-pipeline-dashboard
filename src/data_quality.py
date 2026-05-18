"""Run data quality checks on the cleaned industrial dataset."""

import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import CLEAN_DATA_FILE, DATA_QUALITY_REPORT_FILE, setup_logging


REQUIRED_COLUMNS = [
    "record_id",
    "date",
    "site",
    "machine_id",
    "product_type",
    "shift",
    "production_quantity_tons",
    "energy_consumption_kwh",
    "downtime_minutes",
    "maintenance_incident",
    "incident_severity",
    "defect_rate",
    "quality_score",
    "operator_team",
    "month",
    "year",
    "energy_per_ton",
    "downtime_status",
    "quality_status",
    "anomaly_flag",
]


def evaluate_check(name: str, condition: bool, passed: list[str], failed: list[str]) -> None:
    """Store a check result in the correct list."""
    if condition:
        passed.append(name)
    else:
        failed.append(name)


def build_report(data: pd.DataFrame) -> str:
    """Build a readable data quality report."""
    passed_checks = []
    failed_checks = []

    parsed_dates = pd.to_datetime(data["date"], errors="coerce") if "date" in data.columns else pd.Series(dtype="datetime64[ns]")

    evaluate_check("All required columns exist", set(REQUIRED_COLUMNS).issubset(data.columns), passed_checks, failed_checks)
    evaluate_check("No missing site values", data["site"].notna().all(), passed_checks, failed_checks)
    evaluate_check("Production quantity is positive", (data["production_quantity_tons"] > 0).all(), passed_checks, failed_checks)
    evaluate_check("Quality score is between 0 and 100", data["quality_score"].between(0, 100).all(), passed_checks, failed_checks)
    evaluate_check("Defect rate is between 0 and 15", data["defect_rate"].between(0, 15).all(), passed_checks, failed_checks)
    evaluate_check("Date column is valid", parsed_dates.notna().all(), passed_checks, failed_checks)
    evaluate_check("Energy consumption is positive", (data["energy_consumption_kwh"] > 0).all(), passed_checks, failed_checks)
    evaluate_check("Downtime is not negative", (data["downtime_minutes"] >= 0).all(), passed_checks, failed_checks)
    evaluate_check("No duplicate record_id", data["record_id"].duplicated().sum() == 0, passed_checks, failed_checks)

    conclusion = (
        "Conclusion: the cleaned dataset is ready for SQL loading and dashboard exports."
        if not failed_checks
        else "Conclusion: some checks failed and should be reviewed before dashboard publication."
    )

    report_lines = [
        "Industrial Data Quality Report",
        "=" * 32,
        f"Rows: {len(data)}",
        f"Columns: {len(data.columns)}",
        "",
        "Missing values by column:",
        data.isna().sum().to_string(),
        "",
        f"Duplicate record_id count: {data['record_id'].duplicated().sum()}",
        "",
        "Passed checks:",
        *[f"- {check}" for check in passed_checks],
        "",
        "Failed checks:",
        *([f"- {check}" for check in failed_checks] if failed_checks else ["- None"]),
        "",
        conclusion,
    ]
    return "\n".join(report_lines)


def main() -> None:
    setup_logging()
    try:
        data = pd.read_csv(CLEAN_DATA_FILE)
        report = build_report(data)
        DATA_QUALITY_REPORT_FILE.write_text(report, encoding="utf-8")
        logging.info("Data quality report saved to %s.", DATA_QUALITY_REPORT_FILE)
        print(report)
    except FileNotFoundError:
        logging.exception("Cleaned data file was not found.")
        print("Error: run python src/clean_data.py first.")


if __name__ == "__main__":
    main()
