-- AI Cluster Telemetry & FinOps Anomaly Queries

-- 1. Team & Vendor Spend Breakdown (Productive vs. Idle vs. Hardware Failure)
WITH categorized_logs AS (
    SELECT
        timestamp,
        node_id,
        vendor,
        team,
        hourly_rate_usd,
        CASE
            WHEN node_status = 'FAILED' THEN 'HARDWARE_FAILURE'
            WHEN gpu_utilization_pct < 10.0 AND power_draw_watts < 100.0 THEN 'ZOMBIE_IDLE'
            ELSE 'PRODUCTIVE'
        END AS health_category
    FROM cluster_telemetry_logs
)
SELECT
    team,
    vendor,
    health_category,
    COUNT(*) AS gpu_hours,
    SUM(hourly_rate_usd) AS total_cost_usd,
    ROUND(100.0 * SUM(hourly_rate_usd) / SUM(SUM(hourly_rate_usd)) OVER (PARTITION BY team), 2) AS pct_team_spend
FROM categorized_logs
GROUP BY team, vendor, health_category
ORDER BY team, total_cost_usd DESC;

-- 2. Detect Consecutive Idle Hours per Node using LAG() Window Function
WITH idle_flags AS (
    SELECT
        timestamp,
        node_id,
        team,
        hourly_rate_usd,
        gpu_utilization_pct,
        CASE WHEN gpu_utilization_pct < 10.0 AND node_status = 'RUNNING' THEN 1 ELSE 0 END AS is_idle,
        LAG(CASE WHEN gpu_utilization_pct < 10.0 AND node_status = 'RUNNING' THEN 1 ELSE 0 END, 1, 0)
            OVER (PARTITION BY node_id ORDER BY timestamp) AS prev_hour_idle
    FROM cluster_telemetry_logs
)
SELECT
    node_id,
    team,
    COUNT(*) AS consecutive_idle_triggers,
    SUM(hourly_rate_usd) AS reclaimable_waste_usd
FROM idle_flags
WHERE is_idle = 1 AND prev_hour_idle = 1
GROUP BY node_id, team
ORDER BY reclaimable_waste_usd DESC;

-- 3. Hardware Failure SLA Credit Tracker by Vendor & Error Code
SELECT
    vendor,
    error_code,
    COUNT(*) AS failed_gpu_hours,
    SUM(hourly_rate_usd) AS sla_credit_claim_usd
FROM cluster_telemetry_logs
WHERE node_status = 'FAILED'
GROUP BY vendor, error_code
ORDER BY sla_credit_claim_usd DESC;
