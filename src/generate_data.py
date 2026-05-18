"""Generate simulated industrial production data with realistic data issues."""

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import RAW_DATA_FILE, setup_logging


SITES = ["Khouribga", "Benguerir", "Jorf Lasfar", "Safi"]
MACHINES = [f"MCH-{number:03d}" for number in range(1, 16)]
PRODUCT_TYPES = ["Phosphate", "Fertilizer", "Acid"]
SHIFTS = ["Morning", "Evening", "Night"]
TEAMS = ["Team A", "Team B", "Team C", "Team D"]


def create_base_dataset(number_of_rows: int = 1500) -> pd.DataFrame:
    """Create a realistic industrial dataset before adding data quality issues."""
    rng = np.random.default_rng(42)
    dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")

    data = pd.DataFrame(
        {
            "record_id": range(1, number_of_rows + 1),
            "date": rng.choice(dates, size=number_of_rows),
            "site": rng.choice(SITES, size=number_of_rows, p=[0.32, 0.24, 0.26, 0.18]),
            "machine_id": rng.choice(MACHINES, size=number_of_rows),
            "product_type": rng.choice(PRODUCT_TYPES, size=number_of_rows, p=[0.45, 0.35, 0.20]),
            "shift": rng.choice(SHIFTS, size=number_of_rows),
            "operator_team": rng.choice(TEAMS, size=number_of_rows),
        }
    )

    product_base_production = {"Phosphate": 150, "Fertilizer": 110, "Acid": 80}
    product_base_energy = {"Phosphate": 420, "Fertilizer": 360, "Acid": 300}

    data["production_quantity_tons"] = [
        max(5, rng.normal(product_base_production[product], 28))
        for product in data["product_type"]
    ]
    data["energy_consumption_kwh"] = [
        max(100, production * rng.normal(product_base_energy[product], 35) / 100)
        for production, product in zip(data["production_quantity_tons"], data["product_type"])
    ]
    data["downtime_minutes"] = rng.gamma(shape=2.0, scale=22.0, size=number_of_rows).round(1)
    data["maintenance_incident"] = np.where(data["downtime_minutes"] > 75, "Yes", "No")
    data["incident_severity"] = np.select(
        [
            data["maintenance_incident"].eq("No"),
            data["downtime_minutes"].between(75, 120),
            data["downtime_minutes"].between(121, 200),
            data["downtime_minutes"] > 200,
        ],
        ["None", "Low", "Medium", "High"],
        default="Low",
    )
    data["defect_rate"] = rng.beta(a=2, b=10, size=number_of_rows) * 15
    data["quality_score"] = 100 - (data["defect_rate"] * 2.1) - rng.normal(0, 4, number_of_rows)
    data["quality_score"] = data["quality_score"].clip(45, 100)

    numeric_columns = [
        "production_quantity_tons",
        "energy_consumption_kwh",
        "downtime_minutes",
        "defect_rate",
        "quality_score",
    ]
    data[numeric_columns] = data[numeric_columns].round(2)
    return data


def add_data_issues(data: pd.DataFrame) -> pd.DataFrame:
    """Add missing values, duplicates, inconsistent text, and abnormal values."""
    rng = np.random.default_rng(7)
    data_with_issues = data.copy()

    site_issue_rows = rng.choice(data_with_issues.index, size=45, replace=False)
    product_issue_rows = rng.choice(data_with_issues.index, size=35, replace=False)
    data_with_issues.loc[site_issue_rows[:15], "site"] = "khouribga"
    data_with_issues.loc[site_issue_rows[15:30], "site"] = "KHOURIBGA"
    data_with_issues.loc[site_issue_rows[30:], "site"] = "Jorf-lasfar"
    data_with_issues.loc[product_issue_rows[:18], "product_type"] = "fertilizer"
    data_with_issues.loc[product_issue_rows[18:], "product_type"] = "FERTILIZER"

    for column, count in {
        "site": 18,
        "product_type": 14,
        "shift": 12,
        "production_quantity_tons": 16,
        "energy_consumption_kwh": 12,
        "quality_score": 10,
    }.items():
        missing_rows = rng.choice(data_with_issues.index, size=count, replace=False)
        data_with_issues.loc[missing_rows, column] = np.nan

    negative_production_rows = rng.choice(data_with_issues.index, size=10, replace=False)
    high_energy_rows = rng.choice(data_with_issues.index, size=10, replace=False)
    high_downtime_rows = rng.choice(data_with_issues.index, size=12, replace=False)

    data_with_issues.loc[negative_production_rows, "production_quantity_tons"] = -rng.uniform(5, 80, 10)
    data_with_issues.loc[high_energy_rows, "energy_consumption_kwh"] *= rng.uniform(4, 7, 10)
    data_with_issues.loc[high_downtime_rows, "downtime_minutes"] = rng.uniform(240, 540, 12)

    duplicate_rows = data_with_issues.sample(n=30, random_state=22)
    return pd.concat([data_with_issues, duplicate_rows], ignore_index=True)


def main() -> None:
    setup_logging()
    logging.info("Generating raw industrial data...")
    raw_data = add_data_issues(create_base_dataset())
    raw_data.to_csv(RAW_DATA_FILE, index=False)
    logging.info("Raw data saved to %s with %s rows.", RAW_DATA_FILE, len(raw_data))
    print(f"Raw data generated: {RAW_DATA_FILE}")
    print(f"Rows: {len(raw_data)}")


if __name__ == "__main__":
    main()
