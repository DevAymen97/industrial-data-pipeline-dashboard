"""Clean and transform the raw industrial dataset."""

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import CLEAN_DATA_FILE, RAW_DATA_FILE, setup_logging


SITE_STANDARDIZATION = {
    "khouribga": "Khouribga",
    "KHOURIBGA": "Khouribga",
    "Jorf-lasfar": "Jorf Lasfar",
    "jorf-lasfar": "Jorf Lasfar",
    "jorf lasfar": "Jorf Lasfar",
}

PRODUCT_STANDARDIZATION = {
    "fertilizer": "Fertilizer",
    "FERTILIZER": "Fertilizer",
    "phosphate": "Phosphate",
    "acid": "Acid",
}


def clean_text_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Trim text values and standardize known business names."""
    cleaned = data.copy()
    text_columns = ["site", "machine_id", "product_type", "shift", "maintenance_incident", "incident_severity", "operator_team"]
    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string").str.strip()

    cleaned["site"] = cleaned["site"].replace(SITE_STANDARDIZATION)
    cleaned["product_type"] = cleaned["product_type"].replace(PRODUCT_STANDARDIZATION)
    cleaned["product_type"] = cleaned["product_type"].str.title()
    cleaned["shift"] = cleaned["shift"].str.title()
    cleaned["maintenance_incident"] = cleaned["maintenance_incident"].str.title()
    cleaned["incident_severity"] = cleaned["incident_severity"].str.title()
    return cleaned


def fill_missing_values(data: pd.DataFrame) -> pd.DataFrame:
    """Apply simple, explainable missing-value rules."""
    cleaned = data.copy()
    cleaned["site"] = cleaned["site"].fillna("Unknown Site")
    cleaned["product_type"] = cleaned["product_type"].fillna("Unknown Product")
    cleaned["shift"] = cleaned["shift"].fillna("Unknown")
    cleaned["operator_team"] = cleaned["operator_team"].fillna("Unknown Team")
    cleaned["maintenance_incident"] = cleaned["maintenance_incident"].fillna("No")
    cleaned["incident_severity"] = cleaned["incident_severity"].fillna("No Incident")
    cleaned["incident_severity"] = cleaned["incident_severity"].replace("None", "No Incident")

    cleaned["production_quantity_tons"] = cleaned["production_quantity_tons"].mask(cleaned["production_quantity_tons"] <= 0, np.nan)
    cleaned["production_quantity_tons"] = cleaned.groupby("product_type")["production_quantity_tons"].transform(
        lambda values: values.fillna(values.median())
    )
    cleaned["production_quantity_tons"] = cleaned["production_quantity_tons"].fillna(cleaned["production_quantity_tons"].median())

    for column in ["energy_consumption_kwh", "downtime_minutes", "defect_rate", "quality_score"]:
        cleaned[column] = cleaned[column].fillna(cleaned[column].median())

    cleaned["downtime_minutes"] = cleaned["downtime_minutes"].clip(lower=0)
    cleaned["energy_consumption_kwh"] = cleaned["energy_consumption_kwh"].clip(lower=1)
    cleaned["defect_rate"] = cleaned["defect_rate"].clip(lower=0, upper=15)
    cleaned["quality_score"] = cleaned["quality_score"].clip(lower=0, upper=100)
    return cleaned


def add_calculated_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Add dashboard-ready fields and basic anomaly flags."""
    cleaned = data.copy()
    cleaned["month"] = cleaned["date"].dt.month
    cleaned["year"] = cleaned["date"].dt.year
    cleaned["energy_per_ton"] = (cleaned["energy_consumption_kwh"] / cleaned["production_quantity_tons"]).round(2)

    cleaned["downtime_status"] = np.select(
        [
            cleaned["downtime_minutes"] < 60,
            cleaned["downtime_minutes"].between(60, 180, inclusive="both"),
            cleaned["downtime_minutes"] > 180,
        ],
        ["Normal", "Attention", "Critical"],
        default="Unknown",
    )
    cleaned["quality_status"] = np.select(
        [
            cleaned["quality_score"] >= 85,
            cleaned["quality_score"].between(70, 84.999, inclusive="both"),
            cleaned["quality_score"] < 70,
        ],
        ["Good", "Average", "Poor"],
        default="Unknown",
    )

    energy_threshold = cleaned["energy_per_ton"].quantile(0.95)
    low_production_threshold = cleaned["production_quantity_tons"].quantile(0.05)
    cleaned["anomaly_flag"] = np.where(
        (cleaned["energy_per_ton"] > energy_threshold)
        | (cleaned["downtime_status"] == "Critical")
        | (cleaned["production_quantity_tons"] < low_production_threshold),
        "Yes",
        "No",
    )
    return cleaned


def clean_dataset() -> pd.DataFrame:
    """Run the complete cleaning process."""
    data = pd.read_csv(RAW_DATA_FILE)
    logging.info("Loaded raw data with %s rows.", len(data))
    data = data.drop_duplicates().copy()
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data = data.dropna(subset=["date"])
    data = clean_text_columns(data)
    data = fill_missing_values(data)
    data = add_calculated_columns(data)
    data.to_csv(CLEAN_DATA_FILE, index=False)
    logging.info("Cleaned data saved to %s with %s rows.", CLEAN_DATA_FILE, len(data))
    return data


def main() -> None:
    setup_logging()
    try:
        cleaned_data = clean_dataset()
        print(f"Cleaned data saved: {CLEAN_DATA_FILE}")
        print(f"Rows after cleaning: {len(cleaned_data)}")
    except FileNotFoundError:
        logging.exception("Raw data file was not found.")
        print("Error: run python src/generate_data.py first.")


if __name__ == "__main__":
    main()
