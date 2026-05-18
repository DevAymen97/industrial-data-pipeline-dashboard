"""Create dashboard-ready CSV exports for Power BI."""

import logging
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import CLEAN_DATA_FILE, KPI_SUMMARY_FILE, MONTHLY_SUMMARY_FILE, POWERBI_DATASET_FILE, setup_logging


def create_kpi_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Create a one-row KPI summary for dashboard cards."""
    return pd.DataFrame(
        [
            {
                "total_production_tons": round(data["production_quantity_tons"].sum(), 2),
                "average_energy_consumption_kwh": round(data["energy_consumption_kwh"].mean(), 2),
                "total_downtime_minutes": round(data["downtime_minutes"].sum(), 2),
                "maintenance_incident_count": int((data["maintenance_incident"] == "Yes").sum()),
                "average_quality_score": round(data["quality_score"].mean(), 2),
                "anomaly_count": int((data["anomaly_flag"] == "Yes").sum()),
            }
        ]
    )


def create_monthly_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Create monthly metrics for trend charts."""
    return (
        data.groupby(["year", "month"], as_index=False)
        .agg(
            production_quantity_tons=("production_quantity_tons", "sum"),
            energy_consumption_kwh=("energy_consumption_kwh", "sum"),
            downtime_minutes=("downtime_minutes", "sum"),
            maintenance_incidents=("maintenance_incident", lambda values: (values == "Yes").sum()),
            average_quality_score=("quality_score", "mean"),
            anomaly_count=("anomaly_flag", lambda values: (values == "Yes").sum()),
        )
        .round(2)
    )


def main() -> None:
    setup_logging()
    try:
        data = pd.read_csv(CLEAN_DATA_FILE)
        data["date"] = pd.to_datetime(data["date"]).dt.date

        data.to_csv(POWERBI_DATASET_FILE, index=False)
        create_kpi_summary(data).to_csv(KPI_SUMMARY_FILE, index=False)
        create_monthly_summary(data).to_csv(MONTHLY_SUMMARY_FILE, index=False)

        logging.info("Power BI exports created successfully.")
        print(f"Dashboard dataset exported: {POWERBI_DATASET_FILE}")
        print(f"KPI summary exported: {KPI_SUMMARY_FILE}")
        print(f"Monthly summary exported: {MONTHLY_SUMMARY_FILE}")
    except FileNotFoundError:
        logging.exception("Cleaned data file was not found.")
        print("Error: run python src/clean_data.py first.")


if __name__ == "__main__":
    main()
