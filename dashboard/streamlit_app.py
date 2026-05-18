"""Streamlit dashboard for the industrial data pipeline project."""

from pathlib import Path
import sys

import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.config import POWERBI_DATASET_FILE


st.set_page_config(page_title="Industrial Data Dashboard", layout="wide")


@st.cache_data
def load_dashboard_data() -> pd.DataFrame:
    """Load the exported dashboard dataset."""
    data = pd.read_csv(POWERBI_DATASET_FILE)
    data["date"] = pd.to_datetime(data["date"])
    return data


def multiselect_filter(label: str, values: pd.Series) -> list[str]:
    """Create a sidebar multiselect with all values selected by default."""
    options = sorted(values.dropna().unique())
    return st.sidebar.multiselect(label, options=options, default=options)


def filter_data(data: pd.DataFrame) -> pd.DataFrame:
    """Apply dashboard sidebar filters."""
    st.sidebar.header("Filters")
    selected_sites = multiselect_filter("Site", data["site"])
    selected_products = multiselect_filter("Product type", data["product_type"])
    selected_machines = multiselect_filter("Machine", data["machine_id"])
    selected_shifts = multiselect_filter("Shift", data["shift"])
    selected_years = st.sidebar.multiselect("Year", options=sorted(data["year"].unique()), default=sorted(data["year"].unique()))
    selected_months = st.sidebar.multiselect("Month", options=sorted(data["month"].unique()), default=sorted(data["month"].unique()))

    return data[
        data["site"].isin(selected_sites)
        & data["product_type"].isin(selected_products)
        & data["machine_id"].isin(selected_machines)
        & data["shift"].isin(selected_shifts)
        & data["year"].isin(selected_years)
        & data["month"].isin(selected_months)
    ]


def show_kpis(data: pd.DataFrame) -> None:
    """Display KPI cards."""
    total_production = data["production_quantity_tons"].sum()
    average_energy = data["energy_consumption_kwh"].mean()
    total_downtime = data["downtime_minutes"].sum()
    incidents = (data["maintenance_incident"] == "Yes").sum()
    average_quality = data["quality_score"].mean()
    anomalies = (data["anomaly_flag"] == "Yes").sum()

    columns = st.columns(6)
    columns[0].metric("Total Production", f"{total_production:,.0f} t")
    columns[1].metric("Avg Energy", f"{average_energy:,.0f} kWh")
    columns[2].metric("Total Downtime", f"{total_downtime:,.0f} min")
    columns[3].metric("Incidents", f"{incidents:,}")
    columns[4].metric("Avg Quality", f"{average_quality:.1f}")
    columns[5].metric("Anomalies", f"{anomalies:,}")


def show_charts(data: pd.DataFrame) -> None:
    """Display operational charts."""
    left, right = st.columns(2)

    with left:
        production_by_site = data.groupby("site")["production_quantity_tons"].sum().sort_values(ascending=False)
        st.subheader("Production by Site")
        st.bar_chart(production_by_site)

        downtime_by_machine = data.groupby("machine_id")["downtime_minutes"].sum().sort_values(ascending=False).head(10)
        st.subheader("Top Machines by Downtime")
        st.bar_chart(downtime_by_machine)

        anomaly_by_site = data[data["anomaly_flag"] == "Yes"].groupby("site").size().sort_values(ascending=False)
        st.subheader("Anomaly Count by Site")
        st.bar_chart(anomaly_by_site)

    with right:
        monthly_trend = (
            data.assign(period=data["date"].dt.to_period("M").astype(str))
            .groupby("period")["production_quantity_tons"]
            .sum()
        )
        st.subheader("Monthly Production Trend")
        st.line_chart(monthly_trend)

        quality_by_product = data.groupby("product_type")["quality_score"].mean().sort_values(ascending=False)
        st.subheader("Quality Score by Product Type")
        st.bar_chart(quality_by_product)


def main() -> None:
    st.title("Industrial Data Pipeline & Analytics Dashboard")
    st.write(
        "Operational dashboard for simulated industrial production, energy consumption, downtime, maintenance, quality, and anomalies."
    )

    if not POWERBI_DATASET_FILE.exists():
        st.error("Dashboard dataset not found. Run python src/export_for_powerbi.py first.")
        return

    data = load_dashboard_data()
    filtered_data = filter_data(data)

    if filtered_data.empty:
        st.warning("No data available for the selected filters.")
        return

    show_kpis(filtered_data)
    show_charts(filtered_data)
    st.subheader("Filtered Data Preview")
    st.dataframe(filtered_data.head(100), use_container_width=True)


if __name__ == "__main__":
    main()
