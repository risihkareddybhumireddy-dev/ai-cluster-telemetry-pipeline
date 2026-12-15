# AI Cluster Telemetry & Idle Spend Pipeline

An automated **Python + SQL** observability and FinOps pipeline that ingests raw GPU cluster telemetry logs (`gpu_utilization`, `power_draw_watts`, `memory_used_gb`, `node_status`) to flag **zombie/idle GPUs**, **hardware node failures**, and **unallocated compute waste**.

---

## 🎯 Business Problem
In large-scale NVIDIA H100/H200 training and inference clusters, engineering teams pay for reserved capacity per hour regardless of whether a GPU is actively computing or sitting idle due to stalled data loaders, forgotten Jupyter notebooks, or silent hardware faults.

This pipeline automatically flags:
1. **Zombie / Idle GPUs:** Active (`RUNNING`) instances with `<10%` GPU utilization and `<100W` power draw for consecutive intervals.
2. **Hardware & Node Failures:** Instances experiencing `FAILED` or `DEGRADED` states (`NVLink` / `XID` errors) that burn budget without producing goodput.
3. **Wasted Compute Spend ($):** Exact dollar leakage per team, workload, and vendor (`AWS` vs. `CoreWeave`).

---

## 📂 Repository Structure
* `generate_telemetry.py` — Generates realistic synthetic cluster telemetry logs (2,016 hourly GPU-node records across teams & vendors)
* `telemetry_detector.py` — Automated anomaly detection & FinOps alerting engine outputting an executive waste report
* `telemetry_queries.sql` — Production SQL queries using Window Functions (`LAG`, `SUM OVER`) and CTEs to detect consecutive idle streaks and team-level waste

---

## 📊 Sample Pipeline Output (7-Day Cluster Audit)
* **Total Cluster Hours Audited:** 2,016 GPU-hours across 12 nodes (AWS & CoreWeave)
* **Healthy Productive Compute:** 76.4% of total spend
* **Idle / Zombie GPU Waste:** 15.8% of total spend (flagged for auto-reclamation)
* **Hardware Failure Waste:** 7.8% of total spend (flagged for vendor SLA credit recovery)
