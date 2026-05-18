CREATE TABLE IF NOT EXISTS sites (
    site_id SERIAL PRIMARY KEY,
    site_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS machines (
    machine_id VARCHAR(20) PRIMARY KEY,
    site_id INT REFERENCES sites(site_id)
);

CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    product_type VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS production_records (
    record_id INT PRIMARY KEY,
    date DATE NOT NULL,
    site_id INT REFERENCES sites(site_id),
    machine_id VARCHAR(20) REFERENCES machines(machine_id),
    product_id INT REFERENCES products(product_id),
    shift VARCHAR(20),
    production_quantity_tons NUMERIC,
    energy_consumption_kwh NUMERIC,
    downtime_minutes NUMERIC,
    maintenance_incident VARCHAR(10),
    incident_severity VARCHAR(20),
    defect_rate NUMERIC,
    quality_score NUMERIC,
    operator_team VARCHAR(50),
    month INT,
    year INT,
    energy_per_ton NUMERIC,
    downtime_status VARCHAR(20),
    quality_status VARCHAR(20),
    anomaly_flag VARCHAR(10)
);
