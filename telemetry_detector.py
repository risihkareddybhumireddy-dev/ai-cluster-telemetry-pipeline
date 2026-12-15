"""
AI Cluster Telemetry Anomaly & Waste Detector
Flags Zombie/Idle GPUs and Hardware Failures, quantifying dollar waste by team and vendor.
"""

import pandas as pd
from generate_telemetry import generate_cluster_logs


def classify_telemetry(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    def categorize(row):
        if row["node_status"] == "FAILED":
            return "HARDWARE_FAILURE"
        if row["gpu_utilization_pct"] < 10.0 and row["power_draw_watts"] < 100.0:
            return "ZOMBIE_IDLE"
        return "PRODUCTIVE"

    df["health_category"] = df.apply(categorize, axis=1)
    df["wasted_spend_usd"] = df.apply(
        lambda r: r["hourly_rate_usd"] if r["health_category"] != "PRODUCTIVE" else 0.0,
        axis=1,
    )
    return df


def run_audit():
    raw_df = generate_cluster_logs()
    audited_df = classify_telemetry(raw_df)

    total_spend = audited_df["hourly_rate_usd"].sum()
    summary = (
        audited_df.groupby("health_category")
        .agg(
            gpu_hours=("node_id", "count"),
            spend_usd=("hourly_rate_usd", "sum"),
        )
        .reset_index()
    )
    summary["pct_of_spend"] = (100 * summary["spend_usd"] / total_spend).round(2)

    print("\n=== CLUSTER SPEND & GOODPUT AUDIT (7 DAYS) ===")
    print(summary.to_string(index=False))

    team_waste = (
        audited_df[audited_df["health_category"] != "PRODUCTIVE"]
        .groupby(["team", "health_category"])["wasted_spend_usd"]
        .sum()
        .reset_index()
        .sort_values(by="wasted_spend_usd", ascending=False)
    )
    print("\n=== WASTED SPEND BY TEAM & FAILURE MODE ===")
    print(team_waste.to_string(index=False))


if __name__ == "__main__":
    run_audit()
