"""
Synthetic GPU Cluster Telemetry Generator
Creates 7 days (168 hours) of hourly telemetry across 12 H100 nodes (2,016 rows)
including healthy training runs, idle/zombie GPUs, and hardware node failures.
"""

import numpy as np
import pandas as pd


def generate_cluster_logs(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    nodes = [
        {"node_id": f"gpu-node-{i:02d}", "vendor": "AWS" if i <= 4 else "CoreWeave",
         "hourly_rate": 7.00 if i <= 4 else 3.20,
         "team": ["Pretraining", "Post-Training", "Inference-Ops", "Research"][i % 4]}
        for i in range(1, 13)
    ]

    timestamps = pd.date_range("2026-12-01 00:00:00", periods=168, freq="h")
    records = []

    for ts in timestamps:
        for node in nodes:
            roll = rng.random()
            # ~76% healthy productive compute, ~16% idle/zombie GPU, ~8% hardware failure
            if roll < 0.76:
                status = "RUNNING"
                gpu_util = round(rng.uniform(65.0, 99.0), 1)
                power_w = round(rng.uniform(450.0, 690.0), 1)
                mem_gb = round(rng.uniform(55.0, 79.0), 1)
                error_code = "NONE"
            elif roll < 0.92:
                status = "RUNNING"
                gpu_util = round(rng.uniform(0.0, 8.5), 1)
                power_w = round(rng.uniform(65.0, 95.0), 1)
                mem_gb = round(rng.uniform(2.0, 18.0), 1)
                error_code = "NONE"
            else:
                status = "FAILED"
                gpu_util = 0.0
                power_w = round(rng.uniform(40.0, 60.0), 1)
                mem_gb = 0.0
                error_code = rng.choice(["XID_79_BUS_ERROR", "NVLINK_DOWN", "ECC_UNCORRECTABLE"])

            records.append(
                {
                    "timestamp": ts,
                    "node_id": node["node_id"],
                    "vendor": node["vendor"],
                    "team": node["team"],
                    "hourly_rate_usd": node["hourly_rate"],
                    "node_status": status,
                    "gpu_utilization_pct": gpu_util,
                    "power_draw_watts": power_w,
                    "memory_used_gb": mem_gb,
                    "error_code": error_code,
                }
            )

    df = pd.DataFrame(records)
    df.to_csv("cluster_telemetry_logs.csv", index=False)
    print(f"Generated {len(df):,} telemetry records -> cluster_telemetry_logs.csv")
    return df


if __name__ == "__main__":
    generate_cluster_logs()
