"""Day 15: 90-Day Predictive Capacity & Trend Analysis (OLS vs Exponential Moving Baseline)."""
from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("AIOps_Assignment/.mplconfig").resolve()))

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def run_capacity_forecast(out_csv: Path, out_png: Path) -> None:
    rng = np.random.default_rng(15)
    start = datetime(2026, 9, 5)
    days = np.arange(90)
    dates = [start + timedelta(days=int(d)) for d in days]

    # Simulated DB storage growth (started at 42%, growing ~0.36%/day + weekly batch bumps)
    weekly_bump = np.where(days % 7 == 0, 0.9, 0.0)
    disk_pct = 42.0 + 0.355 * days + 0.00045 * (days**2) + weekly_bump + rng.normal(0, 0.45, size=90)
    disk_pct = np.clip(disk_pct, 20.0, 99.0)

    df = pd.DataFrame({"date": [d.strftime("%Y-%m-%d") for d in dates], "day_idx": days, "db_disk_pct": np.round(disk_pct, 2)})
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_csv, index=False)

    # Method 1: Ordinary Least Squares Linear Trend
    slope, intercept = np.polyfit(days, disk_pct, 1)
    residuals = disk_pct - (slope * days + intercept)
    resid_std = float(np.std(residuals, ddof=2))

    # Method 2: 14-Day Moving Average Slope Baseline (recent drift)
    recent_slope = (disk_pct[-1] - disk_pct[-15]) / 14.0
    recent_base = disk_pct[-1]

    future_days = np.arange(90, 150)
    future_dates = [start + timedelta(days=int(d)) for d in future_days]
    ols_future = slope * future_days + intercept
    recent_future = recent_base + recent_slope * (future_days - 89)

    warn_thresh, crit_thresh = 85.0, 95.0
    ols_warn_day = int(np.ceil((warn_thresh - intercept) / slope))
    ols_crit_day = int(np.ceil((crit_thresh - intercept) / slope))
    rec_warn_day = 89 + int(np.ceil((warn_thresh - recent_base) / recent_slope))
    rec_crit_day = 89 + int(np.ceil((crit_thresh - recent_base) / recent_slope))

    print("=== Day 15 Capacity Forecast Results ===")
    print(f"Observed 90-day range : {disk_pct[0]:.2f}% -> {disk_pct[-1]:.2f}%")
    print(f"OLS Linear Slope      : +{slope:.3f}%/day (resid_std={resid_std:.2f}%)")
    print(f"14-Day Recent Slope   : +{recent_slope:.3f}%/day")
    print(f"OLS Projected 85% Warn: Day {ols_warn_day} ({(start + timedelta(days=ols_warn_day)).strftime('%Y-%m-%d')})")
    print(f"OLS Projected 95% Crit: Day {ols_crit_day} ({(start + timedelta(days=ols_crit_day)).strftime('%Y-%m-%d')})")
    print(f"14D Projected 85% Warn: Day {rec_warn_day} ({(start + timedelta(days=rec_warn_day)).strftime('%Y-%m-%d')})")
    print(f"14D Projected 95% Crit: Day {rec_crit_day} ({(start + timedelta(days=rec_crit_day)).strftime('%Y-%m-%d')})")

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(12.5, 5.2))
    ax.plot(dates, disk_pct, color="#1d4ed8", lw=1.6, label="Historical DB Disk Usage (%)")
    ax.plot(future_dates, ols_future, color="#d97706", ls="--", lw=1.8, label=f"OLS Linear Trend (+{slope:.3f}%/day)")
    ax.fill_between(
        future_dates,
        ols_future - 1.96 * resid_std,
        ols_future + 1.96 * resid_std,
        color="#fde68a",
        alpha=0.45,
        label="OLS 95% Prediction Band",
    )
    ax.plot(future_dates, recent_future, color="#7c3aed", ls="-.", lw=1.8, label=f"14-Day Baseline Trend (+{recent_slope:.3f}%/day)")
    ax.axhline(warn_thresh, color="#f59e0b", ls=":", lw=1.4, label="Warning Threshold (85%)")
    ax.axhline(crit_thresh, color="#dc2626", ls=":", lw=1.5, label="Critical Exhaustion (95%)")
    ax.set_title("Day 15 — Postgres Primary Storage Capacity Forecast (90d Observed + 60d Horizon)", fontsize=11.5, fontweight="bold")
    ax.set_ylabel("Disk Utilization (%)")
    ax.set_xlabel("Date")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.set_ylim(38, 104)
    ax.legend(loc="upper left", fontsize=8.2)
    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Capacity chart saved -> {out_png}")


if __name__ == "__main__":
    run_capacity_forecast(
        Path("AIOps_Assignment/data/capacity_90d.csv"),
        Path("AIOps_Assignment/charts/day15_capacity_forecast.png"),
    )
