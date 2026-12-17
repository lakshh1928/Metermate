"""Day 06: Grafana-Style 6-Panel Monitoring Dashboard Generator."""
from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("AIOps_Assignment/.mplconfig").resolve()))

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


def build_dashboard(metrics_csv: Path, out_png: Path) -> None:
    df = pd.read_csv(metrics_csv)
    df["ts"] = pd.to_datetime(df["timestamp"])

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(3, 2, figsize=(13.5, 9.5), sharex=True)
    fig.suptitle(
        "UniPulse Campus Portal — Service Health Monitoring Dashboard (2026-12-03, 08:00–16:00 UTC)",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )

    panels = [
        ("cpu_pct", "CPU Utilization (%)", "%", 75.0, 85.0, "#1d4ed8"),
        ("mem_pct", "Memory Utilization (%)", "%", 80.0, 90.0, "#0f766e"),
        ("db_pool_pct", "Postgres DB Connection Pool (%)", "%", 80.0, 95.0, "#7c3aed"),
        ("p95_latency_ms", "API P95 Latency (ms)", "ms", 300.0, 800.0, "#d97706"),
        ("rps", "Ingress Request Rate (req/s)", "req/s", None, None, "#0284c7"),
        ("error_rate_pct", "HTTP 5xx Error Rate (%)", "%", 1.0, 5.0, "#dc2626"),
    ]

    inc_start = pd.Timestamp("2026-12-03 13:15:00")
    inc_end = pd.Timestamp("2026-12-03 13:45:00")

    for ax, (col, title, unit, warn_t, crit_t, color) in zip(axes.flat, panels):
        ax.plot(df["ts"], df[col], color=color, linewidth=1.4, label=col)
        ax.axvspan(inc_start, inc_end, color="#fee2e2", alpha=0.55, label="Incident INC-2026-1203")
        if warn_t is not None:
            ax.axhline(warn_t, color="#f59e0b", linestyle="--", linewidth=1.0, label=f"Warn ({warn_t}{unit})")
        if crit_t is not None:
            ax.axhline(crit_t, color="#b91c1c", linestyle=":", linewidth=1.2, label=f"Crit ({crit_t}{unit})")
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_ylabel(unit, fontsize=9)
        ax.legend(loc="upper left", fontsize=7.2, frameon=True)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))

    axes[2, 0].set_xlabel("Time (UTC)")
    axes[2, 1].set_xlabel("Time (UTC)")
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Dashboard exported -> {out_png} ({out_png.stat().st_size} bytes)")


if __name__ == "__main__":
    build_dashboard(
        Path("AIOps_Assignment/data/service_metrics.csv"),
        Path("AIOps_Assignment/charts/day06_monitoring_dashboard.png"),
    )
