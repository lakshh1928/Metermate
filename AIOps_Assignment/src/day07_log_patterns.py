"""Day 07: Log Pattern Discovery, Template Normalization & Spike Analysis."""
from __future__ import annotations

import os
import re
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("AIOps_Assignment/.mplconfig").resolve()))

import matplotlib.pyplot as plt
import pandas as pd


def normalize_template(msg: str) -> str:
    """Replace variable IDs, IPs, and numbers with <*> placeholders for grouping."""
    t = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "<IP>", msg)
    t = re.sub(r"\b(STU|TXN)\d+\b", r"\1<ID>", t)
    t = re.sub(r"session_\d+", "session_<ID>", t)
    t = re.sub(r"\b\d+ms\b", "<N>ms", t)
    t = re.sub(r"\b\d+/\d+\b", "<N>/<N>", t)
    t = re.sub(r"\b\d+\b", "<N>", t)
    return t


def analyze_patterns(parsed_csv: Path, out_png: Path) -> None:
    df = pd.read_csv(parsed_csv)
    df["ts"] = pd.to_datetime(df["timestamp"])
    df["template"] = df["message"].map(normalize_template)

    non_info = df[df["severity"] != "INFO"].copy()
    top_templates = (
        non_info.groupby(["severity", "service", "template"])
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )

    df["bucket_15m"] = df["ts"].dt.floor("15min")
    pivot = (
        df[df["severity"].isin(["WARN", "ERROR", "CRITICAL"])]
        .groupby(["bucket_15m", "severity"])
        .size()
        .unstack(fill_value=0)
    )

    print("=== Day 07 Top Non-INFO Log Templates ===")
    print(top_templates.head(8).to_string(index=False))

    peak_bucket = pivot.sum(axis=1).idxmax()
    print(f"\nPeak 15-min abnormal log window: {peak_bucket} (events={int(pivot.sum(axis=1).max())})")

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.8))
    fig.suptitle("Day 07 — Log Pattern Discovery & Temporal Spike Analysis", fontsize=12, fontweight="bold")

    pivot.plot(kind="bar", stacked=True, ax=ax1, color={"WARN": "#f59e0b", "ERROR": "#ef4444", "CRITICAL": "#7f1d1d"})
    ax1.set_title("15-Minute Abnormal Log Volume by Severity", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Log Event Count")
    ax1.set_xlabel("15-Min Window (selected ticks)")
    labels = [t.strftime("%H:%M") if idx % 4 == 0 else "" for idx, t in enumerate(pivot.index)]
    ax1.set_xticks(range(len(pivot.index)))
    ax1.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)

    top6 = top_templates.head(6).iloc[::-1]
    short_labels = [f"[{r.service}] {r.template[:36]}..." if len(r.template) > 36 else f"[{r.service}] {r.template}" for r in top6.itertuples()]
    ax2.barh(short_labels, top6["count"], color="#2563eb")
    ax2.set_title("Top 6 Normalized Non-INFO Log Patterns", fontsize=10, fontweight="bold")
    ax2.set_xlabel("Occurrences")
    ax2.tick_params(axis="y", labelsize=8)

    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Pattern chart saved -> {out_png}")


if __name__ == "__main__":
    analyze_patterns(
        Path("AIOps_Assignment/data/parsed_logs.csv"),
        Path("AIOps_Assignment/charts/day07_log_patterns.png"),
    )
