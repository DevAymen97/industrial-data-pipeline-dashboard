-- Query 1: Total production by site
SELECT
    s.site_name,
    ROUND(SUM(pr.production_quantity_tons), 2) AS total_production_tons
FROM production_records pr
JOIN sites s ON pr.site_id = s.site_id
GROUP BY s.site_name
ORDER BY total_production_tons DESC;

-- Query 2: Monthly production trend
SELECT
    pr.year,
    pr.month,
    ROUND(SUM(pr.production_quantity_tons), 2) AS monthly_production_tons
FROM production_records pr
GROUP BY pr.year, pr.month
ORDER BY pr.year, pr.month;

-- Query 3: Average energy consumption by site
SELECT
    s.site_name,
    ROUND(AVG(pr.energy_consumption_kwh), 2) AS average_energy_consumption_kwh
FROM production_records pr
JOIN sites s ON pr.site_id = s.site_id
GROUP BY s.site_name
ORDER BY average_energy_consumption_kwh DESC;

-- Query 4: Average energy per ton by product type
SELECT
    p.product_type,
    ROUND(AVG(pr.energy_per_ton), 2) AS average_energy_per_ton
FROM production_records pr
JOIN products p ON pr.product_id = p.product_id
GROUP BY p.product_type
ORDER BY average_energy_per_ton DESC;

-- Query 5: Machines with highest downtime
SELECT
    pr.machine_id,
    ROUND(SUM(pr.downtime_minutes), 2) AS total_downtime_minutes
FROM production_records pr
GROUP BY pr.machine_id
ORDER BY total_downtime_minutes DESC
LIMIT 10;

-- Query 6: Number of maintenance incidents by severity
SELECT
    pr.incident_severity,
    COUNT(*) AS incident_count
FROM production_records pr
WHERE pr.maintenance_incident = 'Yes'
GROUP BY pr.incident_severity
ORDER BY incident_count DESC;

-- Query 7: Average quality score by product type
SELECT
    p.product_type,
    ROUND(AVG(pr.quality_score), 2) AS average_quality_score
FROM production_records pr
JOIN products p ON pr.product_id = p.product_id
GROUP BY p.product_type
ORDER BY average_quality_score DESC;

-- Query 8: Average defect rate by site
SELECT
    s.site_name,
    ROUND(AVG(pr.defect_rate), 2) AS average_defect_rate
FROM production_records pr
JOIN sites s ON pr.site_id = s.site_id
GROUP BY s.site_name
ORDER BY average_defect_rate DESC;

-- Query 9: Production quantity by shift
SELECT
    pr.shift,
    ROUND(SUM(pr.production_quantity_tons), 2) AS total_production_tons
FROM production_records pr
GROUP BY pr.shift
ORDER BY total_production_tons DESC;

-- Query 10: Critical downtime cases
SELECT
    pr.record_id,
    pr.date,
    s.site_name,
    pr.machine_id,
    pr.downtime_minutes,
    pr.incident_severity
FROM production_records pr
JOIN sites s ON pr.site_id = s.site_id
WHERE pr.downtime_status = 'Critical'
ORDER BY pr.downtime_minutes DESC
LIMIT 20;

-- Query 11: Anomaly count by site
SELECT
    s.site_name,
    COUNT(*) AS anomaly_count
FROM production_records pr
JOIN sites s ON pr.site_id = s.site_id
WHERE pr.anomaly_flag = 'Yes'
GROUP BY s.site_name
ORDER BY anomaly_count DESC;

-- Query 12: Best performing sites based on production and quality
SELECT
    s.site_name,
    ROUND(SUM(pr.production_quantity_tons), 2) AS total_production_tons,
    ROUND(AVG(pr.quality_score), 2) AS average_quality_score,
    ROUND(AVG(pr.energy_per_ton), 2) AS average_energy_per_ton
FROM production_records pr
JOIN sites s ON pr.site_id = s.site_id
GROUP BY s.site_name
ORDER BY total_production_tons DESC, average_quality_score DESC;
