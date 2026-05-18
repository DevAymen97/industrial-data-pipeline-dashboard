"""Load cleaned industrial data into PostgreSQL tables."""

import logging
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import CLEAN_DATA_FILE, SQL_DIR, get_database_url, setup_logging


def create_database_schema(engine) -> None:
    """Execute schema.sql to create the project tables."""
    schema_sql = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    with engine.begin() as connection:
        connection.execute(text(schema_sql))


def load_dimension_tables(engine, data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load sites, machines, and products, then return lookup tables."""
    sites = pd.DataFrame({"site_name": sorted(data["site"].dropna().unique())})
    products = pd.DataFrame({"product_type": sorted(data["product_type"].dropna().unique())})

    sites.to_sql("stg_sites", engine, if_exists="replace", index=False)
    products.to_sql("stg_products", engine, if_exists="replace", index=False)

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO sites (site_name)
                SELECT site_name FROM stg_sites
                ON CONFLICT (site_name) DO NOTHING;
                """
            )
        )
        connection.execute(
            text(
                """
                INSERT INTO products (product_type)
                SELECT product_type FROM stg_products
                ON CONFLICT (product_type) DO NOTHING;
                """
            )
        )

    site_lookup = pd.read_sql("SELECT site_id, site_name FROM sites", engine)
    product_lookup = pd.read_sql("SELECT product_id, product_type FROM products", engine)

    machine_data = data[["machine_id", "site"]].drop_duplicates().merge(site_lookup, left_on="site", right_on="site_name")
    machine_data = machine_data[["machine_id", "site_id"]].drop_duplicates("machine_id")
    machine_data.to_sql("stg_machines", engine, if_exists="replace", index=False)

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO machines (machine_id, site_id)
                SELECT machine_id, site_id FROM stg_machines
                ON CONFLICT (machine_id) DO UPDATE SET site_id = EXCLUDED.site_id;
                """
            )
        )
    return site_lookup, product_lookup


def load_production_records(engine, data: pd.DataFrame, site_lookup: pd.DataFrame, product_lookup: pd.DataFrame) -> None:
    """Load the main production records table."""
    records = data.merge(site_lookup, left_on="site", right_on="site_name")
    records = records.merge(product_lookup, on="product_type")
    records["date"] = pd.to_datetime(records["date"]).dt.date

    final_columns = [
        "record_id",
        "date",
        "site_id",
        "machine_id",
        "product_id",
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
    records[final_columns].to_sql("stg_production_records", engine, if_exists="replace", index=False)

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO production_records (
                    record_id, date, site_id, machine_id, product_id, shift,
                    production_quantity_tons, energy_consumption_kwh, downtime_minutes,
                    maintenance_incident, incident_severity, defect_rate, quality_score,
                    operator_team, month, year, energy_per_ton, downtime_status,
                    quality_status, anomaly_flag
                )
                SELECT
                    record_id, date, site_id, machine_id, product_id, shift,
                    production_quantity_tons, energy_consumption_kwh, downtime_minutes,
                    maintenance_incident, incident_severity, defect_rate, quality_score,
                    operator_team, month, year, energy_per_ton, downtime_status,
                    quality_status, anomaly_flag
                FROM stg_production_records
                ON CONFLICT (record_id) DO UPDATE SET
                    date = EXCLUDED.date,
                    site_id = EXCLUDED.site_id,
                    machine_id = EXCLUDED.machine_id,
                    product_id = EXCLUDED.product_id,
                    shift = EXCLUDED.shift,
                    production_quantity_tons = EXCLUDED.production_quantity_tons,
                    energy_consumption_kwh = EXCLUDED.energy_consumption_kwh,
                    downtime_minutes = EXCLUDED.downtime_minutes,
                    maintenance_incident = EXCLUDED.maintenance_incident,
                    incident_severity = EXCLUDED.incident_severity,
                    defect_rate = EXCLUDED.defect_rate,
                    quality_score = EXCLUDED.quality_score,
                    operator_team = EXCLUDED.operator_team,
                    month = EXCLUDED.month,
                    year = EXCLUDED.year,
                    energy_per_ton = EXCLUDED.energy_per_ton,
                    downtime_status = EXCLUDED.downtime_status,
                    quality_status = EXCLUDED.quality_status,
                    anomaly_flag = EXCLUDED.anomaly_flag;
                """
            )
        )


def main() -> None:
    setup_logging()
    try:
        data = pd.read_csv(CLEAN_DATA_FILE)
        engine = create_engine(get_database_url())
        create_database_schema(engine)
        site_lookup, product_lookup = load_dimension_tables(engine, data)
        load_production_records(engine, data, site_lookup, product_lookup)
        logging.info("PostgreSQL load completed successfully.")
        print("Data loaded successfully into PostgreSQL.")
    except FileNotFoundError:
        logging.exception("Cleaned data file was not found.")
        print("Error: run python src/clean_data.py first.")
    except Exception as error:
        logging.exception("PostgreSQL load failed.")
        print(f"PostgreSQL load failed: {error}")


if __name__ == "__main__":
    main()
