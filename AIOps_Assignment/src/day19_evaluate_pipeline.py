"""Day 19: Pipeline Evaluation Across 4 Scenarios & Before/After Improvement Benchmark."""
from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("AIOps_Assignment/.mplconfig").resolve()))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from day18_aiops_pipeline import PipelineConfig, run_pipeline


def score_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    prec = tp / (tp + fp) if (tp + fp) else (1.0 if fn == 0 else 0.0)
    rec = tp / (tp + fn) if (tp + fn) else (1.0 if fp == 0 else 0.0)
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"TP": tp, "FP": fp, "FN": fn, "precision": round(prec, 3), "recall": round(rec, 3), "f1": round(f1, 3)}


def build_scenarios(base_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(19)

    # 1. Normal-only slice (first 90 min, 0 anomalies)
    normal_df = base_df[base_df["is_anomaly"] == 0].copy().reset_index(drop=True)

    # 2. Abnormal outage (full 480-min dataset)
    abnormal_df = base_df.copy()

    # 3. Missing / Partial Data (inject 6% NaNs across latency & db_pool)
    missing_df = base_df.copy()
    miss_idx = rng.choice(len(missing_df), size=28, replace=False)
    missing_df.loc[miss_idx[:18], "p95_latency_ms"] = np.nan
    missing_df.loc[miss_idx[18:], "db_pool_pct"] = np.nan

    # 4. Noisy / Jittery Data (add high-variance jitter spikes to non-incident points)
    noisy_df = base_df.copy()
    jitter_idx = rng.choice(noisy_df[noisy_df["is_anomaly"] == 0].index, size=14, replace=False)
    noisy_df.loc[jitter_idx, "p95_latency_ms"] += rng.uniform(55, 95, size=len(jitter_idx))

    return {"Normal": normal_df, "Abnormal": abnormal_df, "Missing": missing_df, "Noisy": noisy_df}


def main() -> None:
    base_df = pd.read_csv("AIOps_Assignment/data/service_metrics.csv")
    logs_path = Path("AIOps_Assignment/data/raw_unipulse.log")
    scenarios = build_scenarios(base_df)

    v1_cfg = PipelineConfig(iqr_multiplier=2.0, consecutive_windows=1, enable_imputation=False)
    v2_cfg = PipelineConfig(iqr_multiplier=2.5, consecutive_windows=2, enable_imputation=True)

    results = []
    for name, sdf in scenarios.items():
        y_true = sdf["is_anomaly"].to_numpy()
        r1 = run_pipeline(sdf, logs_path, v1_cfg)
        s1 = score_predictions(y_true, np.array(r1["predictions"]))
        r2 = run_pipeline(sdf, logs_path, v2_cfg)
        s2 = score_predictions(y_true, np.array(r2["predictions"]))
        results.append(
            {
                "scenario": name,
                "v1_precision": s1["precision"],
                "v1_recall": s1["recall"],
                "v1_f1": s1["f1"],
                "v1_fp": s1["FP"],
                "v1_fn": s1["FN"],
                "v1_ms": r1["metrics"]["elapsed_ms"],
                "v2_precision": s2["precision"],
                "v2_recall": s2["recall"],
                "v2_f1": s2["f1"],
                "v2_fp": s2["FP"],
                "v2_fn": s2["FN"],
                "v2_ms": r2["metrics"]["elapsed_ms"],
            }
        )

    res_df = pd.DataFrame(results)
    Path("AIOps_Assignment/outputs/day19_eval_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("=== Day 19 Pipeline Evaluation: v1 (Baseline) vs v2 (Improved) ===")
    print(res_df.to_string(index=False))

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8))
    fig.suptitle("Day 19 — AIOps Pipeline Evaluation: v1 (Baseline) vs v2 (Hysteresis + Imputation)", fontsize=12, fontweight="bold")

    x = np.arange(len(res_df))
    w = 0.35
    ax1.bar(x - w / 2, res_df["v1_f1"], w, label="v1 Baseline F1", color="#94a3b8")
    ax1.bar(x + w / 2, res_df["v2_f1"], w, label="v2 Improved F1", color="#2563eb")
    ax1.set_xticks(x)
    ax1.set_xticklabels(res_df["scenario"])
    ax1.set_ylim(0, 1.12)
    ax1.set_ylabel("F1 Score")
    ax1.set_title("F1 Score by Test Scenario", fontsize=10, fontweight="bold")
    ax1.legend()

    ax2.bar(x - w / 2, res_df["v1_fp"], w, label="v1 False Positives", color="#f87171")
    ax2.bar(x + w / 2, res_df["v2_fp"], w, label="v2 False Positives", color="#10b981")
    ax2.set_xticks(x)
    ax2.set_xticklabels(res_df["scenario"])
    ax2.set_ylabel("False Positive Count")
    ax2.set_title("False Positives Reduced Across Scenarios", fontsize=10, fontweight="bold")
    ax2.legend()

    plt.tight_layout()
    out_png = Path("AIOps_Assignment/charts/day19_eval_comparison.png")
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Evaluation chart saved -> {out_png}")


if __name__ == "__main__":
    main()
