"""Day 05: Simulated 480-Minute UniPulse Service Health Time-Series Generator."""
from __future__ import annotations

import csv
import math
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np


def generate_metrics_dataset(out_csv: Path, seed: int = 2026) -> int:
    """Generate 480 one-minute telemetry points (08:00 to 15:59) with labeled anomalies."""
    rng = np.random.default_rng(seed)
    start = datetime(2026, 12, 3, 8, 0, 0)
    rows = []

    for i in range(480):
        ts = start + timedelta(minutes=i)
        diurnal = math.sin((i / 480.0) * math.pi)  # daytime traffic curve
        rps = 140.0 + 115.0 * diurnal + rng.normal(0, 6.0)
        cpu = 32.0 + 24.0 * diurnal + rng.normal(0, 2.2)
        mem = 54.0 + 0.025 * i + rng.normal(0, 0.9)
        disk = 62.0 + 0.018 * i + rng.normal(0, 0.25)
        net_mbps = 45.0 + 38.0 * diurnal + rng.normal(0, 3.0)
        p95_lat = 118.0 + 42.0 * diurnal + rng.normal(0, 7.5)
        err_rate = max(0.05, 0.28 + rng.normal(0, 0.08))
        db_pool = 38.0 + 22.0 * diurnal + rng.normal(0, 2.5)
        is_anomaly = 0

        # Anomaly 1: 09:35-09:42 (idx 95..102) minor traffic/CPU spike (noisy auth retries)
        if 95 <= i <= 102:
            rps += 65.0
            cpu += 18.5
            p95_lat += 95.0
            err_rate += 1.4
            is_anomaly = 1

        # Anomaly 2: 11:20 (idx 200) single transient 1-minute latency blip (good test for FP/hysteresis)
        if i == 200:
            p95_lat += 160.0
            cpu += 9.0
            is_anomaly = 1

        # Anomaly 3: 13:15-13:45 (idx 315..345) major DB pool saturation incident INC-2026-1203
        if 315 <= i <= 345:
            ramp = min(1.0, (i - 315) / 6.0)
            db_pool = min(100.0, 65.0 + 35.0 * ramp + rng.normal(0, 0.8))
            cpu = min(98.5, cpu + 34.0 * ramp)
            mem = min(93.5, mem + 14.0 * ramp)
            p95_lat = p95_lat + 1450.0 * ramp + rng.normal(0, 65.0)
            err_rate = err_rate + 14.5 * ramp + rng.normal(0, 0.9)
            rps = max(60.0, rps - 55.0 * ramp)
            is_anomaly = 1

        rows.append(
            {
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "minute_idx": i,
                "cpu_pct": round(float(np.clip(cpu, 5.0, 99.8)), 2),
                "mem_pct": round(float(np.clip(mem, 10.0, 98.0)), 2),
                "disk_pct": round(float(np.clip(disk, 20.0, 95.0)), 2),
                "net_mbps": round(float(max(5.0, net_mbps)), 2),
                "rps": round(float(max(10.0, rps)), 2),
                "p95_latency_ms": round(float(max(40.0, p95_lat)), 2),
                "error_rate_pct": round(float(np.clip(err_rate, 0.0, 100.0)), 3),
                "db_pool_pct": round(float(np.clip(db_pool, 5.0, 100.0)), 2),
                "is_anomaly": is_anomaly,
            }
        )

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    import pandas as pd

    out_csv = Path("AIOps_Assignment/data/service_metrics.csv")
    n = generate_metrics_dataset(out_csv)
    df = pd.read_csv(out_csv)
    print(f"Generated {n} 1-min intervals -> {out_csv}")
    print(f"Labeled anomaly minutes: {int(df['is_anomaly'].sum())} / {len(df)}")
    print("\nSummary Statistics:")
    print(df[["cpu_pct", "mem_pct", "disk_pct", "rps", "p95_latency_ms", "error_rate_pct", "db_pool_pct"]].describe().round(2).to_string())


if __name__ == "__main__":
    main()
