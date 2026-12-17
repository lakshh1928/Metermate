"""Day 08: Statistical Anomaly Detection — Rolling Z-Score vs IQR Baseline."""
from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("AIOps_Assignment/.mplconfig").resolve()))

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "precision": round(prec, 3), "recall": round(rec, 3), "f1": round(f1, 3)}


def run_anomaly_detection(metrics_csv: Path, out_png: Path) -> None:
    df = pd.read_csv(metrics_csv)
    df["ts"] = pd.to_datetime(df["timestamp"])
    series = df["p95_latency_ms"]

    # Method A: Rolling 30-min Z-Score (threshold z > 2.5)
    roll_mean = series.rolling(window=30, min_periods=10).mean().bfill()
    roll_std = series.rolling(window=30, min_periods=10).std().bfill().replace(0, 1.0)
    z_score = (series - roll_mean) / roll_std
    df["anom_zscore"] = (z_score > 2.5).astype(int)

    # Method B: Global / Baseline IQR on healthy reference window (first 90 min)
    baseline = series.iloc[:90]
    q1, q3 = baseline.quantile(0.25), baseline.quantile(0.75)
    iqr = q3 - q1
    iqr_upper = q3 + 2.5 * iqr
    df["anom_iqr"] = (series > iqr_upper).astype(int)

    y_true = df["is_anomaly"].to_numpy()
    res_z = compute_metrics(y_true, df["anom_zscore"].to_numpy())
    res_iqr = compute_metrics(y_true, df["anom_iqr"].to_numpy())

    print("=== Day 08 Anomaly Detection Evaluation (p95_latency_ms) ===")
    print(f"IQR Upper Bound (Q3 + 2.5*IQR): {iqr_upper:.2f} ms")
    print(f"Rolling Z-Score (>2.5) : {res_z}")
    print(f"Baseline IQR (>bound)  : {res_iqr}")

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13.0, 7.6), sharex=True)
    fig.suptitle("Day 08 — Anomaly Detection Comparison: Rolling Z-Score vs Baseline IQR", fontsize=12.5, fontweight="bold")

    ax1.plot(df["ts"], series, color="#1e40af", lw=1.2, label="P95 Latency (ms)")
    ax1.plot(df["ts"], roll_mean + 2.5 * roll_std, color="#f59e0b", ls="--", lw=1.1, label="Rolling Mean + 2.5σ")
    z_pts = df[df["anom_zscore"] == 1]
    ax1.scatter(z_pts["ts"], z_pts["p95_latency_ms"], color="#dc2626", s=26, zorder=5, label=f"Z-Score Flagged (n={len(z_pts)})")
    ax1.set_title(f"Method 1: Rolling 30-Min Z-Score (Precision={res_z['precision']}, Recall={res_z['recall']}, F1={res_z['f1']})", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Latency (ms)")
    ax1.legend(loc="upper left", fontsize=8)

    ax2.plot(df["ts"], series, color="#0f766e", lw=1.2, label="P95 Latency (ms)")
    ax2.axhline(iqr_upper, color="#9333ea", ls="--", lw=1.2, label=f"IQR Upper Bound ({iqr_upper:.1f} ms)")
    iqr_pts = df[df["anom_iqr"] == 1]
    fn_pts = df[(df["is_anomaly"] == 1) & (df["anom_iqr"] == 0)]
    ax2.scatter(iqr_pts["ts"], iqr_pts["p95_latency_ms"], color="#dc2626", s=26, zorder=5, label=f"IQR Flagged (n={len(iqr_pts)})")
    ax2.scatter(fn_pts["ts"], fn_pts["p95_latency_ms"], color="#f59e0b", marker="x", s=45, zorder=6, label=f"False Negatives (n={len(fn_pts)})")
    ax2.set_title(f"Method 2: Healthy-Window IQR (Precision={res_iqr['precision']}, Recall={res_iqr['recall']}, F1={res_iqr['f1']})", fontsize=10, fontweight="bold")
    ax2.set_ylabel("Latency (ms)")
    ax2.set_xlabel("Time (UTC)")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax2.legend(loc="upper left", fontsize=8)

    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Anomaly chart saved -> {out_png}")


if __name__ == "__main__":
    run_anomaly_detection(
        Path("AIOps_Assignment/data/service_metrics.csv"),
        Path("AIOps_Assignment/charts/day08_anomaly_detection.png"),
    )
