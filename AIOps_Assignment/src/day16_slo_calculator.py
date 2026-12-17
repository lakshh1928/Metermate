"""Day 16: SLI, SLO, Error Budget & Burn-Rate Reliability Dashboard."""
from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("AIOps_Assignment/.mplconfig").resolve()))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def calculate_slo_metrics(metrics_csv: Path, out_png: Path) -> None:
    df = pd.read_csv(metrics_csv)
    # 30-day simulated monthly window: 43,200 minutes; 99.9% availability SLO => 43.2 min (or 0.1% request error budget)
    slo_target = 0.999
    monthly_budget_pct = 1.0 - slo_target  # 0.001 (0.1%)

    # Simulate 30 days of daily availability from clean days (99.97%) + Day 17 incident day (from service_metrics.csv)
    rng = np.random.default_rng(16)
    days = np.arange(1, 31)
    daily_avail = np.clip(0.9997 + rng.normal(0, 0.00012, size=30), 0.9991, 1.0)

    # Inject simulated Day 16 incident day computed directly from service_metrics.csv
    total_reqs_day = float((df["rps"] * 60.0).sum())
    bad_reqs_day = float(((df["rps"] * 60.0) * (df["error_rate_pct"] / 100.0)).sum())
    inc_day_avail = 1.0 - (bad_reqs_day / total_reqs_day)
    daily_avail[15] = inc_day_avail  # Day 16 of month

    # Latency SLI: % of minutes with P95 latency < 300ms
    lat_sli_pct = float((df["p95_latency_ms"] < 300.0).mean() * 100.0)

    # Cumulative error budget burn across 30 days
    daily_bad_fraction = 1.0 - daily_avail
    cum_bad_avg = np.cumsum(daily_bad_fraction) / 30.0
    budget_remaining_pct = np.maximum(0.0, (1.0 - cum_bad_avg / monthly_budget_pct) * 100.0)
    monthly_avail = float(daily_avail.mean())
    final_budget_left = float(budget_remaining_pct[-1])
    burn_rate_inc_day = float((1.0 - inc_day_avail) / monthly_budget_pct)

    summary = {
        "slo_availability_target_pct": 99.9,
        "monthly_achieved_availability_pct": round(monthly_avail * 100, 4),
        "incident_day_availability_pct": round(inc_day_avail * 100, 3),
        "incident_day_total_requests": int(round(total_reqs_day)),
        "incident_day_failed_requests": int(round(bad_reqs_day)),
        "incident_day_burn_rate_x": round(burn_rate_inc_day, 2),
        "latency_sli_under_300ms_pct": round(lat_sli_pct, 2),
        "error_budget_remaining_pct": round(final_budget_left, 2),
    }
    Path("AIOps_Assignment/outputs/day16_slo.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("=== Day 16 SLO & Error Budget Summary ===")
    print(json.dumps(summary, indent=2))

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.8))
    fig.suptitle("Day 16 — UniPulse 30-Day SLO Reliability & Error Budget Dashboard", fontsize=12, fontweight="bold")

    ax1.bar(days, daily_avail * 100, color=["#dc2626" if d == 16 else "#0284c7" for d in days])
    ax1.axhline(99.9, color="#b91c1c", ls="--", lw=1.3, label="SLO Target (99.90%)")
    ax1.set_ylim(98.5, 100.05)
    ax1.set_title("Daily Availability SLI (%)", fontsize=10, fontweight="bold")
    ax1.set_xlabel("Day of Month")
    ax1.set_ylabel("Availability (%)")
    ax1.legend(loc="lower left", fontsize=8.5)

    ax2.plot(days, budget_remaining_pct, marker="o", ms=3.5, color="#0f766e", lw=2.0, label="Remaining Error Budget (%)")
    ax2.axhline(20.0, color="#f59e0b", ls="--", lw=1.2, label="Freeze Deployments Threshold (20%)")
    ax2.fill_between(days, 0, budget_remaining_pct, color="#99f6e4", alpha=0.45)
    ax2.set_ylim(0, 105)
    ax2.set_title(f"Error Budget Burn-Down (Remaining: {final_budget_left:.1f}%)", fontsize=10, fontweight="bold")
    ax2.set_xlabel("Day of Month")
    ax2.set_ylabel("Budget Remaining (%)")
    ax2.legend(loc="lower left", fontsize=8.5)

    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"SLO chart saved -> {out_png}")


if __name__ == "__main__":
    calculate_slo_metrics(
        Path("AIOps_Assignment/data/service_metrics.csv"),
        Path("AIOps_Assignment/charts/day16_slo_dashboard.png"),
    )
